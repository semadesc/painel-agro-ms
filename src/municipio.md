---
title: Consulta por município
toc: false
---

```js
import {mapaMS, selecao, figuras, tabela, colunasTempo, legenda, botao, baixarCSV, consulta, inteiro,
  fmt, reais, dataBR, slug, COR, RAMPA_VERDE, ORDEM_USO, ROTULO_PERIODO, nomeClasse, larguraColuna} from "./components/util.js";
const geo = await FileAttachment("data/ms_municipios.json").json();
const db = await DuckDBClient.of({
  siga: inteiro(FileAttachment("data/siga_municipios.parquet")),
  uso: inteiro(FileAttachment("data/uso_solo.parquet")),
  precos: inteiro(FileAttachment("data/precos_medias.parquet")),
  pam: inteiro(FileAttachment("data/pam.parquet")),
  rebanhos: inteiro(FileAttachment("data/ppm_rebanhos.parquet")),
  floresta: inteiro(FileAttachment("data/pevs_area.parquet"))
});
const municipios = geo.features.map((f) => ({nome: f.properties.name, cod: String(f.properties.id)})).sort((a, b) => a.nome.localeCompare(b.nome, "pt-BR"));
const pedido = new URLSearchParams(location.search).get("municipio");
const inicial = municipios.find((m) => m.cod === pedido || m.nome === pedido) ?? municipios.find((m) => m.nome === "Campo Grande");
const anoPam = (await consulta(db, `select max(periodo) as p from pam`))[0].p;
const anoPpm = (await consulta(db, `select max(periodo) as p from rebanhos`))[0].p;
const anoPevs = (await consulta(db, `select max(periodo) as p from floresta`))[0].p;
const safraUso = (await consulta(db, `select max(safra) as s from uso`))[0].s;
```

<header class="pagina-topo">
  <span class="selo">Fontes: SIGA-MS, Aprosoja/MS e IBGE</span>
  <h1>Consulta por município</h1>
  <p class="lead">Escolha um município para ver, numa só página, a produção de soja e de milho 2ª safra e o uso do solo segundo o SIGA-MS, e os dados do IBGE sobre lavouras, rebanhos e florestas plantadas.</p>
</header>

```js
const inMun = selecao(municipios, {rotulo: "Município", valor: inicial, formato: (m) => m.nome, largura: "280px"});
const mun = Generators.input(inMun);
```

<div class="filtros">${inMun}</div>

```js
history.replaceState(null, "", `?municipio=${mun.cod}`);
const localizador = mapaMS(geo, new Map([[mun.cod, {valor_num: 1}]]), {
  largura: Math.min(300, larguraColuna(width, 3 / 12)), rampa: [COR.verde], selecionado: mun.cod, mostrarLegenda: false, mostrarDica: false,
  aoClicar: (cod) => inMun.definir(municipios.find((m) => m.cod === cod)), descricao: `Localização de ${mun.nome} em Mato Grosso do Sul`
});
const siga = await consulta(db, `
  select replace(periodo, ' (estimativa)', '') as safra, periodo like '%estimativa%' as estimativa,
    max(case when categoria = 'Soja' and variavel = 'Área plantada' then valor_num end) as soja_area,
    max(case when categoria = 'Soja' and variavel = 'Produção' then valor_num end) as soja_producao,
    max(case when categoria = 'Soja' and variavel = 'Produtividade' then valor_num end) as soja_produtividade,
    max(case when categoria = 'Milho' and variavel = 'Área plantada' then valor_num end) as milho_area,
    max(case when categoria = 'Milho' and variavel = 'Produção' then valor_num end) as milho_producao,
    max(case when categoria = 'Milho' and variavel = 'Produtividade' then valor_num end) as milho_produtividade
  from siga where cod_ibge = ? group by 1, 2 order by 1 desc`, [mun.cod]);
const recente = siga.find((d) => !d.estimativa && (d.soja_producao != null || d.milho_producao != null));
const estimativa = siga.find((d) => d.estimativa);
const precoPraca = await consulta(db, `select produto, preco, data from precos where cod_ibge = ? and data = (select max(data) from precos where cod_ibge = ?)`, [mun.cod, mun.cod]);
```

