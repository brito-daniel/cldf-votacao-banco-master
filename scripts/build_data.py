#!/usr/bin/env python3
"""Converte os CSVs de origem em JSON para o site, normalizando nomes
e calculando agregados. Rodar com: python3 scripts/build_data.py
"""
import csv
import json
import re
import unicodedata
from collections import OrderedDict, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

PRESENCA_CSV = ROOT / "presenca_votacao_deputados.csv"
MANIFESTACOES_CSV = ROOT / "manifestacoes_PL_1882_2025.csv"

RELATORES = {
    "Parecer CDESCTMAT": "Relator CDESCTMAT",
    "Parecer CEOF": "Relator CEOF",
    "Parecer CCJ": "Relator CCJ",
}


def slugify(name: str) -> str:
    normalized = unicodedata.normalize("NFKD", name)
    without_accents = "".join(c for c in normalized if not unicodedata.combining(c))
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", without_accents).strip("-").lower()
    return slug


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def build_deputados():
    rows = read_csv(PRESENCA_CSV)
    deputados = []

    for row in rows:
        nome = row["Deputado"].strip()
        slug = slugify(nome)
        partido = row["Partido"].strip()
        presenca_ord = row["Presença 65ª Sessão Ordinária"].strip()
        presenca_ext = row["Presença 18ª Sessão Extraordinária"].strip()
        voto1 = row["Votação 1º Turno"].strip()
        voto2 = row["Votação 2º Turno"].strip()

        licenciado = presenca_ord.startswith("Ausente") and presenca_ext.startswith("Ausente")

        observacao = None
        if nome == "Thiago Manzoni":
            observacao = (
                "Esteve presente na 2ª sessão, mas não consta na lista de "
                "votação do 2º turno (não votou)."
            )

        def normaliza_voto(v: str) -> str:
            if v == "Sim":
                return "favor"
            if v == "Não":
                return "contra"
            if v == "Não votou":
                return "nao_votou"
            return "licenciado" if licenciado else "nao_aplicavel"

        deputados.append(
            OrderedDict(
                [
                    ("nome", nome),
                    ("slug", slug),
                    ("partido", partido),
                    ("licenciado", licenciado),
                    ("licenca_motivo", presenca_ord if licenciado else None),
                    ("presenca_ordinaria", presenca_ord),
                    ("presenca_extraordinaria", presenca_ext),
                    ("voto_turno1", voto1),
                    ("voto_turno2", voto2),
                    ("voto_turno1_normalizado", normaliza_voto(voto1)),
                    ("voto_turno2_normalizado", normaliza_voto(voto2)),
                    ("observacao", observacao),
                    ("relator", None),
                    ("foto", f"assets/deputados/{slug}.jpg"),
                ]
            )
        )

    return deputados


def marca_relatores(deputados, manifestacoes_por_slug):
    for dep in deputados:
        manifs = manifestacoes_por_slug.get(dep["slug"], [])
        for m in manifs:
            if m["tema"] in RELATORES:
                dep["relator"] = RELATORES[m["tema"]]


def build_manifestacoes():
    rows = read_csv(MANIFESTACOES_CSV)
    por_slug = defaultdict(list)
    for row in rows:
        nome = row["Deputado"].strip()
        slug = slugify(nome)
        por_slug[slug].append(
            OrderedDict(
                [
                    ("posicao", row["Posicao"].strip()),
                    ("tema", row["Tema"].strip()),
                    ("citacao", row["Citacao"].strip()),
                    ("sessao", row["Sessao"].strip()),
                ]
            )
        )
    return por_slug


def calcula_agregados(deputados):
    def totais(turno_key):
        favor = sum(1 for d in deputados if d[turno_key] == "favor")
        contra = sum(1 for d in deputados if d[turno_key] == "contra")
        return {"favor": favor, "contra": contra}

    turno1 = totais("voto_turno1_normalizado")
    turno2 = totais("voto_turno2_normalizado")

    partidos = OrderedDict()
    for d in deputados:
        if d["licenciado"]:
            continue
        p = partidos.setdefault(
            d["partido"],
            {
                "partido": d["partido"],
                "turno1": {"favor": 0, "contra": 0},
                "turno2": {"favor": 0, "contra": 0},
            },
        )
        if d["voto_turno1_normalizado"] in ("favor", "contra"):
            p["turno1"][d["voto_turno1_normalizado"]] += 1
        if d["voto_turno2_normalizado"] in ("favor", "contra"):
            p["turno2"][d["voto_turno2_normalizado"]] += 1

    lista_partidos = list(partidos.values())
    for p in lista_partidos:
        for turno in ("turno1", "turno2"):
            total = p[turno]["favor"] + p[turno]["contra"]
            p[turno]["total"] = total
            p[turno]["favor_pct"] = round(100 * p[turno]["favor"] / total, 1) if total else 0
            p[turno]["contra_pct"] = round(100 * p[turno]["contra"] / total, 1) if total else 0

    return {"turno1": turno1, "turno2": turno2, "partidos": lista_partidos}


def main():
    DATA_DIR.mkdir(exist_ok=True)

    deputados = build_deputados()
    manifestacoes_por_slug = build_manifestacoes()
    marca_relatores(deputados, manifestacoes_por_slug)
    agregados = calcula_agregados(deputados)

    presenca_json = {"agregados": agregados, "deputados": deputados}

    (DATA_DIR / "presenca_votacao.json").write_text(
        json.dumps(presenca_json, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (DATA_DIR / "manifestacoes.json").write_text(
        json.dumps(manifestacoes_por_slug, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    slugs_presenca = {d["slug"] for d in deputados}
    slugs_manifestacoes = set(manifestacoes_por_slug.keys())
    orfas = slugs_manifestacoes - slugs_presenca
    if orfas:
        print("AVISO: manifestações sem deputado correspondente em presenca_votacao_deputados.csv:")
        for s in sorted(orfas):
            print(f"  - {s}")

    print(f"OK: {len(deputados)} deputados, {sum(len(v) for v in manifestacoes_por_slug.values())} manifestações.")
    print(f"Turno 1: {agregados['turno1']}  Turno 2: {agregados['turno2']}")


if __name__ == "__main__":
    main()
