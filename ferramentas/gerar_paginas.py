"""Gera as páginas municipais (lavouras, pecuária, florestas) a partir de um modelo único.

Uso: python ferramentas/gerar_paginas.py
Edite o MODELO ou a lista PAGINAS e rode de novo; as páginas em src/ são sobrescritas.
"""
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"

PAGINAS = {
    "lavouras": {
        "titulo": "Lavouras",
        "selo": "Fonte complementar: IBGE, Produção Agrícola Municipal",
        "aviso": 'Para soja e milho, a referência deste painel é o SIGA-MS (Aprosoja/MS). <a href="./siga">Consultar a safra de soja e milho no SIGA-MS</a>',
        "meta": [["Anos", "1974 a ${ultimo}"], ["Recorte", "79 municípios"]],
        "intro": "Área plantada, área colhida, quantidade produzida, rendimento médio e valor da produção das lavouras temporárias e permanentes, por município de Mato Grosso do Sul.",
        "anexos": {"pam": "data/pam.parquet"},
        "conjuntos": [
            {"tabela": "pam", "nome": "Lavouras temporárias e permanentes", "pesquisa": "Produção Agrícola Municipal (PAM)", "sidra": 5457, "link": "https://sidra.ibge.gov.br/tabela/5457", "rotuloLink": "Ver tabela no SIDRA",
             "categoria": "Produto", "padraoCat": "Cana-de-açúcar", "padraoVar": "Quantidade produzida", "sigilo": True,
             "fonte": "Fonte: IBGE, Produção Agrícola Municipal (PAM), tabela SIDRA 5457. Ausência de registro equivale a zero; \"X\" indica valor sob sigilo."},
        ],
    },
    "pecuaria": {
        "titulo": "Pecuária",
        "selo": "Fonte complementar: IBGE, Pesquisa da Pecuária Municipal",
        "aviso": "",
        "meta": [["Anos", "1974 a ${ultimo}"], ["Recorte", "79 municípios"]],
        "intro": "Efetivo dos rebanhos e produção de origem animal (leite, ovos, mel e outros), por município de Mato Grosso do Sul.",
        "anexos": {"rebanhos": "data/ppm_rebanhos.parquet", "origem": "data/ppm_origem_animal.parquet"},
        "conjuntos": [
            {"tabela": "rebanhos", "nome": "Efetivo dos rebanhos", "pesquisa": "Pesquisa da Pecuária Municipal (PPM)", "sidra": 3939, "link": "https://sidra.ibge.gov.br/tabela/3939", "rotuloLink": "Ver tabela no SIDRA",
             "categoria": "Tipo de rebanho", "padraoCat": "Bovino", "padraoVar": "Efetivo dos rebanhos", "sigilo": True,
             "fonte": "Fonte: IBGE, Pesquisa da Pecuária Municipal (PPM), tabela SIDRA 3939. Ausência de registro equivale a zero; \"X\" indica valor sob sigilo."},
            {"tabela": "origem", "nome": "Produção de origem animal", "pesquisa": "Pesquisa da Pecuária Municipal (PPM)", "sidra": 74, "link": "https://sidra.ibge.gov.br/tabela/74", "rotuloLink": "Ver tabela no SIDRA",
             "categoria": "Produto", "padraoCat": "Leite", "padraoVar": "Produção de origem animal", "sigilo": True,
             "fonte": "Fonte: IBGE, Pesquisa da Pecuária Municipal (PPM), tabela SIDRA 74. Ausência de registro equivale a zero; \"X\" indica valor sob sigilo."},
        ],
    },
    "florestas": {
        "titulo": "Florestas plantadas",
        "selo": "Fonte complementar: IBGE, Extração Vegetal e Silvicultura",
        "aviso": "",
        "meta": [["Anos", "até ${ultimo}"], ["Recorte", "79 municípios"]],
        "intro": "Área de florestas plantadas por espécie e produção da silvicultura (madeira, carvão, lenha e outros), por município de Mato Grosso do Sul.",
        "anexos": {"area": "data/pevs_area.parquet", "producao": "data/pevs_producao.parquet"},
        "conjuntos": [
            {"tabela": "area", "nome": "Área de florestas plantadas", "pesquisa": "Produção da Extração Vegetal e da Silvicultura (PEVS)", "sidra": 5930, "link": "https://sidra.ibge.gov.br/tabela/5930", "rotuloLink": "Ver tabela no SIDRA",
             "categoria": "Espécie florestal", "padraoCat": "Eucalipto", "padraoVar": "Área total existente em 31/12 dos efetivos da silvicultura", "sigilo": True,
             "fonte": "Fonte: IBGE, Produção da Extração Vegetal e da Silvicultura (PEVS), tabela SIDRA 5930. Ausência de registro equivale a zero; \"X\" indica valor sob sigilo."},
            {"tabela": "producao", "nome": "Produção da silvicultura", "pesquisa": "Produção da Extração Vegetal e da Silvicultura (PEVS)", "sidra": 291, "link": "https://sidra.ibge.gov.br/tabela/291", "rotuloLink": "Ver tabela no SIDRA",
             "categoria": "Produto", "padraoCat": "1.3 - Madeira em tora", "padraoVar": "Quantidade produzida na silvicultura", "sigilo": True,
             "fonte": "Fonte: IBGE, Produção da Extração Vegetal e da Silvicultura (PEVS), tabela SIDRA 291. Ausência de registro equivale a zero; \"X\" indica valor sob sigilo."},
        ],
    }

}

