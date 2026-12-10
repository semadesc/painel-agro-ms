---
title: Preços de soja e milho (Aprosoja/MS)
toc: false
---

```js
import {segmentado, selecao, figuras, tabela, linhaTempo, botao, baixarCSV, baixarPNG, baixarSVG, consulta, inteiro,
  fmt, reais, dataBR, slug, COR} from "./components/util.js";
const db = await DuckDBClient.of({
  medias: inteiro(FileAttachment("data/precos_medias.parquet")),
  fontes: inteiro(FileAttachment("data/precos_fontes.parquet")),
  indicadores: inteiro(FileAttachment("data/custo_indicadores.parquet"))
});
const pracas = (await consulta(db, `select distinct praca from medias order by praca`)).map((d) => d.praca);
const ultimaData = (await consulta(db, `select max(data) as d from medias`))[0].d;
const primeiraData = (await consulta(db, `select min(data) as d from medias`))[0].d;
const primeiraFonte = (await consulta(db, `select min(data) as d from fontes`))[0].d;
```

<header class="pagina-topo">
  <span class="selo">Fonte principal: Aprosoja/MS</span>
  <h1>Preços de soja e milho</h1>
  <p class="lead">Preços diários pagos ao produtor em 12 praças de Mato Grosso do Sul, levantados pela Aprosoja/MS junto a diferentes fontes de mercado. A média de cada praça é a média simples das fontes disponíveis no dia, como a Aprosoja/MS publica.</p>
  <dl class="meta">
    <div><dt>Última cotação</dt><dd>${dataBR(ultimaData)}</dd></div>
    <div><dt>Médias desde</dt><dd>${dataBR(primeiraData)}</dd></div>
    <div><dt>Cotações por fonte desde</dt><dd>${dataBR(primeiraFonte)}</dd></div>
  </dl>
</header>

```js
const inProd = segmentado(["Soja", "Milho"], {rotulo: "Produto"});
const produto = Generators.input(inProd);
const inPraca = selecao(pracas, {rotulo: "Praça", valor: pracas.includes("Maracaju") ? "Maracaju" : pracas[0]});
const praca = Generators.input(inPraca);
const PERIODOS = [["Últimos 3 meses", 92], ["Últimos 12 meses", 366], ["Todo o período", null]];
const inPer = segmentado(PERIODOS, {rotulo: "Período", valor: PERIODOS[1], formato: (d) => d[0]});
const periodo = Generators.input(inPer);
```

<div class="filtros">${inProd}${inPraca}${inPer}</div>

```js
const desde = periodo[1] ? new Date(Date.parse(ultimaData) - periodo[1] * 864e5).toISOString().slice(0, 10) : "0000-00-00";
const serie = (await consulta(db, `select data, praca, cod_ibge, produto, preco from medias where produto = ? and praca = ? and data >= ? order by data`, [produto, praca, desde]))
  .map((d) => ({...d, dia: new Date(d.data + "T12:00:00")}));
const ultimo = serie.at(-1);
const referencia = (await consulta(db, `select valor, referencia from indicadores where cultura = ? and indicador like 'Preço de referência%' order by safra desc limit 1`, [produto]))[0];
```

${figuras([
  {rotulo: `Média das fontes em ${praca}`, valor: ultimo ? reais(ultimo.preco) : null, unidade: "por saca", nota: ultimo ? `Cotação de ${dataBR(ultimo.data)}` : "", ativo: true},
  {rotulo: "Referência de Mato Grosso do Sul", valor: referencia ? reais(referencia.valor) : null, unidade: "por saca", nota: referencia ? `Média das praças publicada pela Aprosoja/MS em ${referencia.referencia}` : ""}
])}

<section class="painel">
  <h3>${produto} em ${praca}</h3>
  <p class="painel-sub">Média das fontes, em reais por saca de 60 kg, por dia de cotação. Passe o cursor sobre o gráfico para ver cada dia.</p>
  ${serie.length ? linhaTempo(serie, {x: "dia", y: "preco", largura: width - 42, cor: COR.verde, unidade: "R$/saca", formato: (v) => reais(v), rotulo: (d) => dataBR(d.data)}) : html`<p class="nota">Sem cotações no período.</p>`}
