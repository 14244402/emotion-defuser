// 把 index.html 裡 <script type="text/babel"> 的 JSX 先編譯成 React.createElement。
// 原本靠瀏覽器端的 babel 即時編譯,那需要 eval,嚴格 CSP 的主機會擋成白畫面。
const fs = require("fs");
const path = require("path");

const GAME = path.resolve(__dirname, "..");
const OUT  = __dirname;

const html = fs.readFileSync(path.join(GAME, "index.html"), "utf8");

const open = '<script type="text/babel">';
const i = html.indexOf(open);
if (i < 0) throw new Error("找不到 babel script 區塊");
const j = html.indexOf("</script>", i);
const jsx = html.slice(i + open.length, j);

// babel 是 UMD:在 node 底下走 module.exports,不會掛到 global
global.self = global;
const required = require(path.join(GAME, "lib", "babel.min.js"));
const Babel = (required && required.transform) ? required : (global.Babel || global.self.Babel);
if (!Babel || !Babel.transform) throw new Error("拿不到 babel 的 transform");

const { code } = Babel.transform(jsx, {
  presets: [["react", { runtime: "classic" }]],
  compact: false,
});

fs.writeFileSync(path.join(OUT, "compiled.js"), code, "utf8");
console.log("JSX compiled:", (jsx.length / 1024).toFixed(0), "KB ->",
            (code.length / 1024).toFixed(0), "KB");
console.log("leftover JSX:", /<[A-Z][A-Za-z]*[\s/>]/.test(code) ? "WARNING" : "clean");
