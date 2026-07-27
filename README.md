# Votação CLDF — PL 1882/2025 (Banco Master)

Site estático de data journalism sobre a votação do PL 1882/2025 na Câmara Legislativa
do Distrito Federal, que autorizava o BRB a comprar o Banco Master.

## Estrutura

```
/
├── index.html
├── css/styles.css
├── js/main.js
├── data/                  # gerado por scripts/build_data.py
├── assets/deputados/      # gerado por scripts/fetch_photos.py
└── scripts/
    ├── build_data.py      # CSVs -> JSON
    └── fetch_photos.py    # baixa e padroniza as fotos oficiais
```

## Rodar localmente

Os dados e as fotos já estão versionados em `data/` e `assets/`. Para
regenerá-los a partir dos CSVs de origem (`presenca_votacao_deputados.csv`,
`manifestacoes_PL_1882_2025.csv`):

```bash
python3 scripts/build_data.py
python3 scripts/fetch_photos.py   # requer Pillow: pip3 install Pillow
```

Para visualizar o site:

```bash
python3 -m http.server 8791
```

Depois abra http://localhost:8791.

## Fontes

- Dados: Câmara Legislativa do Distrito Federal (atas das sessões, painel de votação e presença).
- Fotos dos deputados: CLDF (https://www.cl.df.gov.br/deputados-2023-2026).
- Foto do governador: Paulo H. Carvalho/Agência Brasília, via Wikimedia Commons (CC BY 2.0).