</section>

## Cotações por fonte

```js
const datasFontes = (await consulta(db, `select distinct data from fontes where produto = ? order by data desc`, [produto])).map((d) => d.data);
const inDia = selecao(datasFontes, {rotulo: "Data da cotação", formato: dataBR});
const dia = Generators.input(inDia);
```

<div class="filtros">${inDia}</div>

```js
const cot = await consulta(db, `select praca, cod_ibge, fonte, preco from fontes where produto = ? and data = ? order by praca, fonte`, [produto, dia]);
const nomesFontes = [...new Set(cot.map((d) => d.fonte))].sort((a, b) => a.localeCompare(b, "pt-BR"));
const mediaDia = new Map((await consulta(db, `select praca, preco from medias where produto = ? and data = ?`, [produto, dia])).map((d) => [d.praca, d.preco]));
const quadro = pracas.map((p) => {
  const l = {praca: p, media: mediaDia.get(p) ?? null};
  for (const c of cot.filter((d) => d.praca === p)) l[c.fonte] = c.preco;
  return l;
}).filter((l) => l.media != null || nomesFontes.some((f) => l[f] != null));
const colunasFontes = [{campo: "data", titulo: "Data"}, {campo: "praca", titulo: "Praça"}, {campo: "cod_ibge", titulo: "Código IBGE"}, {campo: "produto", titulo: "Produto"}, {campo: "fonte", titulo: "Fonte"}, {campo: "preco", titulo: "Preço (R$ por saca)"}];
const colunasMedia = [{campo: "data", titulo: "Data"}, {campo: "praca", titulo: "Praça"}, {campo: "cod_ibge", titulo: "Código IBGE"}, {campo: "produto", titulo: "Produto"}, {campo: "preco", titulo: "Média das fontes (R$ por saca)"}];
```

<section class="painel">
  <h3>${produto}, ${dataBR(dia)}</h3>
  <p class="painel-sub">Reais por saca de 60 kg. Célula vazia: a fonte não informou preço para a praça nesse dia.</p>
  ${tabela(quadro, {
    colunas: [{campo: "praca", titulo: "Praça"}, ...nomesFontes.map((f) => ({campo: f, titulo: f, numero: true, formato: (v) => (v == null ? "" : fmt(v))})), {campo: "media", titulo: "Média das fontes", numero: true, formato: (v) => (v == null ? "" : fmt(v))}],
    ordem: {campo: "praca", sentido: 1}, alturaMax: 560
  })}
</section>

<div class="baixar">
  <span>Baixar</span>
  ${botao("Série da praça (CSV)", () => baixarCSV(serie, colunasMedia, `precos_${slug(produto)}_${slug(praca)}.csv`))}
  ${botao("Médias de todas as praças (CSV)", async () => baixarCSV([...await consulta(db, `select * from medias order by data, praca, produto`)], colunasMedia, `precos_medias_todas_as_pracas.csv`))}
  ${botao("Cotações do dia (CSV)", () => baixarCSV(cot.map((d) => ({...d, data: dia, produto})), colunasFontes, `cotacoes_${slug(produto)}_${dia}.csv`))}
  ${botao("Todas as cotações por fonte (CSV)", async () => baixarCSV([...await consulta(db, `select * from fontes order by data, praca, produto, fonte`)], colunasFontes, `precos_por_fonte.csv`))}
</div>

<p class="fonte">Fonte: Aprosoja/MS, painel de preço diário. Valores em moeda corrente, sem correção. O painel guarda o histórico coletado, inclusive datas que deixarem de aparecer no painel de origem. <a href="https://paineis.aprosojams.org.br/preco-diario/" target="_blank" rel="noopener">Acessar o painel da Aprosoja/MS</a></p>
