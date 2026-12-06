"""CADEMA - usa la API JSON (formato Tokko Broker) que alimenta su propia web."""
import json
from .base import Listing, get

name = "cadema"
API = "https://cademaprop.com.ar/api/properties.php?page={}&limit=30&sort=recent_desc&property_type=house"


def num(x):
    try:
        return float(x) or None
    except (TypeError, ValueError):
        return None


def run():
    page = 1
    while True:
        data = json.loads(get(API.format(page)))
        for p in data.get("objects", []):
            loc = p.get("location") or {}
            sale = next((o for o in p.get("operations") or [] if o.get("operation_type") == "Sale"), None)
            if not sale or "campana" not in (loc.get("full_location") or "").lower():
                continue  # solo ventas en Campana (tambien publican Zarate y otras zonas)
            price = (sale.get("prices") or [{}])[0]
            photos = sorted(p.get("photos") or [], key=lambda f: (not f.get("is_front_cover"), f.get("order", 0)))
            addr = p.get("real_address") or p.get("address") or ""
            barrio = loc.get("name") if loc.get("type") == "Neighborhood" else ""
            yield Listing(
                source=name,
                external_id=str(p["id"]),
                url=p.get("public_url") or "https://cademaprop.com.ar/propiedades/",
                title=p.get("publication_title") or addr,
                address=addr + (f", {barrio}" if barrio else ""),
                price=price.get("price"),
                currency=price.get("currency") or "",
                bedrooms=p.get("suite_amount") or None,
                bathrooms=p.get("bathroom_amount") or None,
                garages=p.get("parking_lot_amount") or None,
                area_m2=num(p.get("roofed_surface")) or num(p.get("total_surface")),
                description=(p.get("description") or "").strip(),
                images=[f["image"] for f in photos if f.get("image")],
            )
        if page >= (data.get("meta") or {}).get("total_pages", 1) or not data.get("objects"):
            break
        page += 1
