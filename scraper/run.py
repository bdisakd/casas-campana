"""Relevamiento diario: ejecuta cada adaptador y actualiza docs/data/propiedades.json."""
import json, os, sys, importlib, traceback, datetime as dt
from dataclasses import asdict

PATH = "docs/data/propiedades.json"
SOURCES = os.getenv("SOURCES", "aitor,gomezayerra,cadema").split(",")


def upsert(props: dict, l, now: dt.datetime) -> str:
    d, pid, today = asdict(l), f"{l.source}-{l.external_id}", now.date().isoformat()
    p = props.get(pid)
    if not p:
        p = props[pid] = {**d, "id": pid, "first_seen": now.isoformat() + "Z", "history": []}
    else:
        p.update({k: v for k, v in d.items() if v not in (None, "", [])})
    p["status"], p["last_seen"] = "active", now.isoformat() + "Z"
    p.pop("removed_on", None)
    h = p["history"]
    if l.price and (not h or (h[-1]["price"], h[-1]["currency"]) != (l.price, l.currency)):
        h.append({"date": today, "price": l.price, "currency": l.currency})
    return pid


def main() -> int:
    db = json.load(open(PATH, encoding="utf-8")) if os.path.exists(PATH) else {"properties": []}
    props = {p["id"]: p for p in db["properties"]}
    now = dt.datetime.utcnow().replace(microsecond=0)
    failed = []
    for name in SOURCES:
        seen = set()
        try:
            for l in importlib.import_module(f"scraper.{name}").run():
                seen.add(upsert(props, l, now))
        except Exception:
            traceback.print_exc()
            failed.append(name)
            continue
        if not seen:  # 0 resultados: seguramente el sitio cambio; no se marca nada como retirado
            print(f"[{name}] 0 resultados: revisar el adaptador")
            failed.append(name)
            continue
        for p in props.values():
            if p["source"] == name and p["status"] == "active" and p["id"] not in seen:
                p["status"], p["removed_on"] = "removed", now.date().isoformat()
        print(f"[{name}] {len(seen)} propiedades relevadas")
    out = {"updated": now.isoformat() + "Z", "properties": sorted(props.values(), key=lambda p: p["id"])}
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(out, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    if failed:
        print("Con problemas:", ", ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
