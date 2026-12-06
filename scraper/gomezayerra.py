"""Gomez Ayerra - el detalle se arma con JavaScript, se usa navegador (Playwright)."""
import re
from .base import Listing, parse_price, parse_specs, dedupe
from .browser import browser_page, load, links, detail

name = "gomezayerra"
BASE = "https://gomezayerra.com.ar"


def parse(page, url: str):
    d = detail(page, url)
    title = d["title"].split("|")[0].strip()
    if not re.search(r"\b(casa|chalet|d[uú]plex)\b", title, re.I):
        return None
    price, cur = parse_price(d["text"])
    imgs = dedupe([d["og_image"]] + [i for i in d["imgs"] if "cloudinary" in i])
    return Listing(source=name, external_id=url.rstrip("/").split("/")[-1], url=url, title=title,
                   address=title.split("–")[-1].strip(), price=price, currency=cur,
                   description=d["desc"], images=imgs, **parse_specs(title + " " + d["text"]))


def run():
    with browser_page() as page:
        load(page, f"{BASE}/propiedades-en-venta-campana", scroll=10)
        for url in links(page, r"/propiedad/"):
            try:
                item = parse(page, url)
            except Exception as e:
                print("[err]", name, url, e)
                continue
            if item:
                yield item
