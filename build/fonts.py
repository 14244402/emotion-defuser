# -*- coding: utf-8 -*-
"""把 Huninn / Noto Sans TC 裁到「遊戲真正用到的字」後轉 base64 @font-face。

用 Google Fonts 的 text= 參數讓伺服器端就裁好(比自己抓 unicode-range 切片再合併
簡單得多)。不裁切整包中文字型會是 7MB 以上,裁完約 460KB。
UA 一定要用現代瀏覽器才會給 woff2;舊 IE UA 會回 EOT,fontTools 不認。
"""
import os, re, base64, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")

html = open(os.path.join(GAME, "index.html"), encoding="utf-8").read()
chars = set(html)
chars |= set("0123456789%.,:;!?()[]{}<>+-*/=_&#@'\"`~$^|\\")
chars |= set("①②③·—…「」『』、。，；：！？（）【】〈〉〔〕“”‘’")
chars |= set("ㄅㄆㄇㄈㄉㄊㄋㄌㄍㄎㄏㄐㄑㄒㄓㄔㄕㄖㄗㄘㄙ"
             "ㄧㄨㄩㄚㄛㄜㄝㄞㄟㄠㄡㄢㄣㄤㄥㄦˉˊˇˋ˙")
chars |= set("↗↘⚠✓")
chars = {c for c in chars if c.isprintable() and not c.isspace()}
text = "".join(sorted(chars))
print(f"glyphs to keep: {len(chars)}")

FACES = [("Huninn", "Huninn", 400)]
FACES += [("Noto Sans TC", "Noto+Sans+TC", w) for w in (500, 700, 900)]

def get(url):
    return urllib.request.urlopen(
        urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120).read()

out, total = [], 0
for css_family, api_family, weight in FACES:
    css_url = (f"https://fonts.googleapis.com/css2?family={api_family}:wght@{weight}"
               f"&text={urllib.parse.quote(text)}&display=swap")
    urls = re.findall(r"url\((https://[^)]+)\)", get(css_url).decode())
    if not urls:
        raise RuntimeError(f"{css_family} {weight}: no font url in CSS")
    for u in urls:
        data = get(u)
        if data[:4] != b"wOF2":
            raise RuntimeError(f"{css_family} {weight}: not woff2, head {data[:4]!r}")
        total += len(data)
        out.append(f"@font-face{{font-family:'{css_family}';font-style:normal;"
                   f"font-weight:{weight};font-display:swap;"
                   f"src:url(data:font/woff2;base64,{base64.b64encode(data).decode()}) "
                   f"format('woff2');}}")
        print(f"  {css_family} {weight}: {len(data)//1024} KB")

open(os.path.join(HERE, "fonts.css"), "w", encoding="utf-8").write("\n".join(out))
print(f"total {total//1024} KB -> build/fonts.css")
