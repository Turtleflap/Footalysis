// The browser code must give the same answer as PyTorch
const fs = require("fs"); global.window = {}; eval(fs.readFileSync("site/data/model.js", "utf8")); global.NET = window.NET; delete global.window;
const {predict} = require("./site/app.js"), c = JSON.parse(fs.readFileSync("out/js_check.json")); let d = 0;
c.P.forEach((P, i) => predict(P.map(p => p[0] === 999 ? null : p), c.L[i]).forEach((v, k) => d = Math.max(d, Math.abs(v - c.p[i][k])))); console.log("largest difference, JS vs PyTorch:", d.toExponential(2)); process.exit(d < 1e-3 ? 0 : 1);
