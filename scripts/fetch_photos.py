#!/usr/bin/env python3
"""Baixa as fotos oficiais dos deputados da CLDF (legislatura 2023-2026),
casa cada foto com os deputados de presenca_votacao_deputados.csv pelo nome
(slug sem acento) e salva versões padronizadas (quadradas) em
assets/deputados/<slug>.jpg.

Rodar com: python3 scripts/fetch_photos.py
"""
import csv
import re
import sys
import unicodedata
import urllib.request
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
PRESENCA_CSV = ROOT / "presenca_votacao_deputados.csv"
OUT_DIR = ROOT / "assets" / "deputados"

LISTAGEM_URL = "https://www.cl.df.gov.br/deputados-2023-2026"
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"

# Foto do governador Ibaneis Rocha (autor do PL) não está na listagem de
# deputados. Fonte: Wikimedia Commons, foto de Paulo H. Carvalho/Agência
# Brasília, licença CC BY 2.0 — https://commons.wikimedia.org/wiki/File:Ibaneis_Rocha,_January_2023_(cropped).jpg
IBANEIS_URL = (
    "https://upload.wikimedia.org/wikipedia/commons/4/48/"
    "Ibaneis_Rocha%2C_January_2023_%28cropped%29.jpg"
)

# Manuais: casos em que o nome exibido no site diverge do nome usado no CSV
# de votação (para não depender só de slugify).
NOME_OVERRIDES = {
    "rogerio-morro-da-cruz": "rogerio-morro-da-cruz",  # site acentua "Rogério", CSV não
    "fabio-felix": "fabio-felix",  # site "Felix", manifestações "Félix"
    "jorge-vianna": "jorge-vianna",  # site "Jorge Vianna", igual ao CSV
    "roosevelt-vilela": "roosevelt",  # CSV usa só "Roosevelt"
}


def slugify(name: str) -> str:
    normalized = unicodedata.normalize("NFKD", name)
    without_accents = "".join(c for c in normalized if not unicodedata.combining(c))
    return re.sub(r"[^a-zA-Z0-9]+", "-", without_accents).strip("-").lower()


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def parse_listagem(html: str) -> list[tuple[str, str]]:
    """Retorna lista de (nome, url_foto) na ordem em que aparecem na página."""
    img_pattern = re.compile(r'<img[^>]*src="([^"]*documents[^"]*\.jpg[^"]*)"[^>]*>')
    pares = []
    for m in img_pattern.finditer(html):
        img_url = m.group(1).replace("&amp;", "&")
        depois = html[m.end(): m.end() + 1500]
        nome_match = re.search(r">([A-ZÀ-Úa-zà-ú][^<>]{2,60})<", depois)
        if nome_match:
            pares.append((nome_match.group(1).strip(), img_url))
    return pares


def standardize_and_save(raw_bytes: bytes, dest: Path, size: int = 500, top_fraction: float = 0.1) -> None:
    """Recorta um quadrado padronizado. `top_fraction` ancora o recorte mais
    perto do topo da foto original (em vez de centralizar verticalmente),
    porque os retratos oficiais da CLDF têm a cabeça próxima da borda
    superior e um crop centralizado corta parte dela.
    """
    img = Image.open(BytesIO(raw_bytes)).convert("RGB")
    img = ImageOps.exif_transpose(img)
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = int((h - side) * top_fraction)
    img = img.crop((left, top, left + side, top + side)).resize((size, size), Image.LANCZOS)
    dest.parent.mkdir(parents=True, exist_ok=True)
    img.save(dest, "JPEG", quality=87)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    with PRESENCA_CSV.open(encoding="utf-8-sig", newline="") as f:
        deputados_csv = [row["Deputado"].strip() for row in csv.DictReader(f)]
    slugs_esperados = {slugify(n): n for n in deputados_csv}

    print(f"Baixando listagem: {LISTAGEM_URL}")
    html = fetch(LISTAGEM_URL).decode("utf-8", errors="replace")
    pares = parse_listagem(html)
    print(f"Encontrados {len(pares)} deputados na listagem da CLDF.")

    encontrados = {}
    for nome_site, url_foto in pares:
        slug = slugify(nome_site)
        slug = NOME_OVERRIDES.get(slug, slug)
        encontrados[slug] = (nome_site, url_foto)

    baixados, falhas = [], []
    for slug, nome_csv in slugs_esperados.items():
        if slug not in encontrados:
            falhas.append(nome_csv)
            continue
        nome_site, url_foto = encontrados[slug]
        dest = OUT_DIR / f"{slug}.jpg"
        try:
            raw = fetch(url_foto)
            standardize_and_save(raw, dest)
            baixados.append((nome_csv, nome_site, dest.name))
        except Exception as exc:  # noqa: BLE001
            falhas.append(f"{nome_csv} (erro ao baixar: {exc})")

    print(f"\nOK: {len(baixados)}/{len(slugs_esperados)} fotos baixadas e padronizadas em {OUT_DIR}")

    try:
        raw = fetch(IBANEIS_URL)
        # Foto já é um close-up (fonte diferente da listagem da CLDF); precisa
        # de mais margem no topo do que o padrão dos retratos oficiais.
        standardize_and_save(raw, ROOT / "assets" / "ibaneis-rocha.jpg", top_fraction=0.2)
        print("OK: foto do governador Ibaneis Rocha (Wikimedia Commons, CC BY 2.0)")
    except Exception as exc:  # noqa: BLE001
        falhas.append(f"Ibaneis Rocha (erro ao baixar: {exc})")

    if falhas:
        print("\nFALHAS — sem correspondência ou erro de download:")
        for f in falhas:
            print(f"  - {f}")
        sys.exit(1)


if __name__ == "__main__":
    main()