<div class="colunas-ficha">
  <section class="painel">
    <h3>${mun.nome}</h3>
    <p class="painel-sub">Código IBGE ${mun.cod}. Clique no mapa para trocar de município.</p>
    ${localizador}
  </section>
  <section>
    <div class="figuras-titulo"><strong>Safra ${recente?.safra ?? ""} segundo o SIGA-MS</strong><span>Valores do município publicados pela Aprosoja/MS</span></div>
    ${figuras([
      {rotulo: "Soja, área plantada", valor: recente?.soja_area ?? null, unidade: "ha", ativo: true},
      {rotulo: "Soja, produção", valor: recente?.soja_producao ?? null, unidade: "t"},
      {rotulo: "Soja, produtividade", valor: recente?.soja_produtividade ?? null, unidade: "sc/ha"}
    ])}
    ${figuras([
      {rotulo: "Milho 2ª safra, área plantada", valor: recente?.milho_area ?? null, unidade: "ha", ativo: true},
      {rotulo: "Milho 2ª safra, produção", valor: recente?.milho_producao ?? null, unidade: "t"},
      {rotulo: "Milho 2ª safra, produtividade", valor: recente?.milho_produtividade ?? null, unidade: "sc/ha"}
    ])}
    ${estimativa ? html`<p class="nota">Estimativa do SIGA-MS para a safra ${estimativa.safra}: soja com ${fmt(estimativa.soja_area)} ha plantados${estimativa.soja_producao != null ? html`, ${fmt(estimativa.soja_producao)} t e ${fmt(estimativa.soja_produtividade)} sc/ha` : ""}.</p>` : ""}
    ${precoPraca.length ? html`<p class="nota">${mun.nome} é praça de preço da Aprosoja/MS. Média das fontes em ${dataBR(precoPraca[0].data)}: ${precoPraca.map((d) => `${d.produto.toLowerCase()} ${reais(d.preco)} por saca`).join(", ")}. <a href="./precos">Ver a série de preços</a></p>` : ""}
  </section>
</div>

## Produção de soja e milho

```js
const largMetade = larguraColuna(width, 1 / 2);
const serieSoja = siga.filter((d) => d.soja_producao != null).map((d) => ({...d, periodo: d.estimativa ? `${d.safra} (estimativa)` : d.safra})).reverse();
const serieMilho = siga.filter((d) => d.milho_producao != null).map((d) => ({...d, periodo: d.safra})).reverse();
const estimado = (d) => d.estimativa;
```

<div class="colunas-iguais">
  <section class="painel">
    <h3>Soja: produção por safra</h3>
    <p class="painel-sub">Toneladas.</p>
    ${serieSoja.some(estimado) ? legenda([[COR.verde, "Safra com levantamento"], [COR.cinzaMedio, "Estimativa"]]) : ""}
    ${serieSoja.length ? colunasTempo(serieSoja, {x: "periodo", y: "soja_producao", largura: largMetade, altura: 250, cor: COR.verde, unidade: "t", destacar: estimado, rotuloX: (s) => s.replace(" (estimativa)", " (est.)")}) : html`<p class="nota">Sem produção de soja publicada pelo SIGA-MS.</p>`}
  </section>
  <section class="painel">
    <h3>Milho 2ª safra: produção por safra</h3>
    <p class="painel-sub">Toneladas.</p>
    ${serieMilho.length ? colunasTempo(serieMilho, {x: "periodo", y: "milho_producao", largura: largMetade, altura: 250, cor: COR.verde, unidade: "t"}) : html`<p class="nota">Sem produção de milho 2ª safra publicada pelo SIGA-MS.</p>`}
  </section>
</div>

<section class="painel" style="margin-top:20px">
  <h3>Todas as safras</h3>
  <p class="painel-sub">Área plantada em hectares, produção em toneladas e produtividade em sacas de 60 kg por hectare.</p>
  ${tabela(siga.map((d) => ({...d, safraRotulo: d.estimativa ? `${d.safra} (estimativa)` : d.safra})), {colunas: [
    {campo: "safraRotulo", titulo: "Safra"},
    {campo: "soja_area", titulo: "Soja, área", numero: true, formato: fmt}, {campo: "soja_producao", titulo: "Soja, produção", numero: true, formato: fmt},
    {campo: "soja_produtividade", titulo: "Soja, produtividade", numero: true, formato: fmt},
    {campo: "milho_area", titulo: "Milho 2ª, área", numero: true, formato: fmt}, {campo: "milho_producao", titulo: "Milho 2ª, produção", numero: true, formato: fmt},
    {campo: "milho_produtividade", titulo: "Milho 2ª, produtividade", numero: true, formato: fmt}
  ], ordem: {campo: "safraRotulo", sentido: -1}, alturaMax: 520})}
