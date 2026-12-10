---
title: Grãos e cana-de-açúcar (CONAB)
toc: false
---

```js
import {segmentado, selecao, figuras, tabela, colunasTempo, botao, baixarCSV, fmt, slug, consulta, inteiro, COR} from "./components/util.js";
const db = await DuckDBClient.of({
  gs: inteiro(FileAttachment("data/conab_serie_historica_graos.parquet")),
  gl: inteiro(FileAttachment("data/conab_levantamento_graos.parquet")),
  cs: inteiro(FileAttachment("data/conab_serie_historica_cana.parquet")),
  cl: inteiro(FileAttachment("data/conab_levantamento_cana.parquet"))
});
const ROTULOS = {
  ano_agricola: "Ano agrícola", safra: "Safra", dsc_safra_previsao: "Safra", uf: "UF", produto: "Produto", id_produto: "Código do produto",
  id_levantamento: "Nº do levantamento", dsc_levantamento: "Levantamento", dsc_situacao_levantamento: "Situação",
  area_plantada_mil_ha: "Área plantada (mil ha)", producao_mil_t: "Produção (mil t)", produtividade_mil_ha_mil_t: "Produtividade (t/ha)",
  producao_acucar_mil_t: "Açúcar (mil t)", producao_etanol_anidro_mil_l: "Etanol anidro (mil L)",
  producao_etanol_hidratado_mil_l: "Etanol hidratado (mil L)", producao_etanol_total_mil_l: "Etanol total (mil L)", produtcao_atr_kg_t: "ATR (kg/t)"
};
const nomeProduto = (p) => p.charAt(0) + p.slice(1).toLowerCase();
const nomeSafra = (s) => (s === "UNICA" ? "Única" : s.replace(" SAFRA", " safra"));
```

<header class="pagina-topo complementar">
  <span class="selo complementar">Fonte complementar: CONAB</span>
  <h1>Grãos e cana-de-açúcar</h1>
  <p class="lead">Estimativas da Companhia Nacional de Abastecimento para Mato Grosso do Sul. A série histórica traz o resultado de cada safra; os levantamentos trazem cada estimativa mensal divulgada durante a safra. Dados como publicados nos arquivos da CONAB, sem tratamento.</p>
  <dl class="meta"><div><dt>Recorte</dt><dd>estado de Mato Grosso do Sul</dd></div><div><dt>Unidades</dt><dd>mil hectares, mil toneladas e toneladas por hectare</dd></div></dl>
</header>

<div class="aviso"><p>Para soja e milho, a referência deste painel é o SIGA-MS (Aprosoja/MS). <a href="./siga">Consultar a safra de soja e milho no SIGA-MS</a></p></div>

```js
const inArq = segmentado(["Grãos", "Cana-de-açúcar"], {rotulo: "Arquivo"});
const arquivo = Generators.input(inArq);
const inTipo = segmentado(["Série histórica", "Levantamentos da safra"], {rotulo: "Tipo"});
const tipo = Generators.input(inTipo);
```

```js
const T = (arquivo === "Grãos" ? "g" : "c") + (tipo === "Série histórica" ? "s" : "l");
const colunas = (await consulta(db, `describe ${T}`)).map((c) => c.column_name);
const colSafra = colunas.includes("dsc_safra_previsao") ? "dsc_safra_previsao" : "safra";
const numericas = colunas.filter((c) => c.includes("_mil_") || c.includes("_kg_"));
const produtos = (await consulta(db, `select distinct produto from ${T} order by produto`)).map((d) => d.produto);
const inProd = selecao(produtos, {rotulo: "Produto", valor: produtos.includes("SOJA") ? "SOJA" : produtos[0], formato: nomeProduto, largura: "220px"});
const produto = Generators.input(inProd);
const inMed = selecao(numericas, {rotulo: "Variável do gráfico", formato: (c) => ROTULOS[c] ?? c, valor: "producao_mil_t", largura: "220px"});
const medida = Generators.input(inMed);
```

