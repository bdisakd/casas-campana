"""Aitor Demarco Inmuebles - sitio hecho con Wasi, HTML completo desde el servidor."""
import re
from .base import Listing, get, meta, parse_price, parse_specs, dedupe

name = "aitor"
BASE = "https://demarcoinmuebles.com.ar"
TYPES = {1: "casa", 11: "casa-campestre", 10: "chalet", 20: "duplex", 33: "ph"}
LINK = re.compile(r'href="((?:https://demarcoinmuebles\.com\.ar)?/[a-z0-9-]+-venta-[a-z0-9-]+/(\d+))"')
IMG = re.compile(r'https://images?\.wasi\.co/[^\s"\'\)<>]+')


def parse(eid: str, href: str):
    url = href if href.startswith("http") else BASE + href
    html = get(url)
    text = re.sub(r"\s+", " ", re.sub(r"<(script|style)[^>]*>.*?</\1>|<[^>]+>", " ", html, flags=re.S))
    if "VENDIDO" in text:
        return None
    price, cur = parse_price(meta(html, "og:title") + " " + text)
    imgs = dedupe(i for i in IMG.findall(html) if "/empresas/" not in i and "/publicidad/" not in i)
    title = meta(html, "og:title") or eid
    tags = ", ".join(t for t in ("RETASADO", "NUEVO INGRESO") if t in text)
    return Listing(source=name, external_id=eid, url=url, title=title, price=price, currency=cur,
                   description=meta(html, "og:description") or meta(html, "description"),
                   images=imgs, tags=tags, **parse_specs(text))


def run():
    seen = {}
    for tid, slug in TYPES.items():
        for page in range(1, 20):
            html = get(f"{BASE}/s/{slug}/ventas?id_property_type={tid}&business_type%5B0%5D=for_sale&page={page}")
            new = {eid: href for href, eid in LINK.findall(html) if eid not in seen}
            if not new:
                break
            seen.update(new)
    for eid, href in seen.items():
        if "campana" not in href:  # el sitio mezcla Zarate y otras localidades
            continue
        try:
            item = parse(eid, href)
        except Exception as e:
            print("[err]", name, href, e)
            continue
        if item:
            yield item
