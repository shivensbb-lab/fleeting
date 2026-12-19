// Renders the placeholder demo frame by frame in headless Chromium (software WebGL) and encodes an MP4 with ffmpeg.
//   node mara/tools/demo/record_demo.js [out.mp4] [--frames=t1,t2,...  (stills only, for checking)]
// three.js is fetched once from cdnjs (MIT) and cached next to this script's output; nothing is installed.
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path"), os = require("os"), { execFileSync } = require("child_process");

const HERE = __dirname, FPS = 30, W = 1280, H = 720;
const args = process.argv.slice(2);
const out = path.resolve(args.find(a => !a.startsWith("--")) || path.join(HERE, "..", "..", "..", "docs", "mara-reboot", "media", "demo_drive.mp4"));
const stills = (args.find(a => a.startsWith("--frames=")) || "").slice(9).split(",").filter(Boolean).map(Number);
const THREE_URL = "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js";

(async () => {
  const cache = path.join(os.tmpdir(), "mara_three_r128.min.js");
  if (!fs.existsSync(cache)) {
    const r = await fetch(THREE_URL); if (!r.ok) throw new Error("three.js download failed: " + r.status);
    fs.writeFileSync(cache, Buffer.from(await r.arrayBuffer()));
  }
  const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  page.on("pageerror", e => { console.error("page error:", e.message); process.exitCode = 1; });
  await page.route(THREE_URL, r => r.fulfill({ path: cache, contentType: "application/javascript" }));
  await page.goto("file://" + path.join(HERE, "index.html") + "?record=1");
  await page.waitForFunction(() => typeof window.renderAt === "function");
  const len = await page.evaluate(() => window.REC_LEN);
  if (stills.length) {
    for (const t of stills) {
      const clock = await page.evaluate(t => window.renderAt(t), t);
      const f = path.join(path.dirname(out), `still_${String(t).padStart(5, "0")}.png`);
      await page.screenshot({ path: f }); console.log(t, clock, f);
    }
    await browser.close(); return;
  }
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "mara_frames_"));
  const n = Math.round(len * FPS), t0 = Date.now();
  for (let i = 0; i < n; i++) {
    await page.evaluate(t => window.renderAt(t), i / FPS);
    await page.screenshot({ path: path.join(dir, `f${String(i).padStart(5, "0")}.jpg`), type: "jpeg", quality: 92 });
    if (i % 150 === 0) console.log(`frame ${i}/${n} (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
  }
  await browser.close();
  fs.mkdirSync(path.dirname(out), { recursive: true });
  execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-framerate", String(FPS), "-i", path.join(dir, "f%05d.jpg"),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", "-preset", "slow", "-movflags", "+faststart", out], { stdio: "inherit" });
  fs.rmSync(dir, { recursive: true });
  console.log("wrote", out, `${n} frames in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
})();
