---
title: Estimativa da safra (IBGE, LSPA)
toc: false
---

```js
import {segmentado, selecao, figuras, tabela, colunasTempo, botao, baixarCSV, baixarPNG, consulta, inteiro, fmt, slug, COR} from "./components/util.js";
const db = await DuckDBClient.of({lspa: inteiro(FileAttachment("data/lspa.parquet"))});
const produtos = (await consulta(db, `select distinct categoria from lspa order by categoria`)).map((d) => d.categoria);
const MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];
const rotuloMes = (p) => `${MESES[Number(String(p).slice(4, 6)) - 1]}/${String(p).slice(0, 4)}`;
const ultimoMes = (await consulta(db, `select max(periodo) as p from lspa`))[0].p;
const VARS = ["Área plantada", "Área colhida", "Produção", "Rendimento médio"];
// nomes do IBGE sem a numeração da tabela, só para exibição
const nomeProduto = (p) => p.replace(/^[\d./]+\s+/, "");
```

<header class="pagina-topo complementar">
  <span class="selo complementar">Fonte complementar: IBGE, Levantamento Sistemático da Produção Agrícola</span>
  <h1>Estimativa da safra</h1>
  <p class="lead">Estimativas mensais do IBGE para a safra do ano em Mato Grosso do Sul. A cada mês o IBGE revisa a estimativa do ano; o painel guarda todas as divulgações. Dados como publicados, sem tratamento.</p>
  <dl class="meta"><div><dt>Última divulgação</dt><dd>${rotuloMes(ultimoMes)}</dd></div><div><dt>Recorte</dt><dd>estado de Mato Grosso do Sul</dd></div></dl>
</header>

<div class="aviso"><p>Para soja e milho, a referência deste painel é o SIGA-MS (Aprosoja/MS). <a href="./siga">Consultar a safra de soja e milho no SIGA-MS</a></p></div>

```js
const inProd = selecao(produtos, {rotulo: "Produto", valor: produtos.includes("1.17 Soja") ? "1.17 Soja" : produtos[0], formato: nomeProduto, largura: "240px"});
const produto = Generators.input(inProd);
const inVar = segmentado(VARS, {rotulo: "Variável", valor: "Produção"});
const variavel = Generators.input(inVar);
```

```js
const anos = [...new Set((await consulta(db, `select distinct periodo from lspa where categoria = ? order by periodo desc`, [produto])).map((d) => String(d.periodo).slice(0, 4)))];
const inAno = selecao(anos, {rotulo: "Ano da safra"});
const ano = Generators.input(inAno);
```

<div class="filtros">${inProd}${inVar}${inAno}</div>

```js
const ultimo = (await consulta(db, `select max(periodo) as p from lspa where categoria = ? and periodo like ?`, [produto, `${ano}%`]))[0].p;
const atual = new Map((await consulta(db, `select variavel, valor_num, unidade from lspa where categoria = ? and periodo = ?`, [produto, ultimo])).map((d) => [d.variavel, d]));
const linhas = (await consulta(db, `select periodo, localidade, variavel, categoria, valor, valor_num, unidade from lspa where categoria = ? and variavel = ? and periodo like ? order by periodo`, [produto, variavel, `${ano}%`]))
  .map((d) => ({...d, mes: rotuloMes(d.periodo)}));
const unidade = linhas[0]?.unidade ?? "";
const colunasCSV = [
  {campo: "periodo", titulo: "Mês de referência (AAAAMM)"}, {campo: "localidade", titulo: "UF"}, {campo: "categoria", titulo: "Produto"},
  {campo: "variavel", titulo: "Variável"}, {campo: "valor", titulo: "Valor"}, {campo: "unidade", titulo: "Unidade"}
];
const nomeBase = `lspa_${slug(nomeProduto(produto))}_${slug(variavel)}`;
const fig = (v, u) => (v == null ? null : u === "Quilogramas por Hectare" ? fmt(v) : v);
```

<div class="figuras-titulo"><strong>${nomeProduto(produto)}, estimativa de ${rotuloMes(ultimo)} para a safra ${ano}</strong><span>Mato Grosso do Sul</span></div>

${figuras(VARS.map((v) => ({rotulo: v, valor: fig(atual.get(v)?.valor_num, atual.get(v)?.unidade), unidade: {"Hectares": "ha", "Toneladas": "t", "Quilogramas por Hectare": "kg/ha"}[atual.get(v)?.unidade] ?? "", ativo: v === variavel})))}

```js
const grafico = linhas.some((d) => d.valor_num != null) ? colunasTempo(linhas.filter((d) => d.valor_num != null), {x: "mes", y: "valor_num", largura: width > 1100 ? (width - 20) * 7 / 12 - 42 : width - 42, cor: COR.azul, unidade}) : html`<p class="nota">Sem registros para a seleção.</p>`;
```

<div class="colunas-mapa">
  <section class="painel">
    <h3>${nomeProduto(produto)}: ${variavel.toLowerCase()}, estimativas de ${ano}</h3>
    <p class="painel-sub">${unidade}, por mês de divulgação.</p>
    ${grafico}
  </section>
  <section class="painel">
    <h3>Divulgações de ${ano}</h3>
    <p class="painel-sub">${unidade}.</p>
    ${tabela(linhas, {colunas: [{campo: "mes", titulo: "Mês de referência"}, {campo: "valor_num", titulo: variavel, numero: true, formato: (v, l) => (v == null ? l.valor : fmt(v))}], ordem: {campo: "mes", sentido: 1}, alturaMax: 480})}
  </section>
</div>

<div class="baixar">
  <span>Baixar</span>
  ${botao("Divulgações do ano (CSV)", () => baixarCSV(linhas, colunasCSV, `${nomeBase}_${ano}.csv`))}
  ${botao("Todos os anos (CSV)", async () => baixarCSV([...await consulta(db, `select * from lspa where categoria = ? and variavel = ? order by periodo`, [produto, variavel])], colunasCSV, `${nomeBase}_todos.csv`))}
  ${botao("Todo o LSPA de MS (CSV)", async () => baixarCSV([...await consulta(db, `select * from lspa order by categoria, variavel, periodo`)], colunasCSV, `lspa_ms_completo.csv`))}
</div>

<p class="fonte">Fonte: IBGE, Levantamento Sistemático da Produção Agrícola (LSPA), tabela SIDRA 6588. <a href="https://sidra.ibge.gov.br/tabela/6588" target="_blank" rel="noopener">Ver tabela no SIDRA</a></p>
