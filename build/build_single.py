# -*- coding: utf-8 -*-
"""把多檔版組成一個自給自足的單檔 HTML(給教室離線備用,也能丟任何靜態主機)。

流程:
    node build/precompile.js     先把 JSX 編成 createElement(嚴格 CSP 擋 eval)
    python build/fonts.py        產生裁切過的內嵌字型 build/fonts.css
    python build/build_single.py 組裝

產出:桌面\情緒拆彈隊_單檔版.html(約 3MB,零外部連線)
"""
import os, re, io, base64
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
OUT  = os.path.join(os.path.dirname(GAME), "情緒拆彈隊_單檔版.html")

MAXW, QUALITY = 1200, 82   # 畫面最大顯示約 900px,1200 已是 retina 綽綽有餘
IMG_NAMES = ["comic1","comic2","comic3","comic4","mission1","mission2","step1","resp"]

html = open(os.path.join(GAME, "index.html"), encoding="utf-8").read()

# 1. 圖片 -> base64
imgmap, img_total = {}, 0
for n in IMG_NAMES:
    im = Image.open(os.path.join(GAME, "defuser-img", n + ".jpg")).convert("RGB")
    if im.width > MAXW:
        im = im.resize((MAXW, round(im.height * MAXW / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=QUALITY, optimize=True, progressive=True)
    data = buf.getvalue(); img_total += len(data)
    imgmap[n] = "data:image/jpeg;base64," + base64.b64encode(data).decode()
print(f"images {img_total//1024} KB")

# 2. 編譯好的 JS,圖片路徑改成查表
js = open(os.path.join(HERE, "compiled.js"), encoding="utf-8").read()
js = js.replace("""backgroundImage: "url('defuser-img/step1.jpg')",""",
                """backgroundImage: "url('" + IMG("step1") + "')",""")
js = re.sub(r'"defuser-img/"\s*\+\s*(\w+)\s*\+\s*"\.jpg"', r'IMG(\1)', js)
js = re.sub(r'"defuser-img/(\w+)\.jpg"', r'IMG("\1")', js)
if "defuser-img" in js:
    raise RuntimeError("還有 defuser-img 路徑沒換掉")

imgmap_js = ("window.IMGMAP={" + ",".join(f'"{k}":"{v}"' for k, v in imgmap.items()) + "};\n"
             'function IMG(n){return window.IMGMAP[n]||"";}\n')

def lib(name):
    return open(os.path.join(GAME, "lib", name), encoding="utf-8", errors="replace").read()

body_scripts = (
    "<script>" + lib("react.production.min.js") + "</script>\n"
    "<script>" + lib("react-dom.production.min.js") + "</script>\n"
    "<script>window.react = window.React;</script>\n"     # lucide UMD 依賴小寫 react
    "<script>" + lib("lucide-react.min.js") + "</script>\n"
    "<script>" + imgmap_js + "</script>\n"
    "<script>" + js + "</script>\n"
)

# 3. 拼裝:字型、tailwind、其餘 lib 與 babel 區塊
fonts_css = open(os.path.join(HERE, "fonts.css"), encoding="utf-8").read()
html = re.sub(r'<link rel="preconnect"[^>]*/?>\s*', "", html)
html = re.sub(r'<link href="https://fonts\.googleapis\.com[^>]*/?>',
              "<style>" + fonts_css + "</style>", html)
html = html.replace('<script src="lib/tailwind.js"></script>',
                    "<script>" + lib("tailwind.js") + "</script>")
start = html.index('<script src="lib/react.production.min.js"></script>')
end   = html.index("</script>", html.index('<script type="text/babel">')) + len("</script>")
html  = html[:start] + body_scripts + html[end:]

# 4. 載入失敗的提示改掉:單檔版不需要網路,原文案會誤導
html = html.replace("第一次開啟需要網路連線,請稍等幾秒", "馬上就好")
html = re.sub(r"'<div style=\"font-size:26px;font-weight:900;\">⚠️ 遊戲資源載入失敗</div>' \+\s*"
              r"'<div style=\"font-size:16px;line-height:1\.8;\">[^']*' \+\s*'[^']*'",
              "'<div style=\"font-size:26px;font-weight:900;\">⚠️ 載入失敗</div>' + "
              "'<div style=\"font-size:16px;line-height:1.8;\">請按 <b>F5</b> 重新整理再試一次。</div>'",
              html)

if "lib/" in html or "text/babel" in html:
    raise RuntimeError("還有外部相依: " + ", ".join(set(re.findall(r"lib/[\w.]+|text/babel", html))))

open(OUT, "w", encoding="utf-8").write(html)
print(f"-> {OUT}")
print(f"{os.path.getsize(OUT)/1024/1024:.2f} MB")
