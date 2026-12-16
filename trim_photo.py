#!/usr/bin/env python3
"""Crops the empty white margin off product photos for the pricing PDF.

usage: trim_photo.py esp-upload/NAME.jpg [...]   ->   writes photos/NAME.jpg (max 1000px)
"""
import base64, json, pathlib, re, subprocess, sys, tempfile

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
HERE = pathlib.Path(__file__).resolve().parent
# Finds the bounding box of everything that is not near-white, in a headless page.
JS = """
const img = document.querySelector('img');
img.decode().then(() => {
  const w = img.naturalWidth, h = img.naturalHeight;
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d'); g.drawImage(img, 0, 0);
  const d = g.getImageData(0, 0, w, h).data;
  let x0 = w, y0 = h, x1 = -1, y1 = -1;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = (y * w + x) * 4;
    if (d[i] < 243 || d[i+1] < 243 || d[i+2] < 243) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  }
  document.title = JSON.stringify({w, h, x0, y0, x1, y1});
});
"""


def trim(src):
    src = pathlib.Path(src)
    b64 = base64.b64encode(src.read_bytes()).decode()
    with tempfile.TemporaryDirectory() as tmp:
        page = pathlib.Path(tmp) / "m.html"
        page.write_text(f'<!doctype html><title>pending</title><img src="data:image/jpeg;base64,{b64}"><script>{JS}</script>')
        dom = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--virtual-time-budget=8000", "--dump-dom",
                              page.as_uri()], capture_output=True, text=True).stdout
    b = json.loads(re.search(r"<title>(\{.*?\})</title>", dom).group(1).replace("&quot;", '"'))
    w, h = b["w"], b["h"]
    pad = round(0.03 * max(w, h))
    x0, y0 = max(0, b["x0"] - pad), max(0, b["y0"] - pad)
    x1, y1 = min(w - 1, b["x1"] + pad), min(h - 1, b["y1"] + pad)
    cw, ch = x1 - x0 + 1, y1 - y0 + 1
    dst = HERE / "photos" / src.name
    subprocess.run(["sips", "-c", str(ch), str(cw), "--cropOffset", str(y0), str(x0), str(src),
                    "-s", "format", "jpeg", "-s", "formatOptions", "88", "--out", str(dst)], check=True, capture_output=True)
    subprocess.run(["sips", "-Z", "1000", str(dst)], check=True, capture_output=True)
    print(f"{src.stem:30} {w}x{h} -> {cw}x{ch}")


if __name__ == "__main__":
    for path in sys.argv[1:]:
        trim(path)
