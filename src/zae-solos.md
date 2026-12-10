---
title: Solos (ZAE-MS)
toc: false
---

```js
import {mapaClasses, legendaClasses, feature, hectares} from "./components/mapa-classes.js";
import {selecao, larguraColuna} from "./components/util.js";
const topo = await FileAttachment("data/zae_solos.json").json();
const leg = await FileAttachment("data/zae_solos_legenda.json").json();
const geoMun = await FileAttachment("data/ms_municipios.json").json();
const solos = feature(topo, topo.objects.solos).features;
const contorno = feature(topo, topo.objects.contorno);
const nomesMun = geoMun.features.map((f) => f.properties.name).sort((a, b) => a.localeCompare(b, "pt-BR"));
```

```js
// Cores da legenda oficial do mapa de solos do ZAE-MS: uma cor por subordem, mais as outras áreas
const OUTRAS = [
  {codigo: "PANT", nome: "Pantanal", cor: "#deffe8", grupo: "outras"},
  {codigo: "AGUA", nome: "Corpos d’água", cor: "#e5faff", grupo: "outras"},
  {codigo: "ILHA", nome: "Ilhas", cor: "#267300", grupo: "outras"},
  {codigo: "URB", nome: "Áreas urbanas", cor: "#ff0000", grupo: "outras"}
];
const CLASSES = [...leg.subordens.map((s) => ({codigo: s.codigo, nome: s.nome, cor: s.cor})), ...OUTRAS];
const subordemDe = new Map(leg.classes.map((c) => [c.codigo, c.subordem]));
const classeDe = new Map(leg.classes.map((c) => [c.codigo, c]));
const corDe = new Map(leg.subordens.map((s) => [s.codigo, s.cor]));
const codigoMapa = (f) => subordemDe.get(f.properties.c) ?? f.properties.c;
function dica(f, municipio) {
  const {c, s, a} = f.properties;
  const especial = OUTRAS.find((o) => o.codigo === c);
  const linhas = [];
  if (!especial) {
    if (classeDe.has(c)) linhas.push(["Classe", classeDe.get(c).nome]);
    if (leg.unidades[s]) linhas.push(["Composição", leg.unidades[s]]);
  }
  if (municipio) linhas.push(["Município", municipio]);
  linhas.push(["Área do polígono", hectares(a)]);
  return {titulo: especial ? especial.nome : `Unidade ${s}`, linhas};
}
const total = solos.reduce((soma, f) => soma + f.properties.a, 0);
const areaMapa = new Map(), areaClasse = new Map();
for (const f of solos) {
  areaMapa.set(codigoMapa(f), (areaMapa.get(codigoMapa(f)) ?? 0) + f.properties.a);
  areaClasse.set(f.properties.c, (areaClasse.get(f.properties.c) ?? 0) + f.properties.a);
}
const itens = CLASSES.map((c) => ({...c, area: areaMapa.get(c.codigo) ?? 0}));
const nf1 = new Intl.NumberFormat("pt-BR", {minimumFractionDigits: 1, maximumFractionDigits: 1});
function legendaCompleta() {
  const t = document.createElement("table");
  t.className = "criterios legenda-completa";
  const cab = t.createTHead().insertRow();
  for (const [titulo, num] of [["Classe", false], ["Unidades", false], ["Área (ha)", true], ["%", true]]) {
    const th = document.createElement("th");
    th.textContent = titulo;
    if (num) th.className = "num";
    cab.append(th);
  }
  const corpo = t.createTBody();
  for (const c of leg.classes) {
    const tr = corpo.insertRow();
    const nome = tr.insertCell();
    const amostra = document.createElement("span");
    amostra.className = "amostra";
    amostra.style.background = corDe.get(c.subordem);
    nome.append(amostra, document.createTextNode(c.nome));
    tr.insertCell().textContent = c.unidades;
    const area = areaClasse.get(c.codigo) ?? 0;
    const ta = tr.insertCell();
    ta.className = "num";
    ta.textContent = hectares(area).replace(" ha", "");
    const tp = tr.insertCell();
    tp.className = "num";
    tp.textContent = nf1.format((100 * area) / total);
  }
  return t;
}
```

<header class="pagina-topo complementar">
  <span class="selo complementar">Fonte: ZAE-MS (SEMADESC e Embrapa Solos)</span>
  <h1>Solos</h1>
  <p class="lead">Mapa de solos de Mato Grosso do Sul na área de abrangência do Zoneamento Agroecológico do Estado (ZAE-MS), por unidade de mapeamento. Passe o mouse ou toque no mapa para ver a unidade, a composição e o município de cada área.</p>
  <dl class="meta">
    <div><dt>Estudo</dt><dd>ZAE-MS, 2025</dd></div>
    <div><dt>Escala temática</dt><dd>1:100.000</dd></div>
    <div><dt>Unidades de mapeamento</dt><dd>${Object.keys(leg.unidades).length}</dd></div>
  </dl>
</header>

```js
const inMun = selecao(["Todo o estado", ...nomesMun], {rotulo: "Aproximar no município", largura: "240px"});
const municipio = Generators.input(inMun);
```

<div class="filtros">${inMun}</div>

```js
const mapa = mapaClasses(solos, {contorno, municipios: geoMun, largura: larguraColuna(width, 5 / 8), classes: CLASSES,
  classeDe: codigoMapa, dica, descricao: "Mapa de solos de Mato Grosso do Sul, ZAE-MS"});
const legenda = legendaClasses(itens, {total, aoDestacar: (c) => mapa.destacar(c)});
```

```js
mapa.focar(municipio === "Todo o estado" ? null : geoMun.features.find((f) => f.properties.name === municipio));
```

<div class="grade-mapa-classes">
  <section class="painel">
    <h3>Unidades de mapeamento de solos</h3>
    <p class="painel-sub">Use os botões para aproximar. No computador, arraste para mover e use Ctrl + rolagem; no celular, use dois dedos.</p>
    ${mapa}
  </section>
  <section class="painel">
    <h3>Área por subordem</h3>
    <p class="painel-sub">Cor do mapa pela classe dominante de cada unidade. Clique ou toque em uma subordem para destacá-la no mapa.</p>
    ${legenda}
    <p class="nota-classes">O Pantanal não foi levantado no estudo.</p>
  </section>
</div>

## Legenda completa

Classes de solo dominantes nas unidades de mapeamento, com as unidades de cada classe e a área no estado.

<div class="painel painel-criterios">${legendaCompleta()}</div>

## Nota técnica

O mapa foi elaborado no âmbito do Projeto de Zoneamento Agroecológico do Estado de Mato Grosso do Sul, por convênio de cooperação técnica entre o Governo do Estado, por meio da SEMADESC, e a Embrapa Solos. O estudo considera levantamentos de solos no nível de reconhecimento de alta intensidade, com escala temática de 1:100.000, abrangendo associações de classes de solos.

Os dados refletem interpretações técnicas baseadas nos conhecimentos atuais e devem ser usados com cautela. Para áreas específicas, é fundamental realizar análises técnicas detalhadas.

<p class="fonte">Fonte: Zoneamento Agroecológico do Estado de Mato Grosso do Sul (ZAE-MS), SEMADESC e Embrapa Solos, 2025. Limites municipais: IBGE.</p>
