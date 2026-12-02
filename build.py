import json
import shutil
from pathlib import Path
from jinja2 import Environment, FileSystemLoader

SITE_URL = "https://tvojadomena.com"  # Kasnije zamijeni svojom pravom domenom
DEFAULT_LANG = "bs"
POPULAR_LIMIT = 12

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
TEMPLATES_DIR = ROOT / "templates"
STATIC_DIR = ROOT / "static"
DIST_DIR = ROOT / "dist"

# Prioritetna lista popularnih vozila: (model_slug, dio_engine_slug_ili_None_za_prvi_motor)
POPULAR_PICKS = [
    ("golf-7", "2-0-tdi"),
    ("golf-6", "2-0-tdi"),
    ("golf-5", "1-9-tdi"),
    ("passat-b8", "2-0-tdi"),
    ("passat-b7", "2-0-tdi"),
    ("passat-b6", "2-0-tdi"),
    ("caddy-4", "2-0-tdi"),
    ("amarok-1", "2-0-tdi"),
    ("octavia-a7", "2-0-tdi"),
    ("a4-b8", "2-0-tdi"),
    ("serija-3-f30", "320d"),
    ("c-w204", "220"),
]

# Najčešće ponavljajuće fraze i oznake u vrijednostima vozila (bs ostaje nepromijenjen)
VALUE_REPLACEMENTS = {
    "en": {
        "Uložak filtera (Cartridge)": "Filter cartridge",
        "Uložak filtera": "Filter cartridge",
        "Navojni filter (Spin-on)": "Spin-on oil filter",
        "Navojni filter": "Spin-on oil filter",
        "Panelni filter": "Panel filter",
        "Integrisan u rezervoaru": "In-tank (integrated)",
        "Polen filter sa aktivnim ugljem": "Activated carbon cabin filter",
        "alergen filter": "allergen filter",
        "Fabrički LED modul": "Factory LED module",
        "Osvjetljenje krivine u faru:": "Cornering light in headlight:",
        "10.000–15.000 km / 1 god.": "10,000–15,000 km / 1 yr",
        "15.000 km / 1 god. (LongLife fabrički 30.000 km)": "15,000 km / 1 yr (LongLife factory 30,000 km)",
        "LongLife fabrički": "LongLife factory",
        "Konverter obrtnog momenta": "Torque converter",
        "brzinski automatik": "-speed automatic",
        "Plivajući": "Dual-mass",
        "Manuelni": "Manual",
        "manuelni": "manual",
        "Automatik": "Automatic",
        "brzina": "speeds",
        "zamajac": "flywheel",
        "zamjena": "replacement",
        "ljubičasti": "violet",
        "zeleni": "green",
        "crveni": "red",
        "bez Start-Stop": "without Start-Stop",
        "sa Start-Stop": "with Start-Stop",
        "dnevno svjetlo": "daytime running light",
        "žmigavac": "turn signal",
        "grijači": "glow plugs",
        "grijač": "glow plug",
        "fabrički": "factory",
        "preporuka": "recommended",
        "godine": "years",
        "godina": "years",
        "1 god.": "1 yr",
        "god.": "yr",
        "ili": "or",
    },
    "de": {
        "Uložak filtera (Cartridge)": "Filtereinsatz",
        "Uložak filtera": "Filtereinsatz",
        "Navojni filter (Spin-on)": "Anschraubfilter",
        "Navojni filter": "Anschraubfilter",
        "Panelni filter": "Plattenfilter",
        "Integrisan u rezervoaru": "Im Tank integriert",
        "Polen filter sa aktivnim ugljem": "Aktivkohle-Innenraumfilter",
        "alergen filter": "Allergenfilter",
        "Fabrički LED modul": "Werkseitiges LED-Modul",
        "Osvjetljenje krivine u faru:": "Abbiegelicht im Scheinwerfer:",
        "10.000–15.000 km / 1 god.": "10.000–15.000 km / 1 Jahr",
        "15.000 km / 1 god. (LongLife fabrički 30.000 km)": "15.000 km / 1 Jahr (LongLife ab Werk 30.000 km)",
        "LongLife fabrički": "LongLife ab Werk",
        "Konverter obrtnog momenta": "Drehmomentwandler",
        "brzinski automatik": "-Gang-Automatik",
        "Plivajući": "Zweimassen",
        "Manuelni": "Schaltgetriebe",
        "manuelni": "Schaltgetriebe",
        "Automatik": "Automatik",
        "brzina": "Gänge",
        "zamajac": "Schwungrad",
        "zamjena": "Wechsel",
        "ljubičasti": "violett",
        "zeleni": "grün",
        "crveni": "rot",
        "bez Start-Stop": "ohne Start-Stopp",
        "sa Start-Stop": "mit Start-Stopp",
        "dnevno svjetlo": "Tagfahrlicht",
        "žmigavac": "Blinker",
        "grijači": "Glühkerzen",
        "grijač": "Glühkerze",
        "fabrički": "ab Werk",
        "preporuka": "Empfehlung",
        "godine": "Jahre",
        "godina": "Jahre",
        "1 god.": "1 Jahr",
        "god.": "Jahr",
        "ili": "oder",
    },
    "fr": {
        "Uložak filtera (Cartridge)": "Cartouche filtrante",
        "Uložak filtera": "Cartouche filtrante",
        "Navojni filter (Spin-on)": "Filtre à visser",
        "Navojni filter": "Filtre à visser",
        "Panelni filter": "Filtre plat",
        "Integrisan u rezervoaru": "Intégré au réservoir",
        "Polen filter sa aktivnim ugljem": "Filtre d'habitacle à charbon actif",
        "alergen filter": "filtre anti-allergènes",
        "Fabrički LED modul": "Module LED d'origine",
        "Osvjetljenje krivine u faru:": "Éclairage d'intersection dans le phare :",
        "10.000–15.000 km / 1 god.": "10 000–15 000 km / 1 an",
        "15.000 km / 1 god. (LongLife fabrički 30.000 km)": "15 000 km / 1 an (LongLife d'origine 30 000 km)",
        "LongLife fabrički": "LongLife d'origine",
        "Konverter obrtnog momenta": "Convertisseur de couple",
        "brzinski automatik": " vitesses automatique",
        "Plivajući": "Volant bimasse",
        "Manuelni": "Boîte manuelle",
        "manuelni": "boîte manuelle",
        "Automatik": "Boîte automatique",
        "brzina": "vitesses",
        "zamajac": "volant moteur",
        "zamjena": "remplacement",
        "ljubičasti": "violet",
        "zeleni": "vert",
        "crveni": "rouge",
        "bez Start-Stop": "sans Start-Stop",
        "sa Start-Stop": "avec Start-Stop",
        "dnevno svjetlo": "feu de jour",
        "žmigavac": "clignotant",
        "grijači": "bougies de préchauffage",
        "grijač": "bougie de préchauffage",
        "fabrički": "d'origine",
        "preporuka": "recommandation",
        "godine": "ans",
        "godina": "ans",
        "1 god.": "1 an",
        "god.": "an",
        "ili": "ou",
    },
    "es": {
        "Uložak filtera (Cartridge)": "Cartucho de filtro",
        "Uložak filtera": "Cartucho de filtro",
        "Navojni filter (Spin-on)": "Filtro roscado",
        "Navojni filter": "Filtro roscado",
        "Panelni filter": "Filtro de panel",
        "Integrisan u rezervoaru": "Integrado en el depósito",
        "Polen filter sa aktivnim ugljem": "Filtro de habitáculo de carbón activo",
        "alergen filter": "filtro antialérgenos",
        "Fabrički LED modul": "Módulo LED de fábrica",
        "Osvjetljenje krivine u faru:": "Luz de giro en el faro:",
        "10.000–15.000 km / 1 god.": "10.000–15.000 km / 1 año",
        "15.000 km / 1 god. (LongLife fabrički 30.000 km)": "15.000 km / 1 año (LongLife de fábrica 30.000 km)",
        "LongLife fabrički": "LongLife de fábrica",
        "Konverter obrtnog momenta": "Convertidor de par",
        "brzinski automatik": " velocidades automático",
        "Plivajući": "Bimasa",
        "Manuelni": "Manual",
        "manuelni": "manual",
        "Automatik": "Automático",
        "brzina": "velocidades",
        "zamajac": "volante motor",
        "zamjena": "sustitución",
        "ljubičasti": "violeta",
        "zeleni": "verde",
        "crveni": "rojo",
        "bez Start-Stop": "sin Start-Stop",
        "sa Start-Stop": "con Start-Stop",
        "dnevno svjetlo": "luz diurna",
        "žmigavac": "intermitente",
        "grijači": "calentadores",
        "grijač": "calentador",
        "fabrički": "de fábrica",
        "preporuka": "recomendación",
        "godine": "años",
        "godina": "años",
        "1 god.": "1 año",
        "god.": "año",
        "ili": "o",
    },
}


