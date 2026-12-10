---
title: Produção de soja e milho por município (SIGA-MS)
toc: false
---

```js
import {mapaMS, segmentado, selecao, figuras, tabela, colunasTempo, legenda, botao, baixarCSV, baixarPNG, baixarSVG,
  consulta, inteiro, fmt, slug, COR, RAMPA_VERDE, larguraColuna} from "./components/util.js";
const geo = await FileAttachment("data/ms_municipios.json").json();
const db = await DuckDBClient.of({
  siga: inteiro(FileAttachment("data/siga_municipios.parquet")),
  estado: inteiro(FileAttachment("data/siga_estado.parquet"))
});
const todasSafras = (await consulta(db, `select distinct periodo from siga order by periodo`)).map((d) => d.periodo);
const semEstimativa = todasSafras.filter((s) => !s.includes("estimativa"));
const UNIDADE = {"Área plantada": "ha", "Produção": "t", "Produtividade": "sc/ha"};
const UNIDADE_EXTENSA = {"Área plantada": "Hectares", "Produção": "Toneladas", "Produtividade": "Sacas de 60 kg por hectare"};
const rotuloSafra = (s) => s.replace(" (estimativa)", ", estimativa");
const municipios = geo.features.map((f) => f.properties.name).sort((a, b) => a.localeCompare(b, "pt-BR"));
const codigoDe = new Map(geo.features.map((f) => [f.properties.name, String(f.properties.id)]));
// município inicial da série: maior produtor de soja na safra mais recente com levantamento
const maiorProdutor = (await consulta(db, `select localidade from siga where categoria = 'Soja' and variavel = 'Produção' and periodo = ? order by valor_num desc nulls last limit 1`, [semEstimativa.at(-1)]))[0]?.localidade;
```

<header class="pagina-topo">
  <span class="selo">Fonte: SIGA-MS (Aprosoja/MS)</span>
  <h1>Produção de soja e milho por município</h1>
  <p class="lead">Área plantada, produção e produtividade da soja (1ª safra) e do milho de 2ª safra (safrinha) em cada município de Mato Grosso do Sul, por safra, segundo o Sistema de Informação Geográfica do Agronegócio (SIGA-MS). A safra mais recente pode ser uma estimativa e vem identificada como tal. A área das demais culturas está em <a href="./uso-solo">Uso e ocupação do solo</a>.</p>
  <dl class="meta">
    <div><dt>Safras</dt><dd>${todasSafras[0]} a ${todasSafras.at(-1).replace(" (estimativa)", "")}</dd></div>
    <div><dt>Recorte</dt><dd>79 municípios e total do estado</dd></div>
    <div><dt>Unidades</dt><dd>hectares, toneladas e sacas de 60 kg por hectare</dd></div>
  </dl>
</header>

```js
const inCult = segmentado(["Soja", "Milho"], {rotulo: "Cultura", formato: (c) => (c === "Milho" ? "Milho 2ª safra" : c)});
const cultura = Generators.input(inCult);
const inVar = segmentado(["Área plantada", "Produção", "Produtividade"], {rotulo: "Variável", valor: "Produção"});
const variavel = Generators.input(inVar);
const inMun = selecao(municipios, {rotulo: "Município da série histórica", valor: maiorProdutor ?? municipios[0]});
const municipio = Generators.input(inMun);
```

```js
const safras = (await consulta(db, `select distinct periodo from siga where categoria = ? and variavel = ? order by periodo desc`, [cultura, variavel])).map((d) => d.periodo);
const inSafra = selecao(safras, {rotulo: "Safra", valor: safras.find((s) => !s.includes("estimativa")) ?? safras[0], formato: rotuloSafra});
const safra = Generators.input(inSafra);
```

<div class="filtros">${inCult}${inVar}${inSafra}</div>

```js
const safraBase = safra.replace(" (estimativa)", "");
const nomeCult = cultura === "Milho" ? "Milho 2ª safra" : cultura;
const ehEstimativa = safra.includes("estimativa");
const totais = await consulta(db, `select variavel, valor from estado where cultura = ? and safra = ?`, [cultura, safraBase]);
const total = (nome) => totais.find((d) => d.variavel === nome)?.valor ?? null;
```

<div class="figuras-titulo"><strong>Mato Grosso do Sul, ${nomeCult.toLowerCase()}, safra ${safraBase} ${ehEstimativa ? html`<span class="etiqueta-estimativa">estimativa</span>` : ""}</strong><span>Total do estado publicado pelo SIGA-MS</span></div>

${figuras([
  {rotulo: "Área plantada", valor: total("Área plantada"), unidade: "ha", ativo: variavel === "Área plantada"},
  {rotulo: "Produção", valor: total("Produção"), unidade: "t", ativo: variavel === "Produção"},
  {rotulo: "Produtividade", valor: total("Produtividade"), unidade: "sc/ha", ativo: variavel === "Produtividade"}
])}

