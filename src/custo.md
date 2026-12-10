---
title: Custo de produção de soja e milho (Aprosoja/MS)
toc: false
---

```js
import {segmentado, selecao, figuras, tabela, colunasTempo, barrasHorizontais, legenda, botao, baixarCSV, baixarPNG, baixarSVG,
  consulta, inteiro, fmt, fmt0, reais, slug, COR} from "./components/util.js";
const db = await DuckDBClient.of({
  composicao: inteiro(FileAttachment("data/custo_composicao.parquet")),
  totais: inteiro(FileAttachment("data/custo_total.parquet")),
  indicadores: inteiro(FileAttachment("data/custo_indicadores.parquet"))
});
const safrasTotais = (await consulta(db, `select min(safra) as a, max(safra) as b from totais`))[0];
```

<header class="pagina-topo">
  <span class="selo">Fonte principal: Aprosoja/MS</span>
  <h1>Custo de produção de soja e milho</h1>
  <p class="lead">Custo de produção por hectare em Mato Grosso do Sul, com a composição por item de custo, segundo os levantamentos de custo de produção da Aprosoja/MS.</p>
  <dl class="meta">
    <div><dt>Custo total por safra</dt><dd>${safrasTotais.a} a ${safrasTotais.b}</dd></div>
    <div><dt>Unidade</dt><dd>reais por hectare</dd></div>
  </dl>
</header>

```js
const inCult = segmentado(["Soja", "Milho"], {rotulo: "Cultura"});
const cultura = Generators.input(inCult);
```

```js
const safras = (await consulta(db, `select distinct safra from composicao where cultura = ? and grupo = 'Composição do custo' order by safra desc`, [cultura])).map((d) => d.safra);
const inSafra = selecao(safras, {rotulo: "Safra"});
const safra = Generators.input(inSafra);
```

<div class="filtros">${inCult}${inSafra}</div>

```js
const anterior = safras[safras.indexOf(safra) + 1] ?? null;
const itens = await consulta(db, `select item, valor from composicao where cultura = ? and safra = ? and grupo = 'Composição do custo'`, [cultura, safra]);
const itensAnt = anterior ? await consulta(db, `select item, valor from composicao where cultura = ? and safra = ? and grupo = 'Composição do custo'`, [cultura, anterior]) : [];
const antDe = new Map(itensAnt.map((d) => [d.item, d.valor]));
const comp = itens.map((d) => ({...d, anterior: antDe.get(d.item) ?? null}));
const detalhe = await consulta(db, `select item, valor from composicao where cultura = ? and safra = ? and grupo = 'Detalhe de outros variáveis' order by valor desc`, [cultura, safra]);
const totalSafra = (await consulta(db, `select valor from totais where cultura = ? and safra = ?`, [cultura, safra]))[0]?.valor ?? null;
const ind = new Map((await consulta(db, `select indicador, valor, unidade, referencia from indicadores where cultura = ? and safra = ?`, [cultura, safra])).map((d) => [d.indicador, d]));
const historico = await consulta(db, `select safra, valor from totais where cultura = ? order by safra`, [cultura]);
```

${figuras([
  {rotulo: "Custo total", valor: ind.has("Custo total") ? reais(ind.get("Custo total").valor) : totalSafra != null ? `R$ ${fmt0(totalSafra)}` : null, unidade: "por hectare", ativo: true},
  ...(ind.has("Custo por saca") ? [{rotulo: "Custo por saca", valor: reais(ind.get("Custo por saca").valor), unidade: "por saca de 60 kg",
     nota: ind.has("Produtividade de referência") ? `Calculado pela Aprosoja/MS com produtividade de ${fmt(ind.get("Produtividade de referência").valor)} sc/ha` : ""}] : []),
  ...(ind.has("Preço de referência (média das praças de MS)") ? [{rotulo: "Preço de referência", valor: reais(ind.get("Preço de referência (média das praças de MS)").valor), unidade: "por saca",
     nota: `Média das praças de MS em ${ind.get("Preço de referência (média das praças de MS)").referencia}`}] : [])
])}

```js
const graficoComp = barrasHorizontais(comp, {x: "valor", y: "item", comparar: anterior ? "anterior" : null, largura: width > 1100 ? (width - 20) * 7 / 12 - 42 : width - 42,
  cor: COR.verde, unidade: "R$/ha", formato: (v) => fmt(v), margemEsquerda: 168});
```

