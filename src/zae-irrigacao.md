---
title: Potencial de terras para irrigação (ZAE-MS)
toc: false
---

```js
import {mapaClasses, legendaClasses, feature, hectares} from "./components/mapa-classes.js";
import {selecao, larguraColuna} from "./components/util.js";
const topo = await FileAttachment("data/zae_irrigacao.json").json();
const unidades = await FileAttachment("data/zae_unidades.json").json();
const geoMun = await FileAttachment("data/ms_municipios.json").json();
const solos = feature(topo, topo.objects.solos).features;
const contorno = feature(topo, topo.objects.contorno);
const nomesMun = geoMun.features.map((f) => f.properties.name).sort((a, b) => a.localeCompare(b, "pt-BR"));
```

```js
// Classes, cores e critérios da legenda oficial do mapa do ZAE-MS
const CLASSES = [
  {codigo: 1, nome: "Muito alto", cor: "#267300", criterio: "Classe 1 + classe 2 ≥ 75%"},
  {codigo: 2, nome: "Alto", cor: "#98e600", criterio: "Classe 1 + classe 2 ≥ 50% e < 75%"},
  {codigo: 3, nome: "Médio", cor: "#ffaa00", criterio: "Classe 1 + classe 2 + classe 3 ≥ 40%"},
  {codigo: 4, nome: "Médio⁻", cor: "#ffdb69", criterio: "Classe 4 = 60% e classe 3 = 40%, com predomínio de textura arenosa"},
  {codigo: 5, nome: "Baixo", cor: "#ffff73", criterio: "Classe 3 ≥ 60% e < 80%, ou classe 4 ≥ 50%"},
  {codigo: 6, nome: "Muito baixo", cor: "#cccccc", criterio: "Classe 3 < 20% e classe 4 < 50%"},
  {codigo: 7, nome: "Sem aptidão", cor: "#d78b73", criterio: "Classe 5 ou classe 6 ≥ 50%"},
  {codigo: 8, nome: "Pantanal", cor: "#c3fde7", grupo: "outras"},
  {codigo: 10, nome: "Água", cor: "#005ce6", grupo: "outras"},
  {codigo: 11, nome: "Áreas urbanas", cor: "#828282", grupo: "outras"},
  {codigo: 9, nome: "Ilhas fluviais", cor: "#ffffff", contorno: "#8a9097", grupo: "outras"}
];
const RELEVO = {1: "plano", 2: "plano e suave ondulado", 3: "suave ondulado", 4: "ondulado", 5: "forte ondulado"};
const nomeDe = new Map(CLASSES.map((c) => [c.codigo, c.nome]));
function dica(f, municipio) {
  const {p, r, u, a} = f.properties;
  const titulo = p === 8 ? "Pantanal" : p === 9 ? "Ilha fluvial" : p === 10 ? "Água" : p === 11 ? u
    : p === 7 ? "Sem aptidão para irrigação" : `Potencial ${nomeDe.get(p).toLowerCase()}`;
  const linhas = [];
  if (unidades[u]) linhas.push(["Solo", `${u}, ${unidades[u]}`]);
  if (RELEVO[r]) linhas.push(["Relevo", RELEVO[r]]);
  if (municipio) linhas.push(["Município", municipio]);
  linhas.push(["Área do polígono", hectares(a)]);
  return {titulo, linhas};
}
const total = solos.reduce((s, f) => s + f.properties.a, 0);
const areaDe = new Map();
for (const f of solos) areaDe.set(f.properties.p, (areaDe.get(f.properties.p) ?? 0) + f.properties.a);
const itens = CLASSES.map((c) => ({...c, area: areaDe.get(c.codigo) ?? 0}));
function tabelaCriterios() {
  const t = document.createElement("table");
  t.className = "criterios";
  const cab = t.createTHead().insertRow();
  for (const titulo of ["Potencial", "Ambientes (UM) com classes de terra para irrigação na condição"]) {
    const th = document.createElement("th");
    th.textContent = titulo;
    cab.append(th);
  }
  const corpo = t.createTBody();
  for (const c of CLASSES.filter((c) => c.criterio)) {
    const tr = corpo.insertRow();
    const nome = tr.insertCell();
    const amostra = document.createElement("span");
    amostra.className = "amostra";
    amostra.style.background = c.cor;
    nome.append(amostra, document.createTextNode(c.nome));
    tr.insertCell().textContent = c.criterio;
  }
  return t;
}
```