```js
const linhas = await consulta(db, `select localidade, cod_ibge, periodo, valor, valor_num, unidade from siga where categoria = ? and variavel = ? and periodo = ? order by valor_num desc nulls last, localidade`, [cultura, variavel, safra]);
const valores = new Map(linhas.map((d) => [String(d.cod_ibge), d]));
const unidade = UNIDADE[variavel];
const largMapa = larguraColuna(width, 7 / 12);
const mapa = mapaMS(geo, valores, {
  largura: largMapa, rampa: RAMPA_VERDE, unidade, selecionado: codigoDe.get(municipio),
  aoClicar: (cod, nome) => inMun.definir(nome),
  descricao: `Mapa de ${(cultura === "Milho" ? "milho 2ª safra" : "soja")}, ${variavel.toLowerCase()} por município, safra ${safra}`
});
const tab = tabela(linhas, {
  colunas: [
    {campo: "localidade", titulo: "Município"},
    {campo: "valor_num", titulo: UNIDADE_EXTENSA[variavel], numero: true, formato: (v) => fmt(v)}
  ],
  busca: {campo: "localidade", placeholder: "Buscar município"},
  ordem: {campo: "valor_num", sentido: -1},
  alturaMax: Math.min(620, Math.round(largMapa * 0.95))
});
const nomeBase = `siga_${slug(cultura)}_${slug(variavel)}`;
const fonteTexto = "Fonte: SIGA-MS, Aprosoja/MS. Painel Agropecuário de MS, SEMADESC.";
const colunasCSV = [
  {campo: "localidade", titulo: "Município"}, {campo: "cod_ibge", titulo: "Código IBGE"}, {campo: "cultura", titulo: "Cultura"}, {campo: "periodo", titulo: "Safra"},
  {campo: "variavel", titulo: "Variável"}, {campo: "valor", titulo: "Valor"}, {campo: "unidade", titulo: "Unidade"}
];
```

<div class="colunas-mapa">
  <section class="painel">
    <h3>${nomeCult}: ${variavel.toLowerCase()} por município</h3>
    <p class="painel-sub">Safra ${rotuloSafra(safra)}. Passe o cursor para ver o valor e clique para abrir a série histórica do município.</p>
    ${mapa}
  </section>
  <section class="painel">
    <h3>Municípios</h3>
    <p class="painel-sub">${UNIDADE_EXTENSA[variavel]}. Clique no título de uma coluna para ordenar.</p>
    ${tab}
  </section>
</div>

## Série histórica do município

<div class="filtros">${inMun}</div>

```js
const serie = await consulta(db, `select localidade, cod_ibge, periodo, variavel, valor, valor_num, unidade from siga where categoria = ? and variavel = ? and localidade = ? order by periodo`, [cultura, variavel, municipio]);
const temEstimativa = serie.some((d) => d.periodo.includes("estimativa"));
const graficoSerie = serie.length ? colunasTempo(serie.filter((d) => d.valor_num != null), {
  x: "periodo", y: "valor_num", largura: width - 42, cor: COR.verde, unidade,
  destacar: (d) => d.periodo.includes("estimativa"), rotuloX: (s) => s.replace(" (estimativa)", " (est.)")
}) : html`<p class="nota">O SIGA-MS não publica ${variavel.toLowerCase()} de ${(cultura === "Milho" ? "milho 2ª safra" : "soja")} para ${municipio}.</p>`;
```

<section class="painel">
  <h3>${municipio}: ${(cultura === "Milho" ? "milho 2ª safra" : "soja")}, ${variavel.toLowerCase()}</h3>
  <p class="painel-sub">${UNIDADE_EXTENSA[variavel]}, por safra. Safras sem coluna: sem registro publicado.</p>
  ${temEstimativa ? legenda([[COR.verde, "Safra com levantamento"], [COR.cinzaMedio, "Estimativa"]]) : ""}
  ${graficoSerie}
</section>

<div class="baixar">
  <span>Baixar</span>
  ${botao("Tabela da safra (CSV)", () => baixarCSV(linhas.map((d) => ({...d, variavel, cultura: nomeCult})), colunasCSV, `${nomeBase}_${slug(safra)}.csv`))}
  ${botao("Todas as safras (CSV)", async () => baixarCSV([...await consulta(db, `select localidade, cod_ibge, periodo, variavel, valor, unidade from siga where categoria = ? and variavel = ? order by periodo, localidade`, [cultura, variavel])].map((d) => ({...d, cultura: nomeCult})), colunasCSV, `${nomeBase}_todas_as_safras.csv`))}
  ${botao("Série do município (CSV)", () => baixarCSV(serie.map((d) => ({...d, cultura: nomeCult})), colunasCSV, `${nomeBase}_${slug(municipio)}.csv`))}
  ${botao("Mapa (PNG)", () => baixarPNG(mapa, `mapa_${nomeBase}_${slug(safra)}.png`, {titulo: `${(cultura === "Milho" ? "Milho 2ª safra" : cultura)}, ${variavel.toLowerCase()} (${unidade}), safra ${rotuloSafra(safra)}`, fonte: fonteTexto}))}
  ${botao("Mapa (SVG)", () => baixarSVG(mapa, `mapa_${nomeBase}_${slug(safra)}.svg`, {titulo: `${(cultura === "Milho" ? "Milho 2ª safra" : cultura)}, ${variavel.toLowerCase()} (${unidade}), safra ${rotuloSafra(safra)}`, fonte: fonteTexto}))}
</div>

<p class="fonte">Fonte: Aprosoja/MS, SIGA-MS, painel de produtividade. Dados como publicados, sem tratamento. Ausência de registro indica dado não publicado pela fonte. <a href="https://paineis.aprosojams.org.br/produtividade/" target="_blank" rel="noopener">Acessar o painel da Aprosoja/MS</a></p>
