---
title: Uso e ocupação do solo
toc: false
---

```js
import {mapaMS, segmentado, selecao, figuras, tabela, colunasTempo, barrasHorizontais, botao, baixarCSV, baixarPNG, baixarSVG,
  consulta, inteiro, fmt, slug, COR, RAMPA_VERDE, larguraColuna, PERIODOS_USO, ROTULO_PERIODO, ORDEM_USO, grupoUso, nomeClasse} from "./components/util.js";
const geo = await FileAttachment("data/ms_municipios.json").json();
const db = await DuckDBClient.of({uso: inteiro(FileAttachment("data/uso_solo.parquet"))});
const safras = (await consulta(db, `select distinct safra from uso order by safra desc`)).map((d) => d.safra);
const municipios = geo.features.map((f) => f.properties.name).sort((a, b) => a.localeCompare(b, "pt-BR"));
const codigoDe = new Map(geo.features.map((f) => [f.properties.name, String(f.properties.id)]));
```

<header class="pagina-topo">
  <span class="selo">Fonte: SIGA-MS (Aprosoja/MS)</span>
  <h1>Uso e ocupação do solo em Mato Grosso do Sul</h1>
  <p class="lead">Área de cada cultura e de cada uso do solo nos municípios de Mato Grosso do Sul, na 1ª safra (verão) e na 2ª safra (inverno), segundo o mapeamento do SIGA-MS.</p>
  <dl class="meta">
    <div><dt>Safras</dt><dd>${safras.at(-1)} a ${safras[0]}</dd></div>
    <div><dt>Recorte</dt><dd>79 municípios</dd></div>
    <div><dt>Unidade</dt><dd>hectares</dd></div>
  </dl>
</header>

```js
const inPer = segmentado(PERIODOS_USO, {rotulo: "Período", formato: (p) => ROTULO_PERIODO[p]});
const periodo = Generators.input(inPer);
const inSafra = selecao(safras, {rotulo: "Safra"});
const safra = Generators.input(inSafra);
const inMun = selecao(municipios, {rotulo: "Município da série histórica", valor: "Maracaju"});
const municipio = Generators.input(inMun);
```

```js
const somas = await consulta(db, `select classe, sum(area_ha) as area from uso where periodo = ? and safra = ? group by classe`, [periodo, safra]);
const ordem = ORDEM_USO[periodo];
const classes = ordem.filter((c) => somas.some((d) => d.classe === c && d.area > 0));
const inClasse = selecao(classes, {rotulo: "Cultura ou uso do solo", valor: periodo === "1ª safra" ? "Soja" : "Milho",
  formato: (c) => nomeClasse(c, periodo), grupo: grupoUso, largura: "240px"});
const classe = Generators.input(inClasse);
```

<div class="filtros">${inPer}${inSafra}${inClasse}</div>

```js
const nome = nomeClasse(classe, periodo);
const linhas = await consulta(db, `select municipio, cod_ibge, safra, periodo, classe, area_ha from uso where periodo = ? and safra = ? and classe = ? order by area_ha desc, municipio`, [periodo, safra, classe]);
const somaClasse = linhas.reduce((a, d) => a + (d.area_ha ?? 0), 0);
const largMapa = larguraColuna(width, 7 / 12);
const mapa = mapaMS(geo, new Map(linhas.map((d) => [String(d.cod_ibge), {valor_num: d.area_ha}])), {
  largura: largMapa, rampa: RAMPA_VERDE, unidade: "ha", selecionado: codigoDe.get(municipio),
  aoClicar: (cod, nomeMun) => inMun.definir(nomeMun),
  descricao: `Mapa da área de ${nome.toLowerCase()} por município, ${ROTULO_PERIODO[periodo]} da safra ${safra}`
});
const composicao = somas.filter((d) => d.area > 0).map((d) => ({...d, nome: nomeClasse(d.classe, periodo)}));
const colunasCSV = [
  {campo: "municipio", titulo: "Município"}, {campo: "cod_ibge", titulo: "Código IBGE"}, {campo: "safra", titulo: "Safra"},
  {campo: "periodo", titulo: "Período"}, {campo: "classe", titulo: "Cultura ou uso do solo"}, {campo: "area_ha", titulo: "Área (ha)"}
];
const nomeBase = `uso_solo_${slug(periodo)}_${slug(safra)}`;
const fonteTexto = "Fonte: SIGA-MS, Aprosoja/MS (licença CC BY-NC 4.0). Painel Agropecuário de MS, SEMADESC.";
```

${figuras([
  {rotulo: `${nome}, área em Mato Grosso do Sul`, valor: somaClasse, unidade: "ha", nota: `${ROTULO_PERIODO[periodo]}, safra ${safra}. Soma das áreas dos municípios.`, ativo: true}
])}

