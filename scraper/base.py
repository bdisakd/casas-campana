import re, time, os, requests
from dataclasses import dataclass, field

UA = "Mozilla/5.0 (compatible; CasasCampanaBot/1.0)"
DELAY = float(os.getenv("REQUEST_DELAY", "1.5"))  # segundos entre pedidos


@dataclass
class Listing:
    source: str
    external_id: str
    url: str
    title: str = ""
    ptype: str = "Casa"
    locality: str = "Campana"
    address: str = ""
    price: float | None = None
    currency: str = ""
    bedrooms: int | None = None
    bathrooms: int | None = None
    garages: int | None = None
    area_m2: float | None = None
    description: str = ""
    images: list = field(default_factory=list)
    tags: str = ""


def get(url: str) -> str:
    time.sleep(DELAY)
    r = requests.get(url, headers={"User-Agent": UA}, timeout=30)
    r.raise_for_status()
    return r.text


def meta(html: str, key: str) -> str:
    for p in (rf'<meta[^>]+(?:property|name)=["\']{key}["\'][^>]*content=["\']([^"\']*)',
              rf'<meta[^>]+content=["\']([^"\']*)["\'][^>]*(?:property|name)=["\']{key}["\']'):
        m = re.search(p, html, re.I)
        if m:
            return m.group(1).strip()
    return ""


def parse_price(text: str):
    m = re.search(r"(US\$|U\$S|USD|\$)\s*(\d[\d\.,]*)", text, re.I)
    if not m:
        return None, ""
    n = float(re.sub(r"\D", "", m.group(2)) or 0)
    return (n or None), ("ARS" if m.group(1) == "$" else "USD")


def _int(pat: str, text: str):
    m = re.search(pat, text, re.I)
    return int(m.group(1)) if m else None


def parse_specs(text: str) -> dict:
    a = re.search(r"(\d[\d\.,]*)\s*m(?:2|²)\s*(?:cub|const)", text, re.I) or re.search(r"(\d[\d\.,]*)\s*m(?:2|²)", text, re.I)
    return dict(
        bedrooms=_int(r"(\d+)\s*(?:dormitorio|dorm\b|habitaci)", text),
        bathrooms=_int(r"(\d+)\s*ba[ñn]o", text),
        garages=_int(r"(\d+)\s*(?:cochera|garaje)", text),
        area_m2=float(re.sub(r"\D", "", a.group(1))) if a else None,
    )


def dedupe(items):
    return list(dict.fromkeys(i for i in items if i))
