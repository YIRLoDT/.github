"""Re-render the README graphics from the HTML sources in this folder.

    pip install playwright pillow && python -m playwright install chromium
    python assets/src/render.py            # all graphics
    python assets/src/render.py hero join  # only some

Each <name>.html is screenshotted at 2x (element #g, transparent corners) to
assets/<name>.png. Graphics listed in PHOTO are also written as .webp (much
smaller for photographic content); the README uses the .webp for those.
"""
import functools, http.server, io, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image

SRC = Path(__file__).resolve().parent
ASSETS = SRC.parent
ALL = ["hero", "research", "highlights", "gallery", "join", "footer"]
PHOTO = {"gallery"}


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Quiet, directory=str(ASSETS))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def main(names):
    srv = serve()
    port = srv.server_address[1]
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch()
        except Exception:
            browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1400, "height": 1000}, device_scale_factor=2)
        for n in names:
            page.goto(f"http://127.0.0.1:{port}/src/{n}.html")
            page.evaluate("window.iconsReady || document.fonts.ready")
            page.wait_for_load_state("networkidle")
            png = page.locator("#g").screenshot(omit_background=True)
            if n in PHOTO:
                im = Image.open(io.BytesIO(png))
                im.save(ASSETS / f"{n}.webp", "WEBP", quality=82, method=6)
                print("wrote", f"{n}.webp")
            else:
                (ASSETS / f"{n}.png").write_bytes(png)
                print("wrote", f"{n}.png")
        browser.close()
    srv.shutdown()


if __name__ == "__main__":
    main(sys.argv[1:] or ALL)