MODELO = r'''---
title: __TITULO__ (IBGE)
toc: false
---

```js
import {mapaMS, segmentado, selecao, tabela, colunasTempo, botao, baixarCSV, baixarSVG, baixarPNG, consulta, inteiro,
  fmt, slug, COR, RAMPA_AZUL} from "./components/util.js";
const geo = await FileAttachment("data/ms_municipios.json").json();
const db = await DuckDBClient.of({__ANEXOS__});
const CONJUNTOS = __CONJUNTOS__;
const ultimo = (await consulta(db, `select max(periodo) as p from ${CONJUNTOS[0].tabela}`))[0].p;
const municipios = geo.features.map((f) => f.properties.name).sort((a, b) => a.localeCompare(b, "pt-BR"));
const codigoDe = new Map(geo.features.map((f) => [f.properties.name, String(f.properties.id)]));
```

<header class="pagina-topo complementar">
  <span class="selo complementar">__SELO__</span>
  <h1>__TITULO__</h1>
  <p class="lead">__INTRO__ Dados do IBGE como publicados, sem tratamento.</p>
  <dl class="meta">__META__</dl>
</header>

__AVISO__

```js
const inConj = segmentado(CONJUNTOS, {rotulo: "Conjunto de dados", formato: (d) => d.nome});
const conjunto = Generators.input(inConj);
const inMun = selecao(municipios, {rotulo: "Município da série histórica", valor: municipios.includes("Campo Grande") ? "Campo Grande" : municipios[0]});
const municipio = Generators.input(inMun);
```

```js
const T = conjunto.tabela;
const categorias = (await consulta(db, `select distinct categoria from ${T} order by categoria`)).map((d) => d.categoria);
const variaveis = (await consulta(db, `select distinct variavel from ${T} order by variavel`)).map((d) => d.variavel);
const inCat = selecao(categorias, {rotulo: conjunto.categoria, valor: categorias.includes(conjunto.padraoCat) ? conjunto.padraoCat : categorias[0], largura: "240px"});
const inVar = selecao(variaveis, {rotulo: "Variável", valor: variaveis.includes(conjunto.padraoVar) ? conjunto.padraoVar : variaveis[0], largura: "260px"});
const categoria = Generators.input(inCat);
const variavel = Generators.input(inVar);
```

```js
const anos = (await consulta(db, `select distinct periodo from ${T} where categoria = ? and variavel = ? order by periodo desc`, [categoria, variavel])).map((d) => d.periodo);
const inAno = selecao(anos, {rotulo: "Ano"});
const ano = Generators.input(inAno);
```

<div class="filtros">${CONJUNTOS.length > 1 ? inConj : ""}${inCat}${inVar}${inAno}</div>

```js
const linhas = await consulta(db, `select localidade, cod_ibge, periodo, variavel, categoria, valor, valor_num, unidade from ${T} where categoria = ? and variavel = ? and periodo = ? order by valor_num desc nulls last, localidade`, [categoria, variavel, ano]);
const unidade = linhas[0]?.unidade ?? "";
const largMapa = Math.max(280, (width > 1100 ? (width - 20) * 7 / 12 : width) - 42);
const mapa = mapaMS(geo, new Map(linhas.map((d) => [String(d.cod_ibge), d])), {
  largura: largMapa, rampa: RAMPA_AZUL, unidade, selecionado: codigoDe.get(municipio),
  aoClicar: (cod, nome) => inMun.definir(nome), descricao: `Mapa de ${categoria}, ${variavel}, ${ano}`
});
const colunasCSV = [
  {campo: "localidade", titulo: "Município"}, {campo: "cod_ibge", titulo: "Código IBGE"}, {campo: "periodo", titulo: "Ano"},
  {campo: "categoria", titulo: conjunto.categoria}, {campo: "variavel", titulo: "Variável"},
  {campo: "valor", titulo: "Valor"}, {campo: "unidade", titulo: "Unidade"}
];
const nomeBase = `${slug(conjunto.nome)}_${slug(categoria)}_${slug(variavel)}`;
const tituloMapa = `${categoria}, ${variavel.toLowerCase()}${unidade ? ` (${unidade})` : ""}, ${ano}`;
const fonteTexto = `Fonte: IBGE, ${conjunto.pesquisa}, tabela SIDRA ${conjunto.sidra}. Painel Agropecuário de MS, SEMADESC.`;
```

<div class="colunas-mapa">
  <section class="painel">
    <h3>${categoria}: ${variavel.toLowerCase()}</h3>
    <p class="painel-sub">${ano}${unidade ? `, em ${unidade.toLowerCase()}` : ""}. Municípios em cinza: sem registro${conjunto.sigilo ? " ou valor sob sigilo" : ""}. Clique em um município para ver a série histórica.</p>
    ${mapa}
  </section>
  <section class="painel">
    <h3>Municípios</h3>
    <p class="painel-sub">${unidade || "Valor"}. Clique no título de uma coluna para ordenar.</p>
    ${tabela(linhas, {colunas: [
      {campo: "localidade", titulo: "Município"},
      {campo: "valor_num", titulo: unidade || "Valor", numero: true, formato: (v, l) => (v == null ? l.valor : fmt(v))}
    ], busca: {campo: "localidade", placeholder: "Buscar município"}, ordem: {campo: "valor_num", sentido: -1}, alturaMax: Math.round(largMapa * 0.92)})}
  </section>
</div>

## Série histórica do município

<div class="filtros">${inMun}</div>

```js
const serie = await consulta(db, `select localidade, cod_ibge, periodo, variavel, categoria, valor, valor_num, unidade from ${T} where categoria = ? and variavel = ? and localidade = ? order by periodo`, [categoria, variavel, municipio]);
```

<section class="painel">
  <h3>${municipio}: ${categoria}</h3>
  <p class="painel-sub">${variavel}${serie.at(-1)?.unidade ? `, em ${serie.at(-1).unidade.toLowerCase()}` : ""}. Anos sem coluna: sem registro.${variavel.startsWith("Valor") ? " Valores em moeda corrente de cada ano, sem correção." : ""}</p>
  ${serie.some((d) => d.valor_num != null) ? colunasTempo(serie.filter((d) => d.valor_num != null), {x: "periodo", y: "valor_num", largura: width - 42, cor: COR.azul, unidade: serie.at(-1)?.unidade ?? ""}) : html`<p class="nota">Sem registros para este município.</p>`}
</section>

<div class="baixar">
  <span>Baixar</span>
  ${botao("Tabela do ano (CSV)", () => baixarCSV(linhas, colunasCSV, `${nomeBase}_${ano}.csv`))}
  ${botao("Todos os anos (CSV)", async () => baixarCSV([...await consulta(db, `select * from ${T} where categoria = ? and variavel = ? order by periodo, localidade`, [categoria, variavel])], colunasCSV, `${nomeBase}_todos_os_anos.csv`))}
  ${botao("Série do município (CSV)", () => baixarCSV(serie, colunasCSV, `${nomeBase}_${slug(municipio)}.csv`))}
  ${botao("Mapa (PNG)", () => baixarPNG(mapa, `mapa_${nomeBase}_${ano}.png`, {titulo: tituloMapa, fonte: fonteTexto}))}
  ${botao("Mapa (SVG)", () => baixarSVG(mapa, `mapa_${nomeBase}_${ano}.svg`, {titulo: tituloMapa, fonte: fonteTexto}))}
</div>

<p class="fonte">${conjunto.fonte} <a href="${conjunto.link}" target="_blank" rel="noopener">${conjunto.rotuloLink}</a></p>
'''


def js_obj(d: dict) -> str:
    import json
    return json.dumps(d, ensure_ascii=False)


for nome, p in PAGINAS.items():
    anexos = ", ".join(f'{k}: inteiro(FileAttachment("{v}"))' for k, v in p["anexos"].items())
    texto = (MODELO.replace("__TITULO__", p["titulo"]).replace("__INTRO__", p["intro"])
             .replace("__SELO__", p["selo"])
             .replace("__AVISO__", f'<div class="aviso"><p>{p["aviso"]}</p></div>' if p.get("aviso") else "")
             .replace("__META__", "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in p["meta"]))
             .replace("__ANEXOS__", anexos).replace("__CONJUNTOS__", js_obj(p["conjuntos"])))
    (SRC / f"{nome}.md").write_text(texto, encoding="utf-8")
    print("gerada", nome)
