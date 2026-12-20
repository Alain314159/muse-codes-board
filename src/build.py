#!/usr/bin/env python3
"""Genera el sitio estático multilingüe en dist/. Editar código fijado: PINNED abajo."""
import html, json, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PINNED_CODE = "71XV07"          # AGOTADO 30/30 el 2026-12-19; cambiar aquí si hay código nuevo
PINNED_NAME = "Alain"
BASE = "https://muse-codes-board.pages.dev"
LANGS = ["es", "en", "pt", "hi", "he", "ar", "ko", "zh-tw", "de", "fr"]
NAMES = {"es": "Español", "en": "English", "pt": "Português", "hi": "हिन्दी", "he": "עברית",
         "ar": "العربية", "ko": "한국어", "zh-tw": "繁體中文", "de": "Deutsch", "fr": "Français"}

CSS = """*{box-sizing:border-box}body{font-family:system-ui,sans-serif;margin:0;background:#0f1115;color:#e8eaed;line-height:1.55}
main{max-width:760px;margin:auto;padding:20px}h1{font-size:1.9rem}nav a{color:#8ab4f8;margin-inline-end:10px}
.card{background:#1a1d24;border:1px solid #2c303a;border-radius:14px;padding:18px;margin:16px 0}
.pinned{border:2px solid #f9ab00;opacity:.75}.pinned .code{text-decoration:line-through}
.exhausted{border:2px solid #f28b82;background:#3a1f1f}.exhausted h2{margin-top:0;color:#f28b82}
.code{font-size:2rem;font-weight:800;letter-spacing:3px}
button{background:#8ab4f8;border:0;border-radius:9px;padding:10px 18px;font-weight:700;cursor:pointer}
input{width:100%;padding:11px;margin:6px 0 12px;border-radius:9px;border:1px solid #444;background:#111;color:#fff}
.row{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:10px 0;border-bottom:1px solid #2c303a}
.row .code{font-size:1.3rem}small{color:#9aa0a6}a{color:#8ab4f8}"""

JS = """async function load(){const r=await fetch('/api/codes');const d=await r.json();const el=document.getElementById('codes');
el.innerHTML=d.codes.map(c=>`<div class="row"><div><div class="code">${c.code}</div><small>${c.name} · ${c.date}</small></div>
<button onclick="cp('${c.code}',this)">${document.body.dataset.copy}</button></div>`).join('')||'<small>—</small>'}
function cp(t,b){navigator.clipboard.writeText(t);b.textContent=document.body.dataset.copied}
document.getElementById('f').addEventListener('submit',async e=>{e.preventDefault();const fd=new FormData(e.target);
const r=await fetch('/api/codes',{method:'POST',headers:{'content-type':'application/json'},
body:JSON.stringify({name:fd.get('name'),code:fd.get('code'),website:fd.get('website')})});
document.getElementById('msg').textContent=r.ok?document.body.dataset.ok:document.body.dataset.err;
if(r.ok){e.target.reset();load()}});load();"""

def page(lang, t):
    alt = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{BASE}/{l}/">' for l in LANGS)
    nav = " ".join(f'<a href="/{l}/">{NAMES[l]}</a>' for l in LANGS)
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": t["q1"], "acceptedAnswer": {"@type": "Answer", "text": t["a1"]}},
        {"@type": "Question", "name": t["q2"], "acceptedAnswer": {"@type": "Answer", "text": t["a2"]}}]}
    e = html.escape
    return f"""<!DOCTYPE html><html lang="{lang}" dir="{t['dir']}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t['title'])}</title><meta name="description" content="{e(t['desc'])}">
<link rel="canonical" href="{BASE}/{lang}/">{alt}
<link rel="alternate" hreflang="x-default" href="{BASE}/en/">
<meta property="og:title" content="{e(t['title'])}"><meta property="og:description" content="{e(t['desc'])}">
<meta property="og:type" content="website"><meta property="og:url" content="{BASE}/{lang}/">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}</style></head>
<body data-copy="{e(t['copy'])}" data-copied="{e(t['copied'])}" data-ok="{e(t['ok'])}" data-err="{e(t['err'])}">
<main><nav>{nav}</nav><h1>{e(t['h1'])}</h1>
<section class="card exhausted" role="alert"><h2>{e(t['exhaustedTitle'])}</h2><p>{e(t['exhaustedBody'])}</p></section>
<section class="card pinned"><small>📌 {e(t['pinned'])} · {PINNED_NAME}</small>
<div class="code">{PINNED_CODE}</div><p>{e(t['disclosure'])}</p></section>
<section class="card"><h2>{e(t['steps'])}</h2><ol><li>{e(t['step1'])}</li><li>{e(t['step2'])}</li><li>{e(t['step3'])}</li></ol></section>
<section class="card"><h2>{e(t['board'])}</h2><p>{e(t['boardNote'])}</p><div id="codes"></div></section>
<section class="card"><h2>{e(t['form'])}</h2><form id="f">
<label>{e(t['name'])}<input name="name" maxlength="40" required></label>
<label>{e(t['code'])}<input name="code" maxlength="12" pattern="[A-Za-z0-9]{{6,12}}" required></label>
<input name="website" tabindex="-1" autocomplete="off" style="display:none">
<button type="submit">{e(t['submit'])}</button><p id="msg"></p></form></section>
<section class="card"><h2>{e(t['faq'])}</h2><h3>{e(t['q1'])}</h3><p>{e(t['a1'])}</p>
<h3>{e(t['q2'])}</h3><p>{e(t['a2'])}</p><h3>{e(t['q3'])}</h3><p>{e(t['a3'])}</p></section>
</main><script>{JS}</script></body></html>"""

def main():
    i18n = json.loads((ROOT / "src/i18n.json").read_text(encoding="utf-8"))
    dist = ROOT / "dist"
    if dist.exists():
        shutil.rmtree(dist)
    for lang in LANGS:
        d = dist / lang
        d.mkdir(parents=True)
        (d / "index.html").write_text(page(lang, i18n[lang]), encoding="utf-8")
    (dist / "index.html").write_text(
        '<!DOCTYPE html><meta http-equiv="refresh" content="0;url=/en/">'
        f'<link rel="canonical" href="{BASE}/en/">', encoding="utf-8")
    shutil.copy(ROOT / "src/_worker.js", dist / "_worker.js")
    urls = "".join(f"<url><loc>{BASE}/{l}/</loc></url>" for l in LANGS)
    (dist / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>',
        encoding="utf-8")
    (dist / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    print("built", len(LANGS), "languages")

if __name__ == "__main__":
    main()
