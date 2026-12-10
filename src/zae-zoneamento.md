---
title: Zoneamento agroecológico (ZAE-MS)
toc: false
---

```js
import {mapaBlocos} from "./components/mapa-blocos.js";
import {legendaClasses, hectares} from "./components/mapa-classes.js";
import {selecao, larguraColuna} from "./components/util.js";
const zon = await FileAttachment("data/zae_zoneamento.json").json();
const geoMun = await FileAttachment("data/ms_municipios.json").json();
const nomesMun = geoMun.features.map((f) => f.properties.name).sort((a, b) => a.localeCompare(b, "pt-BR"));
```

```js
// Zonas, convenções e cores da legenda oficial do mapa do ZAE-MS (código = valor no arquivo original)
const CLASSES = [
  {codigo: 5, nome: "ZA, zona agrícola", cor: "#e9ffbe"},
  {codigo: 7, nome: "ZCE, zonas de culturas especiais (drenagem deficiente)", cor: "#cccccc"},
  {codigo: 11, nome: "ZC, zonas de conservação (APP)", cor: "#009c86"},
  {codigo: 12, nome: "ZR, zonas de restauração (APP sem vegetação natural)", cor: "#feff00"},
  {codigo: 8, nome: "ZSA, zona sem aptidão (severo risco de erosão)", cor: "#ff7f7f"},
  {codigo: 1, nome: "Pantanal", cor: "#c3fde7", grupo: "outras"},
  {codigo: 10, nome: "Terras indígenas", cor: "#ff0ddf", grupo: "outras"},
  {codigo: 9, nome: "Unidades de conservação", cor: "#ff82e8", grupo: "outras"},
  {codigo: 2, nome: "Água", cor: "#005ce6", grupo: "outras"},
  {codigo: 3, nome: "Áreas urbanas", cor: "#828282", grupo: "outras"},
  {codigo: 4, nome: "Ilhotas fluviais", cor: "#ffffff", contorno: "#8a9097", grupo: "outras"}
];
const nomeDe = new Map(CLASSES.map((c) => [c.codigo, c.nome]));
const total = Object.values(zon.area).reduce((s, v) => s + v, 0);
const itens = CLASSES.map((c) => ({...c, area: zon.area[c.codigo] ?? 0}));
function dica(codigo, municipio) {
  const linhas = [];
  if (municipio) linhas.push(["Município", municipio]);
  return {titulo: nomeDe.get(codigo) ?? "", linhas};
}
```

<header class="pagina-topo complementar">
  <span class="selo complementar">Fonte: ZAE-MS (SEMADESC e Embrapa Solos)</span>
  <h1>Zoneamento agroecológico</h1>
  <p class="lead">Zonas de aptidão agroecológica das terras de Mato Grosso do Sul, segundo o Zoneamento Agroecológico do Estado (ZAE-MS). Passe o mouse ou toque no mapa para ver a zona e o município de cada ponto.</p>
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
const mapa = mapaBlocos({url: "./blocos/zae-zoneamento/{z}/{x}/{y}.png", blocos: zon.blocos, zMin: zon.zMin, zMax: zon.zMax,
  municipios: geoMun, largura: larguraColuna(width, 5 / 8), classes: CLASSES, dica,
  descricao: "Mapa do zoneamento agroecológico de Mato Grosso do Sul, ZAE-MS"});
const legenda = legendaClasses(itens, {total, aoDestacar: (c) => mapa.destacar(c)});
```

```js
mapa.focar(municipio === "Todo o estado" ? null : geoMun.features.find((f) => f.properties.name === municipio));
```

<div class="grade-mapa-classes">
  <section class="painel">
    <h3>Aptidão agroecológica</h3>
    <p class="painel-sub">Use os botões para aproximar. No computador, arraste para mover e use Ctrl + rolagem; no celular, use dois dedos.</p>
    ${mapa}
  </section>
  <section class="painel">
    <h3>Área por zona</h3>
    <p class="painel-sub">Área em hectares e participação na área do estado. Clique ou toque em uma zona para destacá-la no mapa.</p>
    ${legenda}
    <p class="nota-classes">APP: área de preservação permanente. O Pantanal não foi levantado no estudo.</p>
  </section>
</div>

## Nota técnica

O mapa foi elaborado no âmbito do Projeto de Zoneamento Agroecológico do Estado de Mato Grosso do Sul, por convênio de cooperação técnica entre o Governo do Estado, por meio da SEMADESC, e a Embrapa Solos, a partir do cruzamento e da interpretação de dados do MapBiomas, da FBDS, da FUNAI, da AGRAER e da Embrapa. O estudo considera levantamentos de solos no nível de reconhecimento de alta intensidade, com escala temática de 1:100.000, abrangendo associações de classes de solos.

Os dados refletem interpretações técnicas baseadas nos conhecimentos atuais e devem ser usados com cautela. Para áreas específicas, é fundamental realizar análises técnicas detalhadas.

<p class="fonte">Fonte: Zoneamento Agroecológico do Estado de Mato Grosso do Sul (ZAE-MS), SEMADESC e Embrapa Solos, 2025. Limites municipais: IBGE.</p>
