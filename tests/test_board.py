import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGS = ["es", "en", "pt", "hi", "he", "ar", "ko", "zh-tw", "de", "fr"]

def setup_module():
    subprocess.run([sys.executable, str(ROOT / "src/build.py")], check=True)

def test_all_languages_built_with_pinned_code_and_disclosure():
    for lang in LANGS:
        html = (ROOT / "dist" / lang / "index.html").read_text(encoding="utf-8")
        assert "71XV07" in html and "hreflang" in html and "<title>" in html
        assert 'id="f"' in html  # formulario para dejar código
        assert "30/30" in html and 'class="card exhausted"' in html
        assert "cp('71XV07'" not in html  # agotado: sin botón de copiar

def test_rtl_languages():
    for lang in ("he", "ar"):
        assert 'dir="rtl"' in (ROOT / "dist" / lang / "index.html").read_text(encoding="utf-8")

def test_sitemap_and_worker():
    sm = (ROOT / "dist/sitemap.xml").read_text(encoding="utf-8")
    assert sm.count("<url>") == len(LANGS)
    worker = (ROOT / "dist/_worker.js").read_text(encoding="utf-8")
    assert "/api/codes" in worker and "honeypot" in worker

def test_i18n_complete():
    i18n = json.loads((ROOT / "src/i18n.json").read_text(encoding="utf-8"))
    keys = set(i18n["en"])
    for lang in LANGS:
        assert set(i18n[lang]) == keys, lang
        assert "71XV07" in i18n[lang]["disclosure"]