<header class="pagina-topo complementar">
  <span class="selo complementar">Fonte: ZAE-MS (SEMADESC e Embrapa Solos)</span>
  <h1>Potencial de terras para irrigação</h1>
  <p class="lead">Classes de potencial das terras de Mato Grosso do Sul para irrigação, segundo o Zoneamento Agroecológico do Estado (ZAE-MS). Passe o mouse ou toque no mapa para ver a classe, o solo, o relevo e o município de cada área.</p>
  <dl class="meta">
    <div><dt>Estudo</dt><dd>ZAE-MS, 2025</dd></div>
    <div><dt>Escala temática</dt><dd>1:100.000</dd></div>
    <div><dt>Área mapeada</dt><dd>${hectares(total)}</dd></div>
  </dl>
</header>

```js
const inMun = selecao(["Todo o estado", ...nomesMun], {rotulo: "Aproximar no município", largura: "240px"});
const municipio = Generators.input(inMun);
```

<div class="filtros">${inMun}</div>

```js
const mapa = mapaClasses(solos, {contorno, municipios: geoMun, largura: larguraColuna(width, 5 / 8), classes: CLASSES,
  classeDe: (f) => f.properties.p, dica, descricao: "Mapa do potencial de terras para irrigação em Mato Grosso do Sul, ZAE-MS"});
const legenda = legendaClasses(itens, {total, aoDestacar: (c) => mapa.destacar(c)});
```

```js
mapa.focar(municipio === "Todo o estado" ? null : geoMun.features.find((f) => f.properties.name === municipio));
```

<div class="grade-mapa-classes">
  <section class="painel">
    <h3>Classes de potencial de terras para irrigação</h3>
    <p class="painel-sub">Use os botões para aproximar. No computador, arraste para mover e use Ctrl + rolagem; no celular, use dois dedos.</p>
    ${mapa}
  </section>
  <section class="painel">
    <h3>Área por classe</h3>
    <p class="painel-sub">Área em hectares e participação na área do estado. Clique ou toque em uma classe para destacá-la no mapa.</p>
    ${legenda}
    <p class="nota-classes">O Pantanal não foi levantado no estudo.</p>
  </section>
</div>

## Como as classes são definidas

Cada ambiente, ou unidade de mapeamento de solos (UM), recebe a classe de potencial conforme a participação das classes de terra para irrigação nos seus componentes.

<div class="painel painel-criterios">${tabelaCriterios()}</div>

<p class="nota">O enquadramento é feito de forma descendente, do maior potencial (muito alto) para o menor (muito baixo). Assim, a UM enquadrada em uma classe não entra nas classes de potencial inferior.</p>

## Nota técnica

O mapa foi elaborado no âmbito do Projeto de Zoneamento Agroecológico do Estado de Mato Grosso do Sul, por convênio de cooperação técnica entre o Governo do Estado, por meio da SEMADESC, e a Embrapa Solos. O estudo considera levantamentos de solos no nível de reconhecimento de alta intensidade, com escala temática de 1:100.000, abrangendo associações de classes de solos.

Os dados refletem interpretações técnicas baseadas nos conhecimentos atuais e devem ser usados com cautela. Para áreas específicas, é fundamental realizar análises técnicas detalhadas.

<p class="fonte">Fonte: Zoneamento Agroecológico do Estado de Mato Grosso do Sul (ZAE-MS), SEMADESC e Embrapa Solos, 2025. Limites municipais: IBGE.</p>
