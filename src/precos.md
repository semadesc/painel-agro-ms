---
title: Preços de soja e milho (Aprosoja/MS)
---

# Preços de soja e milho

<p class="nota">Preços diários de soja e milho em 12 praças de Mato Grosso do Sul, levantados pela Aprosoja/MS junto a diferentes fontes de mercado. A média de cada praça é a média simples das fontes disponíveis no dia, como publicada pela Aprosoja/MS. Dados como publicados, sem tratamento.</p>

```js
import {baixarCSV, botao, fmt, slug, consulta, inteiro} from "./components/util.js";
const db = await DuckDBClient.of({
  medias: inteiro(FileAttachment("data/precos_medias.parquet")),
  fontes: inteiro(FileAttachment("data/precos_fontes.parquet"))
});
const pracas = (await consulta(db, `select distinct praca from medias order by praca`)).map((d) => d.praca);
const ultimaData = (await consulta(db, `select max(data) as d from medias`))[0].d;
const dataBR = (d) => d.split("-").reverse().join("/");
```

```js
const inProd = Inputs.radio(["Soja", "Milho"], {label: "Produto", value: "Soja"});
const produto = Generators.input(inProd);
const inPraca = Inputs.select(pracas, {label: "Praça", value: pracas.includes("Maracaju") ? "Maracaju" : pracas[0]});
const praca = Generators.input(inPraca);
const PERIODOS = [["Últimos 3 meses", 92], ["Últimos 12 meses", 366], ["Todo o período", null]];
const inPer = Inputs.select(PERIODOS, {label: "Período", format: (d) => d[0], value: PERIODOS[1]});
const periodo = Generators.input(inPer);
```

<div class="filtros">${inProd}${inPraca}${inPer}</div>

```js
const desde = periodo[1] ? new Date(Date.parse(ultimaData) - periodo[1] * 864e5).toISOString().slice(0, 10) : "0000-00-00";
const serie = [...await consulta(db, `select data, praca, cod_ibge, produto, preco from medias where produto = ? and praca = ? and data >= ? order by data`, [produto, praca, desde])]
  .map((d) => ({...d, dia: new Date(d.data + "T12:00:00")}));
const colunasMedia = [{campo: "data", titulo: "Data"}, {campo: "praca", titulo: "Praça"}, {campo: "cod_ibge", titulo: "Código IBGE"}, {campo: "produto", titulo: "Produto"}, {campo: "preco", titulo: "Preço médio das fontes (R$/saca)"}];
```

<div class="card">
  <h2>${produto} em ${praca}</h2>
  <p class="fonte">Média das fontes, em R$ por saca, por dia de cotação.</p>
  ${serie.length ? resize((w) => Plot.plot({
    width: w, height: 320, marginLeft: 60,
    x: {label: null, type: "time", tickFormat: (d) => (d.getMonth() === 0 ? `jan\n${d.getFullYear()}` : d.toLocaleDateString("pt-BR", {month: "short"}).replace(".", ""))},
    y: {label: "R$/saca", grid: true, tickFormat: (v) => fmt(v)},
    marks: [
      Plot.lineY(serie, {x: "dia", y: "preco", stroke: "#004f9f", strokeWidth: 2}),
      Plot.ruleX(serie, Plot.pointerX({x: "dia", stroke: "#999"})),
      Plot.dot(serie, Plot.pointerX({x: "dia", y: "preco", fill: "#004f9f", r: 4})),
      Plot.tip(serie, Plot.pointerX({x: "dia", y: "preco", title: (d) => `${dataBR(d.data)}\nR$ ${fmt(d.preco)} por saca`}))
    ]
  })) : html`<p class="nota">Sem cotações no período.</p>`}
  <div class="botoes">${botao("Baixar esta série (CSV)", () => baixarCSV(serie, colunasMedia, `precos_${slug(produto)}_${slug(praca)}.csv`))}${botao("Baixar médias de todas as praças (CSV)", async () => baixarCSV([...await consulta(db, `select * from medias order by data, praca, produto`)], colunasMedia, `precos_medias_todas_as_pracas.csv`))}</div>
</div>

## Cotações por fonte

```js
const datasFontes = (await consulta(db, `select distinct data from fontes where produto = ? order by data desc`, [produto])).map((d) => d.data);
const inDia = Inputs.select(datasFontes, {label: "Data", format: dataBR});
const dia = Generators.input(inDia);
```

<div class="filtros">${inDia}</div>

```js
const cot = [...await consulta(db, `select praca, cod_ibge, fonte, preco from fontes where produto = ? and data = ? order by praca, fonte`, [produto, dia])];
const nomesFontes = [...new Set(cot.map((d) => d.fonte))].sort();
const medDia = new Map((await consulta(db, `select praca, preco from medias where produto = ? and data = ?`, [produto, dia])).map((d) => [d.praca, d.preco]));
const quadro = pracas.map((p) => {
  const l = {praca: p, media: medDia.get(p) ?? null};
  for (const c of cot.filter((d) => d.praca === p)) l[c.fonte] = c.preco;
  return l;
}).filter((l) => l.media != null || nomesFontes.some((f) => l[f] != null));
const colunasFontes = [{campo: "data", titulo: "Data"}, {campo: "praca", titulo: "Praça"}, {campo: "cod_ibge", titulo: "Código IBGE"}, {campo: "produto", titulo: "Produto"}, {campo: "fonte", titulo: "Fonte"}, {campo: "preco", titulo: "Preço (R$/saca)"}];
```

<div class="card">
  <h2>${produto}, ${dataBR(dia)}</h2>
  <p class="fonte">R$ por saca. Célula vazia: a fonte não informou preço para a praça nesse dia.</p>
  ${Inputs.table(quadro, {
    columns: ["praca", ...nomesFontes, "media"],
    header: {praca: "Praça", media: "Média das fontes"},
    format: Object.fromEntries([...nomesFontes, "media"].map((k) => [k, (v) => (v == null ? "" : fmt(v))])),
    rows: 13, layout: "auto"
  })}
  <div class="botoes">${botao("Baixar cotações do dia (CSV)", () => baixarCSV(cot.map((d) => ({...d, data: dia, produto})), colunasFontes, `cotacoes_${slug(produto)}_${dia}.csv`))}${botao("Baixar todas as cotações por fonte (CSV)", async () => baixarCSV([...await consulta(db, `select * from fontes order by data, praca, produto, fonte`)], colunasFontes, `precos_por_fonte.csv`))}</div>
</div>

<p class="fonte">Fonte: Aprosoja/MS, painel de preço diário. Médias disponíveis desde março de 2024; cotações por fonte desde maio de 2026. Valores em moeda corrente, sem correção. <a href="https://paineis.aprosojams.org.br/preco-diario/" target="_blank" rel="noopener">Acessar o painel da Aprosoja/MS</a></p>
