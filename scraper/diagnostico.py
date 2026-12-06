"""Diagnostico: guarda en docs/data/diagnostico.txt como cargan Gomez Ayerra y CADEMA."""
import re
from scraper.browser import browser_page

OUT = []
SITES = {
    "gomezayerra": ("https://gomezayerra.com.ar/propiedades-en-venta-campana", r"/propiedad/"),
    "cadema": ("https://cademaprop.com.ar/propiedades/?tipo=house", r"cademaprop\.com\.ar/propiedad"),
}


def p(*a):
    OUT.append(" ".join(str(x) for x in a))


def goto(page, url, wait=7000):
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(wait)
        for _ in range(4):
            page.mouse.wheel(0, 4000)
            page.wait_for_timeout(800)
    except Exception as e:
        p("ERROR al cargar:", repr(e)[:300])


def probe(name, url, pat):
    p("=" * 60, name, url)
    with browser_page() as page:
        net = []
        page.on("response", lambda r: net.append(f"{r.status} {r.url}") if "json" in (r.headers.get("content-type") or "") else None)
        goto(page, url)
        p("titulo:", page.title(), "| largo html:", len(page.content()))
        hrefs = page.eval_on_selector_all("a[href]", "els => els.map(e => e.href)")
        cand = sorted({h.split("#")[0] for h in hrefs if re.search(pat, h)})
        p("links totales:", len(hrefs), "| candidatos:", len(cand))
        for h in cand[:6]:
            p("  candidato:", h)
        p("otros links (muestra):", sorted({h for h in hrefs if h not in cand})[:15])
        p("llamadas JSON:", net[:25])
        p("texto visible:", re.sub(r"\s+", " ", page.inner_text("body"))[:500])
        if not cand:
            return
        p("-" * 40, "FICHA", cand[0])
        goto(page, cand[0], 6000)
        html = page.content()
        text = re.sub(r"\s+", " ", page.inner_text("body"))
        p("titulo:", page.title())
        p("og:image:", page.evaluate("() => (document.querySelector(\"meta[property='og:image']\")||{}).content||''"))
        p("texto ficha:", text[:900])
        p("precios en texto:", re.findall(r"(?:US\$|U\$S|USD|\$)\s*\d[\d\.,]*", text)[:6])
        imgs = page.eval_on_selector_all("img", """els => els.slice(0,30).map(e => ({src:e.getAttribute('src'), ds:e.getAttribute('data-src'), ss:(e.getAttribute('srcset')||'').slice(0,100), cur:e.currentSrc, w:e.naturalWidth}))""")
        p("cantidad de <img>:", len(imgs))
        for i in imgs[:20]:
            p("  img:", i)
        p("fondos css:", page.eval_on_selector_all("*", "els => els.map(e => getComputedStyle(e).backgroundImage).filter(b => b && b !== 'none').slice(0,10)"))
        p("urls de imagen en el html:", sorted(set(re.findall(r"https?://[^\s\"'\\)<>]+\.(?:jpe?g|png|webp)[^\s\"'\\)<>]*", html, re.I)))[:15])


for n, (u, pt) in SITES.items():
    try:
        probe(n, u, pt)
    except Exception as e:
        p("FALLO", n, repr(e)[:300])
import os
os.makedirs("docs/data", exist_ok=True)
open("docs/data/diagnostico.txt", "w", encoding="utf-8").write("\n".join(OUT))
print("\n".join(OUT)[:3000])
