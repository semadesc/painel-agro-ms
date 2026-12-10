---
title: Pecuária (IBGE)
toc: false
---

```js
import {mapaMS, segmentado, selecao, tabela, colunasTempo, botao, baixarCSV, baixarSVG, baixarPNG, consulta, inteiro,
  fmt, slug, COR, RAMPA_AZUL} from "./components/util.js";
const geo = await FileAttachment("data/ms_municipios.json").json();
const db = await DuckDBClient.of({rebanhos: inteiro(FileAttachment("data/ppm_rebanhos.parquet")), origem: inteiro(FileAttachment("data/ppm_origem_animal.parquet"))});
const CONJUNTOS = [{"tabela": "rebanhos", "nome": "Efetivo dos rebanhos", "pesquisa": "Pesquisa da Pecuária Municipal (PPM)", "sidra": 3939, "link": "https://sidra.ibge.gov.br/tabela/3939", "rotuloLink": "Ver tabela no SIDRA", "categoria": "Tipo de rebanho", "padraoCat": "Bovino", "padraoVar": "Efetivo dos rebanhos", "sigilo": true, "fonte": "Fonte: IBGE, Pesquisa da Pecuária Municipal (PPM), tabela SIDRA 3939. Ausência de registro equivale a zero; \"X\" indica valor sob sigilo."}, {"tabela": "origem", "nome": "Produção de origem animal", "pesquisa": "Pesquisa da Pecuária Municipal (PPM)", "sidra": 74, "link": "https://sidra.ibge.gov.br/tabela/74", "rotuloLink": "Ver tabela no SIDRA", "categoria": "Produto", "padraoCat": "Leite", "padraoVar": "Produção de origem animal", "sigilo": true, "fonte": "Fonte: IBGE, Pesquisa da Pecuária Municipal (PPM), tabela SIDRA 74. Ausência de registro equivale a zero; \"X\" indica valor sob sigilo."}];
const ultimo = (await consulta(db, `select max(periodo) as p from ${CONJUNTOS[0].tabela}`))[0].p;
const municipios = geo.features.map((f) => f.properties.name).sort((a, b) => a.localeCompare(b, "pt-BR"));
const codigoDe = new Map(geo.features.map((f) => [f.properties.name, String(f.properties.id)]));
```

<header class="pagina-topo complementar">
  <span class="selo complementar">Fonte complementar: IBGE, Pesquisa da Pecuária Municipal</span>
  <h1>Pecuária</h1>
  <p class="lead">Efetivo dos rebanhos e produção de origem animal (leite, ovos, mel e outros), por município de Mato Grosso do Sul. Dados do IBGE como publicados, sem tratamento.</p>
  <dl class="meta"><div><dt>Anos</dt><dd>1974 a ${ultimo}</dd></div><div><dt>Recorte</dt><dd>79 municípios</dd></div></dl>
</header>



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