</section>

<p class="fonte">Fonte: Aprosoja/MS, SIGA-MS. <a href="./siga">Abrir a produção de soja e milho de todos os municípios</a></p>

## Uso e ocupação do solo

```js
const usoMun = await consulta(db, `select periodo, classe, area_ha from uso where cod_ibge = ? and safra = ? and area_ha > 0`, [mun.cod, safraUso]);
const tabelaUso = (periodo) => usoMun.filter((d) => d.periodo === periodo)
  .sort((a, b) => ORDEM_USO[periodo].indexOf(a.classe) - ORDEM_USO[periodo].indexOf(b.classe))
  .map((d) => ({...d, nome: nomeClasse(d.classe, periodo)}));
```

<div class="colunas-iguais">
  <section class="painel">
    <h3>${ROTULO_PERIODO["1ª safra"]}, safra ${safraUso}</h3>
    <p class="painel-sub">Área de cada cultura e uso do solo no município, em hectares.</p>
    ${tabela(tabelaUso("1ª safra"), {colunas: [{campo: "nome", titulo: "Cultura ou uso"}, {campo: "area_ha", titulo: "Área (ha)", numero: true, formato: (v) => fmt(Math.round(v))}], alturaMax: 420, vazio: "Sem área mapeada."})}
  </section>
  <section class="painel">
    <h3>${ROTULO_PERIODO["2ª safra"]}, safra ${safraUso}</h3>
    <p class="painel-sub">Área de cada cultura e uso do solo no município, em hectares.</p>
    ${tabela(tabelaUso("2ª safra"), {colunas: [{campo: "nome", titulo: "Cultura ou uso"}, {campo: "area_ha", titulo: "Área (ha)", numero: true, formato: (v) => fmt(Math.round(v))}], alturaMax: 420, vazio: "Sem área mapeada."})}
  </section>
</div>

<p class="fonte">Fonte: SIGA-MS (Aprosoja/MS), uso e ocupação do solo, licença CC BY-NC 4.0. <a href="./uso-solo">Abrir o uso do solo de todos os municípios</a></p>

<h2 class="h2-azul">Dados do IBGE</h2>

```js
const lavouras = await consulta(db, `
  select categoria as produto,
    max(case when variavel = 'Área colhida' then valor_num end) as area,
    max(case when variavel = 'Quantidade produzida' then valor_num end) as quantidade,
    max(case when variavel = 'Quantidade produzida' then unidade end) as unidade,
    max(case when variavel = 'Valor da produção' then valor_num end) as valor_producao
  from pam where cod_ibge = ? and periodo = ? and categoria <> 'Total' group by 1
  having max(case when variavel = 'Valor da produção' then valor_num end) is not null order by valor_producao desc`, [mun.cod, anoPam]);
const rebanhos = await consulta(db, `select categoria as tipo, valor_num as efetivo, valor from rebanhos where cod_ibge = ? and periodo = ? and categoria <> 'Total' order by valor_num desc nulls last`, [mun.cod, anoPpm]);
const florestas = await consulta(db, `select categoria as especie, valor_num as area, valor from floresta where cod_ibge = ? and periodo = ? and categoria <> 'Total' and variavel not like '%percentual%' order by valor_num desc nulls last`, [mun.cod, anoPevs]);
```

