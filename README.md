# Painel Agropecuário de MS

Portal de dados agropecuários de Mato Grosso do Sul, mantido pela SEMADESC.
Publicado em https://semadesc.github.io/painel-agro-ms/

Os dados são apresentados como as fontes publicam, sem cálculo nem correção feitos pelo painel.

## Fontes

| Nível | Fonte | Conjuntos | Atualização |
| --- | --- | --- | --- |
| Principal | SIGA-MS (Aprosoja/MS) | Área, produção e produtividade de soja e milho por município e safra | semanal |
| Principal | Aprosoja/MS | Preços diários em 12 praças; custo de produção de soja e milho | diária |
| Complementar | IBGE (SIDRA) | PAM, PPM, PEVS (municípios) e LSPA (estado) | semanal |
| Complementar | CONAB | Série histórica e levantamentos de grãos e cana-de-açúcar (estado) | semanal |
| Complementar | MAPA | Valor Bruto da Produção (estado) | semanal |

Para soja e milho, a referência do painel é o SIGA-MS.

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
fonte Avenir Next LT Pro. No painel, verde identifica os dados da fonte principal (SIGA-MS e Aprosoja/MS)
e azul, os das fontes complementares.
