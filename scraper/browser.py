import os, re
from contextlib import contextmanager
from playwright.sync_api import sync_playwright
from .base import UA, DELAY

DEBUG = os.getenv("DEBUG_NETWORK") == "1"  # imprime las llamadas JSON que hace cada sitio


@contextmanager
def browser_page():
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_context(user_agent=UA, locale="es-AR").new_page()
        if DEBUG:
            page.on("response", lambda r: print("[net]", r.status, r.url) if "json" in (r.headers.get("content-type") or "") else None)
        try:
            yield page
        finally:
            b.close()


def load(page, url: str, scroll: int = 6):
    page.wait_for_timeout(int(DELAY * 1000))
    page.goto(url, wait_until="networkidle", timeout=60000)
    for _ in range(scroll):
        page.mouse.wheel(0, 4000)
        page.wait_for_timeout(700)


def links(page, pattern: str) -> list:
    hrefs = page.eval_on_selector_all("a[href]", "els => els.map(e => e.href)")
    return sorted({h.split("#")[0] for h in hrefs if re.search(pattern, h)})


def detail(page, url: str) -> dict:
    load(page, url, scroll=2)
    meta = lambda k: page.evaluate("k => (document.querySelector(`meta[property='${k}'],meta[name='${k}']`)||{}).content||''", k)
    return dict(
        title=page.title(),
        og_image=meta("og:image"),
        desc=meta("og:description") or meta("description"),
        text=page.inner_text("body"),
        imgs=page.eval_on_selector_all("img", "els => els.map(e => e.currentSrc || e.src)"),
    )
