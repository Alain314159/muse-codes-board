# Muse Codes Board

Tablón multilingüe de códigos de invitación de Muse (ES EN PT HI HE AR KO ZH-TW DE FR),
con el código del autor fijado arriba con divulgación y formulario para que otros dejen el suyo.
En vivo: https://muse-codes-board.pages.dev/

## Editar
- Cambiar el código fijado: `PINNED_CODE` en `src/build.py` (y textos en `src/i18n.json`).
- Construir: `python3 src/build.py` → `dist/`. Tests: `python3 -m pytest tests/ -q`.
- Desplegar: Cloudflare Pages (proyecto `muse-codes-board`), KV binding `CODES` para `/api/codes`.

Tablón de la comunidad, sin afiliación con Meta.
