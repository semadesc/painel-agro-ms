---
title: Início
toc: false
---

```js
import {mapaMS, segmentado, selecao, fmt, reais, porExtenso, COR, RAMPA_VERDE, larguraColuna,
  PERIODOS_USO, ROTULO_PERIODO, ORDEM_USO, grupoUso, nomeClasse, temProducao} from "./components/util.js";
const geo = await FileAttachment("data/ms_municipios.json").json();
const resumo = await FileAttachment("data/inicio.json").json();
const U = resumo.uso;
const extenso = (v, unidade) => {
  const {numero, escala} = porExtenso(v);
  return html`<strong>${numero}</strong> ${escala ? `${escala}${escala === "mil" ? " " : " de "}${unidade}` : unidade}`;
};
const UNID = {"Área": "ha", "Produção": "t", "Produtividade": "sc/ha"};
const CAMPO = {"Área": "area", "Produção": "producao", "Produtividade": "produtividade"};
```

```js
const inSafra = selecao([...U.safras].reverse(), {rotulo: "Safra"});
const safra = Generators.input(inSafra);
const inPer = segmentado(PERIODOS_USO, {rotulo: "Período", formato: (p) => ROTULO_PERIODO[p]});
const periodo = Generators.input(inPer);
```

```js
const classes = ORDEM_USO[periodo].filter((c) => (U.area[`${safra}|${periodo}|${c}`] ?? []).some((v) => v > 0));
const inClasse = selecao(classes, {rotulo: "Cultura ou uso do solo", valor: periodo === "1ª safra" ? "Soja" : "Milho",
  formato: (c) => nomeClasse(c, periodo), grupo: grupoUso, largura: "230px"});
const classe = Generators.input(inClasse);
```

```js
const comProducao = temProducao(classe, periodo);
const inVar = segmentado(comProducao ? ["Área", "Produção", "Produtividade"] : ["Área"], {rotulo: "Variável"});
const variavel = Generators.input(inVar);
```

```js
const nome = nomeClasse(classe, periodo);
const serieMun = variavel === "Área" ? U.area[`${safra}|${periodo}|${classe}`] ?? [] : U.producao[`${safra}|${classe}|${CAMPO[variavel]}`] ?? [];
const valores = new Map(U.municipios.map((cod, i) => [cod, {valor_num: serieMun[i] ?? null}]));
const publicado = comProducao ? U.estado[`${safra}|${classe}`]?.[CAMPO[variavel]] ?? null : null;
const somaArea = variavel === "Área" ? serieMun.reduce((a, v) => a + (v ?? 0), 0) : null;
const totalEstado = publicado ?? somaArea;
const mapaInicio = mapaMS(geo, valores, {
  largura: larguraColuna(width, 8 / 12, {lacuna: 0, desconto: 42}), rampa: RAMPA_VERDE, unidade: UNID[variavel],
  aoClicar: (cod) => (location.href = `./municipio?municipio=${cod}`),
  descricao: `Mapa de ${nome.toLowerCase()}, ${variavel.toLowerCase()} por município, ${ROTULO_PERIODO[periodo]} da safra ${safra}, segundo o SIGA-MS`
});
```

<section class="inicio-topo">
  <h1>Painel Agropecuário <span class="nao-quebrar">de Mato Grosso do Sul</span></h1>
  <p class="lead">Consulte por município e por safra os dados de produção, uso do solo, preços e custos da agropecuária do estado, veja os mapas e baixe os arquivos.</p>
</section>

<section class="explorador">
  <div class="explorador-controles">
    ${inSafra}${inPer}${inClasse}${inVar}
    <div class="explorador-total">
      <span class="figura-rotulo">Mato Grosso do Sul</span>
      <span class="figura-valor">${totalEstado != null ? extenso(totalEstado, UNID[variavel]) : html`<strong>sem dado</strong>`}</span>
      <span class="figura-nota">${publicado != null ? "Total do estado publicado pelo SIGA-MS" : "Soma das áreas dos municípios"}</span>
    </div>
    ${comProducao ? "" : html`<p class="nota">Para esta cultura ou uso, o SIGA-MS levanta somente a área.</p>`}
  </div>
  <figure class="explorador-mapa">
    <h3>${nome}: ${variavel.toLowerCase()} por município</h3>
    <p class="painel-sub">${ROTULO_PERIODO[periodo]}, safra ${safra}. Clique em um município para abrir a consulta completa.</p>
    ${mapaInicio}
    <figcaption>Fonte: SIGA-MS (Aprosoja/MS).</figcaption>
  </figure>
</section>

## Soja e milho em números

<p class="nota" style="margin-top:-0.25rem">Totais de Mato Grosso do Sul publicados pelo SIGA-MS. Soja de 1ª safra e milho de 2ª safra. A coluna marcada em amarelo é a estimativa da safra em curso.</p>