<div class="colunas-iguais">
  <section class="painel">
    <h3>Lavouras, ${anoPam}</h3>
    <p class="painel-sub">Produção Agrícola Municipal (PAM). Valor da produção em mil reais.</p>
    ${tabela(lavouras, {colunas: [
      {campo: "produto", titulo: "Produto"},
      {campo: "area", titulo: "Área colhida (ha)", numero: true, formato: fmt},
      {campo: "quantidade", titulo: "Quantidade", numero: true, formato: (v, l) => (v == null ? "" : `${fmt(v)} ${(l.unidade ?? "").toLowerCase()}`)},
      {campo: "valor_producao", titulo: "Valor (mil R$)", numero: true, formato: fmt}
    ], ordem: {campo: "valor_producao", sentido: -1}, alturaMax: 420, vazio: "Sem registro na PAM."})}
    <p class="fonte"><a href="./lavouras">Abrir lavouras de todos os municípios</a></p>
  </section>
  <section class="painel">
    <h3>Rebanhos, ${anoPpm}</h3>
    <p class="painel-sub">Pesquisa da Pecuária Municipal (PPM). Efetivo em cabeças.</p>
    ${tabela(rebanhos, {colunas: [{campo: "tipo", titulo: "Rebanho"}, {campo: "efetivo", titulo: "Efetivo", numero: true, formato: (v, l) => (v == null ? l.valor : fmt(v))}], ordem: {campo: "efetivo", sentido: -1}, alturaMax: 300, vazio: "Sem registro na PPM."})}
    <h3 style="margin-top:1.25rem">Florestas plantadas, ${anoPevs}</h3>
    <p class="painel-sub">Produção da Extração Vegetal e da Silvicultura (PEVS). Área em hectares em 31 de dezembro.</p>
    ${tabela(florestas, {colunas: [{campo: "especie", titulo: "Espécie"}, {campo: "area", titulo: "Área (ha)", numero: true, formato: (v, l) => (v == null ? l.valor : fmt(v))}], ordem: {campo: "area", sentido: -1}, alturaMax: 260, vazio: "Sem registro na PEVS."})}
  </section>
</div>

<div class="baixar">
  <span>Baixar</span>
  ${botao("SIGA-MS do município (CSV)", () => baixarCSV(siga.map((d) => ({...d, municipio: mun.nome, cod_ibge: mun.cod, estimativa: d.estimativa ? "sim" : "não"})), [
    {campo: "municipio", titulo: "Município"}, {campo: "cod_ibge", titulo: "Código IBGE"}, {campo: "safra", titulo: "Safra"}, {campo: "estimativa", titulo: "Estimativa"},
    {campo: "soja_area", titulo: "Soja, área plantada (ha)"}, {campo: "soja_producao", titulo: "Soja, produção (t)"}, {campo: "soja_produtividade", titulo: "Soja, produtividade (sc/ha)"},
    {campo: "milho_area", titulo: "Milho 2ª safra, área plantada (ha)"}, {campo: "milho_producao", titulo: "Milho 2ª safra, produção (t)"}, {campo: "milho_produtividade", titulo: "Milho 2ª safra, produtividade (sc/ha)"}
  ], `siga_${slug(mun.nome)}.csv`))}
  ${botao(`Uso do solo ${safraUso} (CSV)`, () => baixarCSV(usoMun.map((d) => ({...d, municipio: mun.nome, cod_ibge: mun.cod, safra: safraUso})), [
    {campo: "municipio", titulo: "Município"}, {campo: "cod_ibge", titulo: "Código IBGE"}, {campo: "safra", titulo: "Safra"}, {campo: "periodo", titulo: "Período"},
    {campo: "classe", titulo: "Cultura ou uso do solo"}, {campo: "area_ha", titulo: "Área (ha)"}
  ], `uso_solo_${slug(mun.nome)}_${slug(safraUso)}.csv`))}
  ${botao(`Lavouras ${anoPam} (CSV)`, () => baixarCSV(lavouras.map((d) => ({...d, municipio: mun.nome, ano: anoPam})), [
    {campo: "municipio", titulo: "Município"}, {campo: "ano", titulo: "Ano"}, {campo: "produto", titulo: "Produto"}, {campo: "area", titulo: "Área colhida (ha)"},
    {campo: "quantidade", titulo: "Quantidade produzida"}, {campo: "unidade", titulo: "Unidade da quantidade"}, {campo: "valor_producao", titulo: "Valor da produção (mil R$)"}
  ], `pam_${slug(mun.nome)}_${anoPam}.csv`))}
  ${botao(`Rebanhos ${anoPpm} (CSV)`, () => baixarCSV(rebanhos.map((d) => ({...d, municipio: mun.nome, ano: anoPpm})), [
    {campo: "municipio", titulo: "Município"}, {campo: "ano", titulo: "Ano"}, {campo: "tipo", titulo: "Rebanho"}, {campo: "valor", titulo: "Efetivo (cabeças)"}
  ], `ppm_${slug(mun.nome)}_${anoPpm}.csv`))}
</div>

<p class="fonte">Fontes: Aprosoja/MS (SIGA-MS e preços) e IBGE (PAM, PPM e PEVS). Dados como publicados, sem tratamento.</p>
