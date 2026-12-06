"""CADEMA - el listado carga por JavaScript, se usa navegador (Playwright)."""
import re
from .base import Listing, parse_price, parse_specs, dedupe
from .browser import browser_page, load, links, detail

name = "cadema"
BASE = "https://cademaprop.com.ar"


def parse(page, url: str):
    d = detail(page, url)
    blob = d["title"] + " " + d["text"]
    if "campana" not in blob.lower():  # tambien publican Zarate y Exaltacion de la Cruz
        return None
    price, cur = parse_price(d["text"])
    imgs = dedupe([d["og_image"]] + [i for i in d["imgs"] if re.search(r"\.(jpe?g|png|webp)", i, re.I) and "logo" not in i])
    return Listing(source=name, external_id=url.rstrip("/").split("/")[-1], url=url,
                   title=d["title"].split("|")[0].strip(), price=price, currency=cur,
                   description=d["desc"], images=imgs, **parse_specs(d["text"]))


def run():
    with browser_page() as page:
        load(page, f"{BASE}/propiedades/?tipo=house&operation=sale", scroll=10)
        for url in links(page, r"cademaprop\.com\.ar/propiedad(?:es)?/[^/?#]+"):
            try:
                item = parse(page, url)
            except Exception as e:
                print("[err]", name, url, e)
                continue
            if item:
                yield item
