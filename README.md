# Painel Agropecuário de MS

Portal de dados agropecuários de Mato Grosso do Sul, mantido pela SEMADESC.
Publicado em https://semadesc.github.io/painel-agro-ms/

Os dados são apresentados como as fontes publicam, sem cálculo nem correção feitos pelo painel.

## Fontes

| Fonte | Conjuntos | Atualização |
| --- | --- | --- |
| ZAE-MS (SEMADESC e Embrapa Solos) | Mapas do zoneamento agroecológico, de solos e de potencial de terras para irrigação; arquivos fornecidos pela SEMADESC, convertidos com os scripts de `ferramentas/zae` (os blocos do zoneamento ficam em `estatico/` e são copiados para o site na publicação) | manual |
| SIGA-MS (Aprosoja/MS) | Uso e ocupação do solo na 1ª e na 2ª safra, por município (SIGA-WEB, licença CC BY-NC 4.0) | semanal |
| SIGA-MS (Aprosoja/MS) | Área, produção e produtividade de soja e milho 2ª safra por município e safra | semanal |
| Aprosoja/MS | Preços diários em 12 praças; custo de produção de soja e milho | diária |
| IBGE (SIDRA) | PAM, PPM, PEVS (municípios) e LSPA (estado) | semanal |
| CONAB | Série histórica e levantamentos de grãos e cana-de-açúcar (estado) | semanal |
| MAPA | Valor Bruto da Produção (estado) | semanal |

## Estrutura

- `coleta/`: coletores em Python (`ibge.py`, `conab.py`, `aprosoja.py`, `mapa.py`).
- `data/`: arquivos coletados, em CSV, gravados pelo GitHub Actions.
- `src/`: páginas do site (Observable Framework), componentes (`src/components/util.js`),
  estilo (`src/estilo.css`) e carregadores que convertem os CSV em Parquet (`src/data/`).
- `ferramentas/gerar_paginas.py`: gera as páginas municipais do IBGE a partir de um modelo.
- `ferramentas/previa.py`: abre cada página num navegador e grava capturas e erros (ramo `previa`).

## Rotinas (GitHub Actions)

- `coleta.yml`: toda segunda-feira coleta todas as fontes; todos os dias coleta preços e custo da Aprosoja/MS.
- `site.yml`: monta e publica o site no GitHub Pages depois de cada coleta e de cada alteração em `src/`.
- `previa.yml`: monta o site e grava capturas de tela de todas as páginas, para conferência.

## Identidade visual

Manual de Identidade Visual do Governo de MS (2025): azul #004F9F, verde #009E3D, amarelo #FFD500,
fonte Avenir Next LT Pro. No painel, verde identifica os dados do SIGA-MS e da Aprosoja/MS,
e azul, os do IBGE, da CONAB e do MAPA.
