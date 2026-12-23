// Usage: node render.js <startFrame> <endFrame> <out.mp4>   (30 fps, frames [start, end))
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path'), { pathToFileURL } = require('url');
(async () => {
  const [s, e, out] = [+process.argv[2], +process.argv[3], process.argv[4]];
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', err => { console.error('PAGE ERROR', err.message); process.exit(1); });
  await p.goto(pathToFileURL(path.resolve(__dirname, 'scene.html')).href);
  await p.evaluate(() => document.fonts.ready);
  const ff = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = s; f < e; f++) {
    const jpg = await p.evaluate(t => { draw(t); return document.getElementById('c').toDataURL('image/jpeg', 0.95).split(',')[1]; }, f / 30);
    if (!ff.stdin.write(Buffer.from(jpg, 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  const code = await new Promise(r => ff.on('close', r));
  await b.close(); process.exit(code);
})();