```js
const ficha = resumo.siga.ficha;
const celula = (v, unidade) => (v == null ? html`<td>sem dado</td>` : html`<td>${extenso(v, unidade)}</td>`);
display(html`<div class="ficha-rolagem"><table class="ficha">
  <thead><tr><th></th>${ficha.map((c) => html`<th><span>${c.cultura === "Milho" ? "Milho 2ª safra" : c.cultura}</span>Safra ${c.safra}${c.estimativa ? html` <em>estimativa</em>` : ""}</th>`)}</tr></thead>
  <tbody>
    <tr><th>Área plantada</th>${ficha.map((c) => celula(c.area, "ha"))}</tr>
    <tr><th>Produção</th>${ficha.map((c) => celula(c.producao, "t"))}</tr>
    <tr><th>Produtividade</th>${ficha.map((c) => (c.produtividade == null ? html`<td>sem dado</td>` : html`<td><strong>${fmt(c.produtividade)}</strong> sc/ha</td>`))}</tr>
  </tbody>
</table></div>`);
```

## SIGA-MS e Aprosoja/MS

<div class="principais">
  <a class="entrada" href="./uso-solo">
    <h3>Uso e ocupação do solo</h3>
    <p>Área de cada cultura e uso do solo por município, na 1ª e na 2ª safra: soja, milho, sorgo, milheto, algodão, cana, florestas plantadas, pastagem e vegetação.</p>
    <span class="entrada-dado"><strong>${U.safras[0]} a ${U.safras.at(-1)}</strong>safras disponíveis</span>
    <span class="entrada-abrir">Abrir o uso do solo</span>
  </a>
  <a class="entrada" href="./siga">
    <h3>Produção de soja e milho</h3>
    <p>Área plantada, produção e produtividade de soja e de milho 2ª safra nos 79 municípios, safra a safra.</p>
    <span class="entrada-dado"><strong>${resumo.siga.primeira_safra} a ${resumo.siga.ultima_safra}</strong>safras disponíveis</span>
    <span class="entrada-abrir">Abrir a produção por município</span>
  </a>
  <a class="entrada" href="./precos">
    <h3>Preços de soja e milho</h3>
    <p>Cotações diárias em 12 praças do estado, por fonte de mercado, com a média de cada praça.</p>
    <span class="entrada-dado"><strong>${reais(resumo.precos.Soja?.valor)}</strong>soja, por saca, média das praças de MS em ${resumo.precos.Soja?.data ?? ""}</span>
    <span class="entrada-abrir">Abrir os preços</span>
  </a>
  <a class="entrada" href="./custo">
    <h3>Custo de produção</h3>
    <p>Custo por hectare de soja e milho, com a composição por item e a evolução por safra.</p>
    <span class="entrada-dado"><strong>${reais(resumo.custos.Soja?.valor)}</strong>soja, por hectare, safra ${resumo.custos.Soja?.safra ?? ""}</span>
    <span class="entrada-abrir">Abrir o custo de produção</span>
  </a>
</div>

<h2 class="h2-azul">IBGE, CONAB e MAPA</h2>

<table class="lista-fontes">
  <thead><tr><th>Fonte</th><th>Conjunto de dados</th><th>Dado mais recente</th></tr></thead>
  <tbody>
    <tr><td>IBGE</td><td><a href="./lavouras">Lavouras</a> <span class="discreto">Produção Agrícola Municipal, por município, desde 1974</span></td><td>${resumo.outras.pam ?? ""}</td></tr>
    <tr><td>IBGE</td><td><a href="./pecuaria">Pecuária</a> <span class="discreto">Pesquisa da Pecuária Municipal, por município, desde 1974</span></td><td>${resumo.outras.ppm ?? ""}</td></tr>
    <tr><td>IBGE</td><td><a href="./florestas">Florestas plantadas</a> <span class="discreto">Extração Vegetal e Silvicultura, por município</span></td><td>${resumo.outras.pevs ?? ""}</td></tr>
    <tr><td>IBGE</td><td><a href="./lspa">Estimativa da safra</a> <span class="discreto">Levantamento Sistemático da Produção Agrícola, estado, mensal</span></td><td>${resumo.outras.lspa ?? ""}</td></tr>
    <tr><td>CONAB</td><td><a href="./conab">Grãos e cana-de-açúcar</a> <span class="discreto">Série histórica e levantamentos de safra, estado</span></td><td>${resumo.outras.conab ?? ""}</td></tr>
    <tr><td>MAPA</td><td><a href="./vbp">Valor Bruto da Produção</a> <span class="discreto">Lavouras e pecuária, estado, anual</span></td><td>${resumo.outras.vbp ?? ""}</td></tr>
  </tbody>
</table>

<p class="fonte">Atualização automática: produção e uso do solo toda segunda-feira; preços e custo de produção, diariamente. Resumo montado em ${resumo.gerado_em}. <a href="./dados">Ver todos os downloads e fontes</a></p>
