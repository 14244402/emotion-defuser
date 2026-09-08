# 建置離線單檔版

平常改遊戲不用碰這裡 —— 改 `../index.html` 存檔、推上去，線上版就更新了。

只有在你要重新產生 **離線單檔版**（`桌面\情緒拆彈隊_單檔版.html`）時才需要跑這三步：

```bash
node build/precompile.js      # JSX 先編譯（嚴格 CSP 的主機會擋瀏覽器端即時編譯）
python build/fonts.py         # 下載字型並裁到遊戲用到的字（約 460KB）
python build/build_single.py  # 組裝成單一 HTML
```

前兩步的產出（`compiled.js`、`fonts.css`）不進版本控制，重跑就會有。

**什麼時候要重跑**：改了 `index.html`、換了 `defuser-img/` 的圖，而且希望離線版跟線上版同步的時候。只改線上版的話可以不跑。

## 為什麼要這樣做

離線版必須零外部連線（教室網路不通也要能玩），所以：

- **JSX 預先編譯** — 原本靠瀏覽器端的 babel 即時編譯，那需要 `eval`，有嚴格 CSP 的主機會擋成白畫面。預編完也順便甩掉 2.34MB 的 babel。
- **字型內嵌** — Google Fonts 是外部連線。整包中文字型 7MB 以上，所以用 Google Fonts 的 `text=` 參數只要遊戲用到的那幾百個字。
- **圖片轉 base64** — 縮到寬 1200（畫面最大顯示約 900px），八張約 1MB。

## 踩過的坑

- `babel.min.js` 是 UMD，在 node 底下要取 `require()` 的回傳值，不會掛到 `global.Babel`。
- 抓字型要用**現代瀏覽器的 UA**。舊 IE 的 UA 會拿到 EOT 格式，fontTools 讀不了。
- `lucide-react` UMD 依賴的全域變數是小寫的 `react`，載入前要先 `window.react = window.React`。