```js
const safras = (await consulta(db, `select distinct ${colSafra} as s from ${T} where produto = ? order by s`, [produto])).map((d) => d.s);
const inSafra = segmentado(safras, {rotulo: "Safra", valor: safras.includes("UNICA") ? "UNICA" : safras[0], formato: nomeSafra});
const safra = Generators.input(inSafra);
```

```js
const anos = tipo === "Levantamentos da safra"
  ? (await consulta(db, `select distinct ano_agricola from ${T} where produto = ? and ${colSafra} = ? order by ano_agricola desc`, [produto, safra])).map((d) => d.ano_agricola)
  : [];
const inAno = selecao(anos, {rotulo: "Ano agrícola"});
const anoAgricola = tipo === "Levantamentos da safra" ? Generators.input(inAno) : null;
```

<div class="filtros">${inArq}${inTipo}${produtos.length > 1 ? inProd : ""}${safras.length > 1 ? inSafra : ""}${tipo === "Levantamentos da safra" ? inAno : ""}${inMed}</div>

```js
const linhas = tipo === "Série histórica"
  ? await consulta(db, `select * from ${T} where produto = ? and ${colSafra} = ? order by ano_agricola`, [produto, safra])
  : await consulta(db, `select * from ${T} where produto = ? and ${colSafra} = ? and ano_agricola = ? order by id_levantamento`, [produto, safra, anoAgricola]);
const eixoX = tipo === "Série histórica" ? "ano_agricola" : "dsc_levantamento";
const ult = linhas.at(-1);
const colunasCSV = colunas.map((c) => ({campo: c, titulo: ROTULOS[c] ?? c}));
const nomeBase = `conab_${slug(arquivo)}_${slug(tipo)}_${slug(produto)}_${slug(safra)}${anoAgricola ? "_" + slug(anoAgricola) : ""}`;
```

<div class="figuras-titulo"><strong>${nomeProduto(produto)}, ${nomeSafra(safra).toLowerCase()} safra${ult ? `, ${tipo === "Série histórica" ? ult.ano_agricola : ult.dsc_levantamento}` : ""}</strong><span>Mato Grosso do Sul, ${tipo === "Série histórica" ? "último ano agrícola da série" : "último levantamento"}</span></div>

${figuras(numericas.slice(0, 3).map((c) => ({rotulo: ROTULOS[c] ?? c, valor: ult?.[c] != null ? fmt(ult[c]) : null, ativo: c === medida})))}

```js
const grafico = linhas.length ? colunasTempo(linhas.filter((d) => d[medida] != null), {x: eixoX, y: medida, largura: width - 42, cor: COR.azul, unidade: ROTULOS[medida] ?? medida}) : html`<p class="nota">Sem registros para a seleção.</p>`;
```

<section class="painel">
  <h3>${nomeProduto(produto)}: ${(ROTULOS[medida] ?? medida).toLowerCase()}</h3>
  <p class="painel-sub">Mato Grosso do Sul, ${tipo === "Série histórica" ? "por ano agrícola" : `levantamentos da safra ${anoAgricola}`}.</p>
  ${grafico}
</section>

<section class="painel" style="margin-top:20px">
  <h3>Tabela</h3>
  <p class="painel-sub">Colunas como nos arquivos da CONAB.</p>
  ${tabela(linhas, {colunas: colunas.filter((c) => !["uf", "id_produto"].includes(c)).map((c) => ({campo: c, titulo: ROTULOS[c] ?? c, numero: numericas.includes(c), formato: numericas.includes(c) ? (v) => fmt(v) : undefined})), alturaMax: 460})}
</section>

<div class="baixar">
  <span>Baixar</span>
  ${botao("Esta tabela (CSV)", () => baixarCSV(linhas, colunasCSV, `${nomeBase}.csv`))}
  ${botao("Arquivo completo (CSV)", async () => baixarCSV([...await consulta(db, `select * from ${T} order by produto, ano_agricola`)], colunasCSV, `conab_${slug(arquivo)}_${slug(tipo)}_completo.csv`))}
</div>

<p class="fonte">Fonte: CONAB, Portal de Informações Agropecuárias, arquivos de dados de safra, filtrados para MS. <a href="https://portaldeinformacoes.conab.gov.br/" target="_blank" rel="noopener">Acessar o portal da CONAB</a></p>
