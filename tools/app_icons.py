"""Draw an acorn's icon.svg as the PNG icons phones want when a page is installed as an app.

tools/build.py calls this for acorns with "pwa": true. It uses the same headless
Chrome as tools/preview.py, so there is still nothing to install from npm. The
PNGs go only into the build, never into site/, so they always match icon.svg and
the acorn's privacy stamp isn't affected.
"""
import base64, json, pathlib, re, subprocess, tempfile

import preview

# file name, size, share of the square the icon fills, painted background. iPhones and Android's
# "maskable" icons are cut to the system's own shape, so those get a full background.
ICONS = [
    ("app-icon-192.png", 192, 1, False),
    ("app-icon-512.png", 512, 1, False),
    ("app-icon-maskable-512.png", 512, 0.8, True),
    ("apple-touch-icon.png", 180, 1, True),
]

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
const jobs = %s, bg = %s, img = new Image(512, 512);
img.onload = () => {
  for (const [name, size, fill, solid] of jobs) {
    const c = document.createElement('canvas'), x = c.getContext('2d'), s = size * fill, at = (size - s) / 2;
    c.width = c.height = size;
    if (solid) { x.fillStyle = bg; x.fillRect(0, 0, size, size); }
    x.drawImage(img, at, at, s, s);
    const p = document.createElement('pre');
    p.textContent = name + '|' + c.toDataURL('image/png').split(',')[1] + '|';
    document.body.append(p);
  }
};
img.src = 'data:image/svg+xml;base64,%s';
</script></body>"""


def draw(svg, background):
    """{file name: PNG bytes} for an icon.svg's bytes. Raises RuntimeError without a working Chrome."""
    browser = preview.find_browser()
    if not browser:
        raise RuntimeError("no Chrome or Chromium found; install Chrome or set ACORNJAR_CHROME to its binary")
    with tempfile.TemporaryDirectory() as tmp:
        page = pathlib.Path(tmp) / "icons.html"
        page.write_text(PAGE % (json.dumps(ICONS), json.dumps(background), base64.b64encode(svg).decode()))
        try:
            r = subprocess.run([browser, *preview.flags(tmp), "--virtual-time-budget=4000", "--dump-dom", page.as_uri()],
                               capture_output=True, text=True, timeout=90)
        except subprocess.TimeoutExpired:
            raise RuntimeError("Chrome took too long")
    found = {n: base64.b64decode(d) for n, d in re.findall(r"<pre>([\w.-]+)\|([A-Za-z0-9+/=]+)\|", r.stdout)}
    if set(found) != {i[0] for i in ICONS}:
        raise RuntimeError(f"Chrome didn't draw the icons: {r.stderr[-400:]}")
    return found