def localize_value(val, lang: str):
    if lang == "bs" or val is None:
        return val
    if isinstance(val, str):
        repl = VALUE_REPLACEMENTS.get(lang, {})
        out = val
        for old, new in repl.items():
            out = out.replace(old, new)
        return out
    if isinstance(val, list):
        return [localize_value(item, lang) for item in val]
    if isinstance(val, dict):
        return {k: localize_value(v, lang) for k, v in val.items()}
    return val


def load_json(path: Path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_html(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def build_popular_vehicles(catalog: list[dict], limit: int = POPULAR_LIMIT) -> list[dict]:
    popular = []
    used_ids = set()

    for model_slug, engine_hint in POPULAR_PICKS:
        if len(popular) >= limit:
            break

        match = None
        for item in catalog:
            if item["id"] in used_ids or item["model_slug"] != model_slug:
                continue
            if not engine_hint or engine_hint in item["engine_slug"]:
                match = item
                break

        # Ako traženi motor tog modela još nije u katalogu, uzmi prvi slobodan motor tog modela
        if not match:
            for item in catalog:
                if item["id"] not in used_ids and item["model_slug"] == model_slug:
                    match = item
                    break

        if match:
            popular.append(match)
            used_ids.add(match["id"])

    # Dopuni preostala mjesta drugim modelima (po mogućnosti različitim model_slug)
    seen_models = {p["model_slug"] for p in popular}
    for item in catalog:
        if len(popular) >= limit:
            break
        if item["id"] not in used_ids and item["model_slug"] not in seen_models:
            popular.append(item)
            used_ids.add(item["id"])
            seen_models.add(item["model_slug"])

    # Ako i dalje fali do limita, popuni bilo kojim preostalim stavkama
    for item in catalog:
        if len(popular) >= limit:
            break
        if item["id"] not in used_ids:
            popular.append(item)
            used_ids.add(item["id"])

    return popular


def build():
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True)

    shutil.copytree(STATIC_DIR, DIST_DIR / "static")

    locales = {}
    for file in sorted((DATA_DIR / "locales").glob("*.json")):
        lang = file.stem
        locales[lang] = load_json(file)

    all_langs = list(locales.keys())

    vehicles = []
    for file in sorted((DATA_DIR / "vehicles").glob("*.json")):
        vehicles.append(load_json(file))

    env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)), autoescape=True)
    index_tpl = env.get_template("index.html")
    vehicle_tpl = env.get_template("vehicle.html")
    compare_tpl = env.get_template("compare.html")

    # Katalog za pretragu i poređenje
    catalog = []
    full_vehicles = []
    for v in vehicles:
        # Automatski izvuci year_from i year_to iz "2012–2020" ako nisu eksplicitno upisani
        parts = [int(p.strip()) for p in v["years"].replace("-", "–").split("–") if p.strip().isdigit()]
        y_from = v.get("year_from", parts[0] if len(parts) >= 1 else 2000)
        y_to = v.get("year_to", parts[1] if len(parts) >= 2 else 2026)

        for e in v["engines"]:
            vid = f"{v['brand_slug']}-{v['model_slug']}-{e['slug']}"
            codes_str = ", ".join(e.get("engine_codes", []))
            catalog.append({
                "id": vid,
                "brand": v["brand"],
                "brand_slug": v["brand_slug"],
                "model": v["model"],
                "model_slug": v["model_slug"],
                "years": v["years"],
                "year_from": y_from,
                "year_to": y_to,
                "engine": e["name"],
                "engine_slug": e["slug"],
                "codes": codes_str,
                "url": f"{v['brand_slug']}/{v['model_slug']}/{e['slug']}/"
            })
            full_vehicles.append({
                "id": vid,
                "brand": v["brand"],
                "model": v["model"],
                "years": v["years"],
                "engine": e["name"],
                "specs": e["specs"]
            })

    popular_vehicles = build_popular_vehicles(catalog, POPULAR_LIMIT)

    sitemap_urls = []

    for lang, t in locales.items():
        alt_home = {l: f"{SITE_URL}/{l}/" for l in all_langs}
        rel_home = {l: f"/{l}/" for l in all_langs}

        home_html = index_tpl.render(
            t=t,
            all_langs=all_langs,
            page_title=f"{t['site_name']} – {t['site_tagline']}",
            page_desc=t["home_subtitle"],
            canonical_url=f"{SITE_URL}/{lang}/",
            alt_urls=alt_home,
            rel_urls=rel_home,
            catalog=catalog,
            popular_vehicles=popular_vehicles,
            catalog_json=json.dumps(catalog, ensure_ascii=False),
        )
        write_html(DIST_DIR / lang / "index.html", home_html)
        sitemap_urls.append(f"{SITE_URL}/{lang}/")

        # Stranica za poređenje vozila (/bs/uporedi/, /en/compare/, /de/vergleich/)
        comp_slug = t["compare_slug"]
        alt_comp = {l: f"{SITE_URL}/{l}/{locales[l]['compare_slug']}/" for l in all_langs}
        rel_comp = {l: f"/{l}/{locales[l]['compare_slug']}/" for l in all_langs}

        lang_full_vehicles = [
            {**item, "specs": localize_value(item["specs"], lang)}
            for item in full_vehicles
        ]

        comp_html = compare_tpl.render(
            t=t,
            all_langs=all_langs,
            page_title=f"{t['compare_title']} – {t['site_name']}",
            page_desc=t["compare_subtitle"],
            canonical_url=f"{SITE_URL}/{lang}/{comp_slug}/",
            alt_urls=alt_comp,
            rel_urls=rel_comp,
            full_vehicles_json=json.dumps(lang_full_vehicles, ensure_ascii=False),
            labels_json=json.dumps(t["labels"], ensure_ascii=False),
            values_json=json.dumps(t["values"], ensure_ascii=False),
        )
        write_html(DIST_DIR / lang / comp_slug / "index.html", comp_html)
        sitemap_urls.append(f"{SITE_URL}/{lang}/{comp_slug}/")

        if lang == DEFAULT_LANG:
            supported_langs_json = json.dumps(all_langs, ensure_ascii=False)
            fallback_lang = "en" if "en" in all_langs else DEFAULT_LANG
            redirect_html = f"""<!doctype html>
<html lang="{DEFAULT_LANG}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Redirecting...</title>
  <script>
    (function () {{
      const supported = new Set({supported_langs_json});
      const fallback = "{fallback_lang}";
      const langs = Array.isArray(navigator.languages) && navigator.languages.length
        ? navigator.languages
        : [navigator.language || ""];

      let target = null;
      for (const raw of langs) {{
        const code = String(raw || "").toLowerCase().replace("_", "-");
        const base = code.split("-")[0];

        if (supported.has(code)) {{
          target = code;
          break;
        }}
        if (supported.has(base)) {{
          target = base;
          break;
        }}
        if ((base === "hr" || base === "sr") && supported.has("bs")) {{
          target = "bs";
          break;
        }}
      }}

      window.location.replace("/" + (target || fallback) + "/");
    }})();
  </script>
  <noscript>
    <meta http-equiv="refresh" content="0; url=/{DEFAULT_LANG}/">
  </noscript>
</head>
<body></body>
</html>"""
            write_html(DIST_DIR / "index.html", redirect_html)

        # Stranice vozila i motora
        for v in vehicles:
            for e in v["engines"]:
                vid = f"{v['brand_slug']}-{v['model_slug']}-{e['slug']}"
                rel_path = f"{v['brand_slug']}/{v['model_slug']}/{e['slug']}/"
                alt_vehicle = {l: f"{SITE_URL}/{l}/{rel_path}" for l in all_langs}
                rel_vehicle = {l: f"/{l}/{rel_path}" for l in all_langs}

                title = t["seo"]["vehicle_title"].format(
                    brand=v["brand"], model=v["model"], engine=e["name"]
                )
                desc = t["seo"]["vehicle_desc"].format(
                    brand=v["brand"], model=v["model"], engine=e["name"]
                )

                localized_engine = {**e, "specs": localize_value(e["specs"], lang)}

                v_html = vehicle_tpl.render(
                    t=t,
                    all_langs=all_langs,
                    page_title=title,
                    page_desc=desc,
                    canonical_url=f"{SITE_URL}/{lang}/{rel_path}",
                    alt_urls=alt_vehicle,
                    rel_urls=rel_vehicle,
                    vehicle=v,
                    engine=localized_engine,
                    vehicle_id=vid,
                )
                write_html(DIST_DIR / lang / rel_path / "index.html", v_html)
                sitemap_urls.append(f"{SITE_URL}/{lang}/{rel_path}")

    sitemap_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(f"  <url><loc>{url}</loc></url>" for url in sitemap_urls)
        + "\n</urlset>\n"
    )
    write_html(DIST_DIR / "sitemap.xml", sitemap_xml)

    robots_txt = f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n"
    write_html(DIST_DIR / "robots.txt", robots_txt)

    print(f"Build završen! Generisano ukupno {len(sitemap_urls)} stranica u folderu 'dist/'.")


if __name__ == "__main__":
    build()