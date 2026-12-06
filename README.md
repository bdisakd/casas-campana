# Casas en venta en Campana (versión GitHub, sin servidor)

- `scraper/`: un adaptador por inmobiliaria (Aitor Demarco, Gómez Ayerra, CADEMA) y `run.py`, que actualiza `docs/data/propiedades.json` (propiedades, fotos e historial de precios).
- `.github/workflows/relevamiento.yml`: GitHub Actions ejecuta el relevamiento todos los días a las 6:00 (Argentina) y guarda el resultado en el repositorio.
- `docs/`: la plataforma web (GitHub Pages). Lee el archivo JSON y permite buscar, filtrar y ver fotos.

Si un sitio cambia su diseño, el relevamiento queda marcado como fallido en la pestaña Actions y GitHub envía un mail.
Para diagnosticar un sitio, ejecutá el workflow a mano y revisá el paso "Relevar inmobiliarias".