<div class="colunas-mapa">
  <section class="painel">
    <h3>${nome}: área por município</h3>
    <p class="painel-sub">${ROTULO_PERIODO[periodo]}, safra ${safra}, em hectares. Clique em um município para ver a série histórica.</p>
    ${mapa}
  </section>
  <section class="painel">
    <h3>Municípios</h3>
    <p class="painel-sub">Hectares. Clique no título de uma coluna para ordenar.</p>
    ${tabela(linhas, {colunas: [{campo: "municipio", titulo: "Município"}, {campo: "area_ha", titulo: "Área (ha)", numero: true, formato: (v) => fmt(Math.round(v))}],
      busca: {campo: "municipio", placeholder: "Buscar município"}, ordem: {campo: "area_ha", sentido: -1}, alturaMax: Math.min(620, Math.round(largMapa * 0.95))})}
  </section>
</div>

## Uso do solo no estado

```js
const graficoComp = barrasHorizontais(composicao, {x: "area", y: "nome", largura: width - 42, cor: COR.verde, unidade: "ha",
  formato: (v) => fmt(Math.round(v)), formatoRotulo: (v) => `${fmt(Math.round(v))} ha`, margemEsquerda: 190});
```

<section class="painel">
  <h3>${ROTULO_PERIODO[periodo]}, safra ${safra}</h3>
  <p class="painel-sub">Área de cada cultura e uso do solo em Mato Grosso do Sul, em hectares, somando as áreas dos 79 municípios.</p>
  ${graficoComp}
</section>

## Série histórica do município

<div class="filtros">${inMun}</div>

```js
const serie = await consulta(db, `select municipio, cod_ibge, safra, periodo, classe, area_ha from uso where periodo = ? and classe = ? and municipio = ? order by safra`, [periodo, classe, municipio]);
```

<section class="painel">
  <h3>${municipio}: ${nome.toLowerCase()}</h3>
  <p class="painel-sub">Área em hectares, ${ROTULO_PERIODO[periodo]}, por safra.</p>
  ${serie.some((d) => d.area_ha > 0) ? colunasTempo(serie, {x: "safra", y: "area_ha", largura: width - 42, altura: 260, cor: COR.verde, unidade: "ha", formato: (v) => fmt(Math.round(v))}) : html`<p class="nota">Sem área mapeada de ${nome.toLowerCase()} em ${municipio} na ${periodo}.</p>`}
</section>

<div class="baixar">
  <span>Baixar</span>
  ${botao("Tabela da seleção (CSV)", () => baixarCSV(linhas, colunasCSV, `${nomeBase}_${slug(classe)}.csv`))}
  ${botao("Todas as classes da safra (CSV)", async () => baixarCSV([...await consulta(db, `select * from uso where periodo = ? and safra = ? order by municipio, classe`, [periodo, safra])], colunasCSV, `${nomeBase}_todas_as_classes.csv`))}
  ${botao("Todos os dados de uso do solo (CSV)", async () => baixarCSV([...await consulta(db, `select * from uso order by safra, periodo, municipio, classe`)], colunasCSV, `uso_solo_siga_ms_completo.csv`))}
  ${botao("Mapa (PNG)", () => baixarPNG(mapa, `mapa_${nomeBase}_${slug(classe)}.png`, {titulo: `${nome}, área (ha), ${ROTULO_PERIODO[periodo]}, safra ${safra}`, fonte: fonteTexto}))}
  ${botao("Mapa (SVG)", () => baixarSVG(mapa, `mapa_${nomeBase}_${slug(classe)}.svg`, {titulo: `${nome}, área (ha), ${ROTULO_PERIODO[periodo]}, safra ${safra}`, fonte: fonteTexto}))}
</div>

<p class="fonte">Fonte: SIGA-MS (Aprosoja/MS), SIGA-WEB, mapa de uso e ocupação do solo. Mapeamento com pontos de campo a cada 1 km nas rodovias, validados por sensoriamento remoto; a 1ª safra é mapeada em novembro e dezembro, e a 2ª safra, em abril e maio. Desde a 2ª safra 2025/26, o mapeamento usa imagens do satélite Sentinel-2, com 10 m de resolução, no lugar do MODIS, com 250 m. Dados sob licença <a href="https://creativecommons.org/licenses/by-nc/4.0/deed.pt-br" target="_blank" rel="noopener">CC BY-NC 4.0</a>. <a href="https://paineis.aprosojams.org.br/sigaweb/" target="_blank" rel="noopener">Acessar o SIGA-WEB</a></p>
