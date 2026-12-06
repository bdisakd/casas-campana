"""Gomez Ayerra - usa la API JSON que alimenta su propia web."""
import json
from .base import Listing, get

name = "gomezayerra"
API = "https://gomezayerra.com.ar/api/propiedades?operacion=Venta&orden=recientes&pagina={}&por_pagina=24"
TIPOS = {"casa", "dúplex", "duplex", "ph"}


def foto(u: str) -> str:
    # las fotos originales miden unos 5700 px: se piden mas livianas a Cloudinary
    return u.replace("/upload/", "/upload/w_1000,q_auto,f_auto/") if "/upload/" in u else u


def run():
    page = 1
    while True:
        data = json.loads(get(API.format(page)))
        for p in data.get("propiedades", []):
            if (p.get("tipo") or "").lower() not in TIPOS or "campana" not in (p.get("localidad") or "").lower():
                continue
            tags = list(p.get("etiquetas") or []) + (["reservado"] if p.get("estado") == "reservado" else [])
            yield Listing(
                source=name,
                external_id=p["slug"],
                url=f"https://gomezayerra.com.ar/propiedad/{p['slug']}",
                title=f"{p['tipo']} en venta – {(p.get('titulo') or '').strip()}",
                ptype=p["tipo"],
                address=p.get("direccion") or "",
                price=p.get("precio"),
                currency=p.get("moneda") or "",
                bedrooms=p.get("dormitorios") or None,
                bathrooms=p.get("banos") or None,
                garages=p.get("cocheras") or None,
                area_m2=p.get("cubierta") or p.get("superficie") or None,
                description=p.get("descripcion") or "",
                images=[foto(f["url"]) for f in p.get("fotos") or [] if f.get("url")],
                tags=", ".join(tags),
            )
        if page >= data.get("paginas", 1) or not data.get("propiedades"):
            break
        page += 1
