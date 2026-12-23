// Every frame is a pure function of time: draw(t) paints the whole picture for second t.
// So any frame can be checked alone, and several workers can render at once.
const g = document.getElementById('c').getContext('2d');
const FONT = '"Nirmala UI", "Noto Sans Devanagari", sans-serif';
const ease = x => { x = Math.min(1, Math.max(0, x)); return 1 - Math.pow(1 - x, 3); };

function wrap(text, width) {
  const rows = []; let row = '';
  for (const w of text.split(' ')) {
    if (row && g.measureText(row + ' ' + w).width > width) { rows.push(row); row = w; } else row = row ? row + ' ' + w : w;
  }
  return rows.concat(row);
}

function draw(t) {
  g.globalAlpha = 1; g.fillStyle = '#12161f'; g.fillRect(0, 0, 1080, 1920);
  // progress bars, one per caption
  const w = (1080 - 120 - 12 * (CAPS.length - 1)) / CAPS.length;
  CAPS.forEach(([a, b], i) => {
    const x = 60 + i * (w + 12);
    g.fillStyle = '#2c3446'; g.fillRect(x, 120, w, 10);
    g.fillStyle = '#ffb703'; g.fillRect(x, 120, w * Math.min(1, Math.max(0, (t - a) / (b - a))), 10);
  });
  const k = CAPS.findIndex(([a, b]) => t >= a && t < b); if (k < 0) return;
  const [a, , text] = CAPS[k], p = ease((t - a) / 0.35);
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = '#ffb703'; g.font = `700 340px ${FONT}`; g.globalAlpha = 0.18 * p; g.fillText(k + 1, 540, 620);
  g.globalAlpha = p; g.fillStyle = '#fff'; g.font = `700 84px ${FONT}`;
  wrap(text, 900).forEach((row, i, all) => g.fillText(row, 540, 1000 + (i - (all.length - 1) / 2) * 124 + 60 * (1 - p)));
}