<div class="colunas-mapa">
  <section class="painel">
    <h3>Composição do custo, safra ${safra}</h3>
    <p class="painel-sub">Reais por hectare, por item de custo. A soma dos itens é o custo total.</p>
    ${legenda([[COR.verde, `Safra ${safra}`], ...(anterior ? [[COR.grafite, `Safra ${anterior}`, "traco"]] : [])])}
    ${graficoComp}
  </section>
  <section class="painel">
    <h3>Itens de custo</h3>
    <p class="painel-sub">Reais por hectare${anterior ? `, safra ${safra} e safra ${anterior}` : ""}.</p>
    ${tabela(comp, {colunas: [
      {campo: "item", titulo: "Item"},
      {campo: "valor", titulo: `Safra ${safra}`, numero: true, formato: (v) => fmt(v)},
      ...(anterior ? [{campo: "anterior", titulo: `Safra ${anterior}`, numero: true, formato: (v) => fmt(v)}] : [])
    ], ordem: {campo: "valor", sentido: -1}, alturaMax: 560})}
    ${detalhe.length ? html`<h3 style="margin-top:1.25rem">Detalhe de outros variáveis</h3>
    <p class="painel-sub">Reais por hectare, safra ${safra}.</p>
    ${tabela(detalhe, {colunas: [{campo: "item", titulo: "Item"}, {campo: "valor", titulo: "R$ por hectare", numero: true, formato: (v) => fmt(v)}], ordem: {campo: "valor", sentido: -1}})}` : ""}
  </section>
</div>

## Custo total por safra

```js
const graficoHist = colunasTempo(historico, {x: "safra", y: "valor", largura: width - 42, cor: COR.verde, unidade: "R$/ha", formato: (v) => fmt(v)});
```

<section class="painel">
  <h3>${cultura}: custo total por hectare</h3>
  <p class="painel-sub">Reais por hectare, valores de cada safra, sem correção monetária.</p>
  ${graficoHist}
</section>

```js
const colComp = [{campo: "cultura", titulo: "Cultura"}, {campo: "safra", titulo: "Safra"}, {campo: "grupo", titulo: "Grupo"}, {campo: "item", titulo: "Item"}, {campo: "valor", titulo: "R$ por hectare"}];
const colTot = [{campo: "cultura", titulo: "Cultura"}, {campo: "safra", titulo: "Safra"}, {campo: "valor", titulo: "Custo total (R$ por hectare)"}];
const colInd = [{campo: "cultura", titulo: "Cultura"}, {campo: "safra", titulo: "Safra"}, {campo: "indicador", titulo: "Indicador"}, {campo: "valor", titulo: "Valor"}, {campo: "unidade", titulo: "Unidade"}, {campo: "referencia", titulo: "Data de referência"}];
const fonteTexto = "Fonte: Aprosoja/MS, Custo de Produção. Painel Agropecuário de MS, SEMADESC.";
```

<div class="baixar">
  <span>Baixar</span>
  ${botao("Composição da safra (CSV)", () => baixarCSV([...itens.map((d) => ({...d, cultura, safra, grupo: "Composição do custo"})), ...detalhe.map((d) => ({...d, cultura, safra, grupo: "Detalhe de outros variáveis"}))], colComp, `custo_${slug(cultura)}_${slug(safra)}.csv`))}
  ${botao("Custo total por safra (CSV)", () => baixarCSV(historico.map((d) => ({...d, cultura})), colTot, `custo_total_${slug(cultura)}.csv`))}
  ${botao("Todos os dados de custo (CSV)", async () => baixarCSV([...await consulta(db, `select * from composicao order by cultura, safra, grupo, item`)], colComp, `custo_composicao_completo.csv`))}
  ${botao("Indicadores (CSV)", async () => baixarCSV([...await consulta(db, `select * from indicadores order by cultura, safra, indicador`)], colInd, `custo_indicadores.csv`))}
  ${botao("Gráfico da composição (PNG)", () => baixarPNG(graficoComp, `custo_${slug(cultura)}_${slug(safra)}.png`, {titulo: `${cultura}: composição do custo de produção, safra ${safra} (R$/ha)`, fonte: fonteTexto}))}
</div>

<p class="fonte">Fonte: Aprosoja/MS, relatórios de Custo de Produção por safra. Segundo a Aprosoja/MS, o custo total inclui o transporte (frete) a partir da safra 2026/27, acrescentado às safras anteriores em que esse valor está documentado, e não inclui o arrendamento. A receita e a margem simuladas no painel da Aprosoja/MS dependem do preço de cada dia e não são reproduzidas aqui. <a href="https://paineis.aprosojams.org.br/custo-producao/" target="_blank" rel="noopener">Acessar o painel da Aprosoja/MS</a></p>
