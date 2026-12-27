"""Build link.c2coder.eu: content/content.json + templates/index.html -> dist/ (Czech at /, English at /en/)."""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from datetime import date
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
PATHS = {"cs": "/", "en": "/en/"}


def asset_version() -> str:
    """Goes into ?v= of css/js links, so a deploy is never mixed with cached files."""
    files = sorted(f for f in (ROOT / "assets").rglob("*") if f.suffix in (".css", ".js"))
    return hashlib.sha1(b"".join(f.read_bytes() for f in files)).hexdigest()[:8]


def build() -> None:
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(ROOT / "assets", DIST / "assets")
    shutil.copy(ROOT / "assets" / "icons" / "favicon.ico", DIST / "favicon.ico")
    shutil.copy2(ROOT / "CNAME", DIST / "CNAME")

    data = json.loads((ROOT / "content" / "content.json").read_text(encoding="utf-8"))
    base = "https://" + (ROOT / "CNAME").read_text().strip()
    template = Environment(loader=FileSystemLoader(ROOT / "templates")).get_template("index.html")
    v = asset_version()

    for lang, path in PATHS.items():
        s = data[lang]
        jsonld = {
            "@context": "https://schema.org",
            "@type": "ProfilePage",
            "name": s["title"],
            "url": base + path,
            "inLanguage": lang,
            "mainEntity": {
                "@type": "Person",
                "name": "C2Coder",
                "url": "https://c2coder.eu/",
                "description": s["description"],
                "image": base + "/assets/icons/icon-512.png",
                "sameAs": ["https://c2coder.eu/", "https://photo.c2coder.eu/"] + [l["url"] for l in data["links"]],
            },
        }
        out = DIST / path.lstrip("/") / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(template.render(
            s=s, lang=lang, paths=PATHS, base=base, v=v, links=data["links"],
            jsonld=json.dumps(jsonld, ensure_ascii=False).replace("<", "\\u003c"),
        ), encoding="utf-8")

    today = date.today().isoformat()
    urls = "".join(f"  <url><loc>{base}{p}</loc><lastmod>{today}</lastmod></url>\n" for p in PATHS.values())
    (DIST / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding="utf-8")
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {base}/sitemap.xml\n", encoding="utf-8")


def serve() -> None:
    from livereload import Server

    build()
    server = Server()
    for pattern in ["templates/**", "content/*.json", "assets/**"]:
        server.watch(str(ROOT / pattern), build)
    server.serve(root=str(DIST), host="127.0.0.1", port=8002)


if __name__ == "__main__":
    serve() if "--serve" in sys.argv else build()
