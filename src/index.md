---
title: Início
toc: false
---

```js
import {mapaMS, segmentado, selecao, fmt, reais, porExtenso, dataBR, COR, RAMPA_VERDE, larguraColuna} from "./components/util.js";
const geo = await FileAttachment("data/ms_municipios.json").json();
const resumo = await FileAttachment("data/inicio.json").json();
const municipios = geo.features.map((f) => ({nome: f.properties.name, cod: String(f.properties.id)})).sort((a, b) => a.nome.localeCompare(b.nome, "pt-BR"));
const nomeDe = new Map(municipios.map((m) => [m.cod, m.nome]));
const extenso = (v, unidade) => {
  const {numero, escala} = porExtenso(v);
  return html`<strong>${numero}</strong> ${escala ? `${escala}${escala === "mil" ? " " : " de "}${unidade}` : unidade}`;
};
```

```js
const inConsulta = selecao(municipios, {rotulo: "Consultar município", valor: municipios.find((m) => m.nome === "Campo Grande"), formato: (m) => m.nome});
const abrir = Object.assign(document.createElement("button"), {type: "button", className: "botao-primario", textContent: "Abrir consulta"});
abrir.addEventListener("click", () => (location.href = `./municipio?municipio=${inConsulta.value.cod}`));
const inCultura = segmentado(["Soja", "Milho"], {rotulo: "Cultura"});
const cultura = Generators.input(inCultura);
const inVariavel = segmentado(["Produção", "Área plantada", "Produtividade"], {rotulo: "Variável"});
const variavel = Generators.input(inVariavel);
```

```js
const CAMPO = {"Área plantada": "area", "Produção": "producao", "Produtividade": "produtividade"};
const UNID = {"Área plantada": "ha", "Produção": "t", "Produtividade": "sc/ha"};
const dadosMapa = resumo.siga.mapa[cultura];
const valores = new Map(Object.entries(dadosMapa?.valores ?? {}).map(([cod, v]) => [cod, {valor_num: v[CAMPO[variavel]] ?? null, localidade: nomeDe.get(cod)}]));
const mapaInicio = mapaMS(geo, valores, {
  largura: larguraColuna(width, 6 / 11, {lacuna: 32}), rampa: RAMPA_VERDE, unidade: UNID[variavel],
  aoClicar: (cod) => (location.href = `./municipio?municipio=${cod}`),
  descricao: `Mapa de ${cultura.toLowerCase()}, ${variavel.toLowerCase()} por município, safra ${dadosMapa?.safra}, segundo o SIGA-MS`
});
```

<section class="inicio-hero">
  <div class="inicio-texto">
    <span class="selo">Base principal: SIGA-MS (Aprosoja/MS)</span>
    <h1>Painel Agropecuário <span class="nao-quebrar">de Mato Grosso do Sul</span></h1>
    <p class="lead">Consulte por município e por safra os dados de produção, preços e custos da agropecuária do estado, veja os mapas e baixe os arquivos.</p>
    <div class="consulta">${inConsulta}${abrir}</div>
    <p class="inicio-credito">Os dados de soja e milho vêm do SIGA-MS, o Sistema de Informação Geográfica do Agronegócio, mantido pela Aprosoja/MS com apoio do Governo de Mato Grosso do Sul. IBGE, CONAB e MAPA aparecem como fontes complementares.</p>
  </div>
  <figure class="inicio-mapa">
    <div class="painel-cab">
      <div><h3>${cultura}, ${variavel.toLowerCase()}</h3><p class="painel-sub" style="margin:0">Safra ${dadosMapa?.safra ?? ""} segundo o SIGA-MS. Clique em um município para abrir a consulta.</p></div>
    </div>
    <div class="filtros" style="margin:10px 0 8px; padding:10px 12px">${inCultura}${inVariavel}</div>
    ${mapaInicio}
  </figure>
</section>

## A safra em números

<p class="nota" style="margin-top:-0.25rem">Totais de Mato Grosso do Sul publicados pelo SIGA-MS. A coluna marcada em amarelo é a estimativa da safra em curso.</p>

```js
const ficha = resumo.siga.ficha;
const celula = (v, unidade) => (v == null ? html`<td>sem dado</td>` : html`<td>${extenso(v, unidade)}</td>`);
display(html`<div class="ficha-rolagem"><table class="ficha">
  <thead><tr><th></th>${ficha.map((c) => html`<th><span>${c.cultura}</span>Safra ${c.safra}${c.estimativa ? html` <em>estimativa</em>` : ""}</th>`)}</tr></thead>
  <tbody>
    <tr><th>Área plantada</th>${ficha.map((c) => celula(c.area, "ha"))}</tr>
    <tr><th>Produção</th>${ficha.map((c) => celula(c.producao, "t"))}</tr>
    <tr><th>Produtividade</th>${ficha.map((c) => (c.produtividade == null ? html`<td>sem dado</td>` : html`<td><strong>${fmt(c.produtividade)}</strong> sc/ha</td>`))}</tr>
  </tbody>
</table></div>`);
```

## Fonte principal: SIGA-MS e Aprosoja/MS

<div class="principais">
  <a class="entrada" href="./siga">
    <h3>Safra de soja e milho por município</h3>
    <p>Área plantada, produção e produtividade dos 79 municípios, safra a safra, com mapa, ranking e série histórica.</p>
    <span class="entrada-dado"><strong>${resumo.siga.primeira_safra} a ${resumo.siga.ultima_safra}</strong>safras disponíveis</span>
    <span class="entrada-abrir">Abrir a safra por município</span>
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

## Fontes complementares

<p class="nota" style="margin-top:-0.25rem">Dados oficiais de outras instituições, para os demais produtos e para comparação.</p>

<table class="lista-fontes">
  <thead><tr><th>Fonte</th><th>Conjunto de dados</th><th>Dado mais recente</th></tr></thead>
  <tbody>
    <tr><td>IBGE</td><td><a href="./lavouras">Lavouras</a> <span class="discreto">Produção Agrícola Municipal, por município, desde 1974</span></td><td>${resumo.complementares.pam ?? ""}</td></tr>
    <tr><td>IBGE</td><td><a href="./pecuaria">Pecuária</a> <span class="discreto">Pesquisa da Pecuária Municipal, por município, desde 1974</span></td><td>${resumo.complementares.ppm ?? ""}</td></tr>
    <tr><td>IBGE</td><td><a href="./florestas">Florestas plantadas</a> <span class="discreto">Extração Vegetal e Silvicultura, por município</span></td><td>${resumo.complementares.pevs ?? ""}</td></tr>
    <tr><td>IBGE</td><td><a href="./lspa">Estimativa da safra</a> <span class="discreto">Levantamento Sistemático da Produção Agrícola, estado, mensal</span></td><td>${resumo.complementares.lspa ?? ""}</td></tr>
    <tr><td>CONAB</td><td><a href="./conab">Grãos e cana-de-açúcar</a> <span class="discreto">Série histórica e levantamentos de safra, estado</span></td><td>${resumo.complementares.conab ?? ""}</td></tr>
    <tr><td>MAPA</td><td><a href="./vbp">Valor Bruto da Produção</a> <span class="discreto">Lavouras e pecuária, estado, anual</span></td><td>${resumo.complementares.vbp ?? ""}</td></tr>
  </tbody>
</table>

<p class="fonte">Atualização automática: produção toda segunda-feira; preços e custo de produção, diariamente. Resumo montado em ${resumo.gerado_em}. <a href="./dados">Ver todos os downloads e fontes</a></p>
