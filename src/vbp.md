---
title: Valor Bruto da Produção (MAPA)
toc: false
---

```js
import {segmentado, selecao, figuras, tabela, colunasTempo, barrasHorizontais, botao, baixarCSV, baixarPNG, consulta, inteiro,
  fmt, reais, curto, slug, COR, larguraColuna} from "./components/util.js";
const meta = await FileAttachment("data/vbp_metadados.json").json();
const db = await DuckDBClient.of({vbp: inteiro(FileAttachment("data/vbp.parquet"))});
const anos = (await consulta(db, `select distinct ano from vbp order by ano desc`)).map((d) => d.ano);
const notaCorrigido = (meta.notas_corrigido ?? []).find((n) => n.startsWith("*")) ?? "";
const notasFonte = (meta.notas_corrigido ?? []).filter((n) => n.startsWith("Fonte"));
```

<header class="pagina-topo complementar">
  <span class="selo complementar">Fonte complementar: MAPA</span>
  <h1>Valor Bruto da Produção agropecuária</h1>
  <p class="lead">Valor Bruto da Produção (VBP) de Mato Grosso do Sul calculado pelo Ministério da Agricultura e Pecuária, por produto de lavoura e de pecuária, com a produção do IBGE e da CONAB e os preços recebidos pelos produtores.</p>
  <dl class="meta">
    <div><dt>Planilha de referência</dt><dd>${meta.mes_referencia ?? ""}</dd></div>
    <div><dt>Anos</dt><dd>${anos.at(-1)} a ${anos[0]}</dd></div>
    <div><dt>Unidade</dt><dd>reais</dd></div>
  </dl>
</header>

```js
const BASES = [["corrigido", `Corrigidos pelo IGP-DI (${meta.mes_referencia ?? "mês de referência"})`], ["nominal", "Nominais"]];
const inBase = segmentado(BASES, {rotulo: "Valores", formato: (d) => d[1]});
const base = Generators.input(inBase);
const inAno = selecao(anos, {rotulo: "Ano", formato: (a) => (a === anos[0] ? `${a} (ano em curso)` : String(a))});
const ano = Generators.input(inAno);
const inSerie = segmentado(["Total (lavouras e pecuária)", "Total das lavouras", "Total da pecuária"], {rotulo: "Série histórica", formato: (d) => d.replace("Total (lavouras e pecuária)", "Lavouras e pecuária").replace("Total das ", "").replace("Total da ", "").replace(/^./, (c) => c.toUpperCase())});
const serieNome = Generators.input(inSerie);
```

<div class="filtros">${inBase}${inAno}</div>

```js
const b = base[0];
const totais = new Map((await consulta(db, `select produto, valor from vbp where base = ? and ano = ? and nivel = 'total'`, [b, ano])).map((d) => [d.produto, d.valor]));
const produtos = await consulta(db, `select grupo, produto, valor from vbp where base = ? and ano = ? and nivel = 'produto' and valor > 0`, [b, ano]);
const historico = await consulta(db, `select ano, valor from vbp where base = ? and nivel = 'total' and produto = ? order by ano`, [b, serieNome]);
```

${figuras([
  {rotulo: "Lavouras e pecuária", valor: totais.get("Total (lavouras e pecuária)"), prefixo: "R$", ativo: true},
  {rotulo: "Lavouras", valor: totais.get("Total das lavouras"), prefixo: "R$"},
  {rotulo: "Pecuária", valor: totais.get("Total da pecuária"), prefixo: "R$"}
])}

```js
const graficoProdutos = barrasHorizontais(produtos, {x: "valor", y: "produto", largura: larguraColuna(width, 7 / 12),
  cor: COR.azul, unidade: "R$", formato: (v) => reais(v).replace(/,\d\d$/, ""), formatoRotulo: (v) => `R$ ${curto(v)}`, margemEsquerda: 130});
```

<div class="colunas-mapa">
  <section class="painel">
    <h3>VBP por produto, ${ano}</h3>
    <p class="painel-sub">Reais, ${b === "corrigido" ? `valores corrigidos pelo IGP-DI de ${meta.mes_referencia}` : "valores nominais"}. Produtos com valor publicado.</p>
    ${graficoProdutos}
  </section>
  <section class="painel">
    <h3>Produtos</h3>
    <p class="painel-sub">Reais, ${ano}.</p>
    ${tabela(produtos, {colunas: [{campo: "produto", titulo: "Produto"}, {campo: "grupo", titulo: "Grupo"}, {campo: "valor", titulo: "VBP (R$)", numero: true, formato: (v) => fmt(Math.round(v))}], ordem: {campo: "valor", sentido: -1}, alturaMax: 620})}
  </section>
</div>

## Série histórica

<div class="filtros">${inSerie}</div>

<section class="painel complementar">
  <h3>${serieNome.replace("Total (lavouras e pecuária)", "Lavouras e pecuária").replace("Total das lavouras", "Lavouras").replace("Total da pecuária", "Pecuária")}: VBP por ano</h3>
  <p class="painel-sub">Reais, ${b === "corrigido" ? `valores corrigidos pelo IGP-DI de ${meta.mes_referencia}` : "valores nominais"}. O ano em curso usa preços médios até o mês de referência.</p>
  ${colunasTempo(historico, {x: "ano", y: "valor", largura: width - 42, cor: COR.azul, unidade: "R$", formato: (v) => reais(v).replace(/,\d\d$/, "")})}
</section>

```js
const colunas = [{campo: "referencia", titulo: "Planilha (AAAAMM)"}, {campo: "base", titulo: "Valores"}, {campo: "grupo", titulo: "Grupo"}, {campo: "produto", titulo: "Produto"}, {campo: "nivel", titulo: "Nível"}, {campo: "ano", titulo: "Ano"}, {campo: "valor", titulo: "VBP (R$)"}];
```

<div class="baixar">
  <span>Baixar</span>
  ${botao(`Produtos de ${ano} (CSV)`, () => baixarCSV(produtos.map((d) => ({...d, ano, base: b, referencia: meta.referencia, nivel: "produto"})), colunas, `vbp_ms_${ano}_${b}.csv`))}
  ${botao("Todos os anos e produtos (CSV)", async () => baixarCSV([...await consulta(db, `select * from vbp order by base, grupo, produto, ano`)], colunas, `vbp_ms_completo.csv`))}
  ${botao("Gráfico por produto (PNG)", () => baixarPNG(graficoProdutos, `vbp_ms_produtos_${ano}.png`, {titulo: `VBP de Mato Grosso do Sul por produto, ${ano} (R$, ${b === "corrigido" ? "IGP-DI " + meta.mes_referencia : "nominal"})`, fonte: "Fonte: MAPA, Valor Bruto da Produção Agropecuária. Painel Agropecuário de MS, SEMADESC."}))}
</div>

<p class="fonte">Fonte: Ministério da Agricultura e Pecuária (MAPA), Valor Bruto da Produção Agropecuária, planilha regional de ${meta.mes_referencia}. ${notaCorrigido.replace(/^\*\s*/, "")} ${notasFonte.join(" ")} <a href="${meta.pagina}" target="_blank" rel="noopener">Acessar a página do VBP no MAPA</a></p>
