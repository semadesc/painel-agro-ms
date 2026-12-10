// Componentes comuns do painel: formatação, controles, mapa de MS, gráficos, tabelas e downloads.
// Convenção de cores: verde = SIGA-MS e Aprosoja/MS; azul = IBGE, CONAB e MAPA, e elementos de interação. Os valores são exibidos como as fontes publicam, sem cálculo.
import * as Plot from "npm:@observablehq/plot";
import * as d3 from "npm:d3";

// ---------------------------------------------------------------- cores
export const COR = {
  verde: "#009e3d", verdeEscuro: "#006b2d", azul: "#004f9f", azulNoite: "#14387f",
  amarelo: "#ffd500", grafite: "#1d1d1b", cinza: "#565758", cinzaMedio: "#8a9097",
  linha: "#dde1e6", nevoa: "#f1f1f2"
};
// Rampas sequenciais (claro para escuro), uma por nível de fonte
export const RAMPA_VERDE = ["#e3f3e8", "#b3dfc1", "#77c495", "#36a865", "#008739", "#005a26"];
export const RAMPA_AZUL = ["#e5eef8", "#b7cfec", "#7fa8d9", "#4a80c2", "#1d5ea9", "#003d7d"];
export const RAMPA = RAMPA_VERDE;

// ---------------------------------------------------------------- números
export const nf = new Intl.NumberFormat("pt-BR", {maximumFractionDigits: 2});
const nf0 = new Intl.NumberFormat("pt-BR", {maximumFractionDigits: 0});
const nf1 = new Intl.NumberFormat("pt-BR", {maximumFractionDigits: 1});
const nf2 = new Intl.NumberFormat("pt-BR", {minimumFractionDigits: 2, maximumFractionDigits: 2});
const moeda = new Intl.NumberFormat("pt-BR", {style: "currency", currency: "BRL"});
export const fmt = (v) => (v == null || Number.isNaN(v) ? "" : nf.format(v));
export const fmt0 = (v) => (v == null || Number.isNaN(v) ? "" : nf0.format(v));
export const reais = (v) => (v == null || Number.isNaN(v) ? "" : moeda.format(v));

// Rótulo compacto para eixos e legendas: 25 mil, 4,6 mi, 1,2 bi
export const curto = (v) => {
  const a = Math.abs(v);
  if (a >= 1e9) return nf1.format(v / 1e9) + " bi";
  if (a >= 1e6) return nf1.format(v / 1e6) + " mi";
  if (a >= 1e4) return nf1.format(v / 1e3) + " mil";
  return nf1.format(v);
};

// Número grande por extenso para indicadores: {numero: "4,62", escala: "milhões"}
export function porExtenso(v) {
  if (v == null || Number.isNaN(v)) return {numero: "", escala: ""};
  const a = Math.abs(v);
  if (a >= 1e9) return {numero: nf2.format(v / 1e9), escala: a < 2e9 ? "bilhão" : "bilhões"};
  if (a >= 1e6) return {numero: nf2.format(v / 1e6), escala: a < 2e6 ? "milhão" : "milhões"};
  if (a >= 1e5) return {numero: nf1.format(v / 1e3), escala: "mil"};
  return {numero: nf.format(v), escala: ""};
}

export const dataBR = (iso) => (iso ? String(iso).slice(0, 10).split("-").reverse().join("/") : "");

export function slug(t) {
  return String(t).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "");
}
const semAcento = (t) => String(t).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();

// Consulta ao DuckDB devolvendo objetos simples
export async function consulta(db, sql, params) {
  const res = await db.query(sql, params);
  return Array.from(res, (r) => (typeof r.toJSON === "function" ? r.toJSON() : r));
}

// Baixa o arquivo inteiro antes de entregá-lo ao DuckDB. Sem isso, o DuckDB lê o Parquet
// em pedaços (requisições HTTP com Range), que alguns proxies de rede corrompem,
// gerando o erro "TProtocolException: Invalid data".
export async function inteiro(arquivo) {
  const buffer = await arquivo.arrayBuffer();
  const url = URL.createObjectURL(new Blob([buffer]));
  return {file: {name: arquivo.name, mimeType: arquivo.mimeType, url: async () => url, arrayBuffer: async () => buffer}};
}

// Largura útil de uma coluna da grade, descontando borda e preenchimento do painel (42 px).
// As grades de duas colunas valem a partir de 1101 px de janela (ver estilo.css).
export function larguraColuna(largura, fracao = 1, {lacuna = 20, desconto = 42, limite = 1101} = {}) {
  const duas = typeof window !== "undefined" && window.matchMedia(`(min-width: ${limite}px)`).matches;
  return Math.max(240, Math.floor((duas && fracao < 1 ? (largura - lacuna) * fracao : largura) - desconto));
}

// ---------------------------------------------------------------- elementos
function el(tag, classe, texto) {
  const e = document.createElement(tag);
  if (classe) e.className = classe;
  if (texto != null) e.textContent = texto;
  return e;
}

// Controle segmentado (escolha única entre poucas opções). Funciona com Generators.input.
export function segmentado(opcoes, {rotulo, valor, formato = String} = {}) {
  const raiz = el("div", "segmentado");
  const id = "seg-" + Math.random().toString(36).slice(2, 9);
  if (rotulo) {
    const r = el("span", "controle-rotulo", rotulo);
    r.id = id;
    raiz.append(r);
  }
  const grupo = el("div", "segmentado-opcoes");
  grupo.setAttribute("role", "radiogroup");
  if (rotulo) grupo.setAttribute("aria-labelledby", id);
  const botoes = opcoes.map((op, i) => {
    const b = el("button", null, formato(op));
    b.type = "button";
    b.setAttribute("role", "radio");
    b.addEventListener("click", () => definir(i, true));
    grupo.append(b);
    return b;
  });
  grupo.addEventListener("keydown", (e) => {
    const i = opcoes.indexOf(raiz.value);
    const passo = e.key === "ArrowRight" || e.key === "ArrowDown" ? 1 : e.key === "ArrowLeft" || e.key === "ArrowUp" ? -1 : 0;
    if (!passo) return;
    e.preventDefault();
    const j = (i + passo + opcoes.length) % opcoes.length;
    definir(j, true);
    botoes[j].focus();
  });
  raiz.append(grupo);
  function definir(i, emitir) {
    raiz.value = opcoes[i];
    botoes.forEach((b, k) => {
      b.setAttribute("aria-checked", String(k === i));
      b.tabIndex = k === i ? 0 : -1;
    });
    if (emitir) raiz.dispatchEvent(new Event("input", {bubbles: true}));
  }
  const inicial = valor === undefined ? 0 : Math.max(0, opcoes.indexOf(valor));
  definir(inicial, false);
  return raiz;
}

// Lista de seleção com rótulo acima, no padrão visual do painel. Funciona com Generators.input.
export function selecao(opcoes, {rotulo, valor, formato = String, largura, grupo = null} = {}) {
  const raiz = el("label", "selecao");
  if (rotulo) raiz.append(el("span", "controle-rotulo", rotulo));
  const s = el("select");
  if (largura) s.style.minWidth = largura;
  const grupos = new Map();
  opcoes.forEach((op, i) => {
    const o = el("option", null, formato(op));
    o.value = String(i);
    if (grupo) {
      const g = grupo(op);
      if (!grupos.has(g)) {
        const og = el("optgroup");
        og.label = g;
        grupos.set(g, og);
        s.append(og);
      }
      grupos.get(g).append(o);
    } else {
      s.append(o);
    }
  });
  raiz.append(s);
  const definir = (i) => {
    s.value = String(i);
    raiz.value = opcoes[i];
  };
  definir(valor === undefined || opcoes.indexOf(valor) < 0 ? 0 : opcoes.indexOf(valor));
  s.addEventListener("change", () => {
    raiz.value = opcoes[+s.value];
    raiz.dispatchEvent(new Event("input", {bubbles: true}));
  });
  // permite mudar o valor a partir de outro elemento (por exemplo, um clique no mapa)
  raiz.definir = (op) => {
    const i = opcoes.indexOf(op);
    if (i < 0 || raiz.value === op) return;
    definir(i);
    raiz.dispatchEvent(new Event("input", {bubbles: true}));
  };
  return raiz;
}

// Indicadores: [{rotulo, valor, unidade, nota, ativo}]. valor é número ou texto já formatado.
export function figuras(itens) {
  const raiz = el("div", "figuras");
  for (const it of itens) {
    const f = el("div", "figura" + (it.ativo ? " figura-ativa" : ""));
    f.append(el("span", "figura-rotulo", it.rotulo));
    const v = el("span", "figura-valor");
    if (typeof it.valor === "number") {
      const {numero, escala} = porExtenso(it.valor);
      v.append(el("strong", null, it.prefixo ? `${it.prefixo} ${numero}` : numero));
      const u = [escala, it.unidade].filter(Boolean).join(escala && it.unidade ? (escala === "mil" ? " " : " de ") : "");
      if (u) v.append(el("span", "figura-unidade", u));
    } else {
      v.append(el("strong", null, it.valor ?? "sem dado"));
      if (it.unidade) v.append(el("span", "figura-unidade", it.unidade));
    }
    f.append(v);
    if (it.nota) f.append(el("span", "figura-nota", it.nota));
    raiz.append(f);
  }
  return raiz;
}

const ICONE_BAIXAR = `<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M8 2v8m0 0 3.5-3.5M8 10 4.5 6.5M3 13h10" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>`;

// Botão de download
export function botao(texto, acao, {icone = true} = {}) {
  const b = el("button", "botao");
  b.type = "button";
  if (icone) b.insertAdjacentHTML("beforeend", ICONE_BAIXAR);
  b.append(el("span", null, texto));
  b.addEventListener("click", async () => {
    b.disabled = true;
    try {
      await acao();
    } finally {
      b.disabled = false;
    }
  });
  return b;
}

// ---------------------------------------------------------------- tabela
// colunas: [{campo, titulo, formato, numero}] ; busca: campo de texto para filtrar
export function tabela(linhas, {colunas, busca = null, alturaMax = 480, vazio = "Nenhum registro.", ordem = null} = {}) {
  const raiz = el("div", "tabela");
  let filtro = "";
  let chaveOrdem = ordem?.campo ?? null;
  let sentido = ordem?.sentido ?? -1;
  if (busca) {
    const caixa = el("input", "tabela-busca");
    caixa.type = "search";
    caixa.placeholder = busca.placeholder ?? "Buscar";
    caixa.setAttribute("aria-label", busca.placeholder ?? "Buscar");
    caixa.addEventListener("input", () => {
      filtro = semAcento(caixa.value.trim());
      desenhar();
    });
    raiz.append(caixa);
  }
  const rolagem = el("div", "tabela-rolagem");
  rolagem.style.maxHeight = `${alturaMax}px`;
  const t = el("table");
  const thead = el("thead");
  const trh = el("tr");
  colunas.forEach((c) => {
    const th = el("th");
    if (c.numero) th.className = "num";
    const b = el("button", null, c.titulo);
    b.type = "button";
    b.addEventListener("click", () => {
      sentido = chaveOrdem === c.campo ? -sentido : c.numero ? -1 : 1;
      chaveOrdem = c.campo;
      desenhar();
    });
    th.append(b);
    trh.append(th);
  });
  thead.append(trh);
  const tbody = el("tbody");
  t.append(thead, tbody);
  rolagem.append(t);
  raiz.append(rolagem);
  const rodape = el("p", "tabela-contagem");
  raiz.append(rodape);
  function desenhar() {
    let ls = linhas;
    if (filtro && busca) ls = ls.filter((l) => semAcento(l[busca.campo]).includes(filtro));
    if (chaveOrdem) {
      ls = [...ls].sort((a, b) => {
        const x = a[chaveOrdem], y = b[chaveOrdem];
        if (x == null && y == null) return 0;
        if (x == null) return 1;
        if (y == null) return -1;
        return (typeof x === "number" ? x - y : String(x).localeCompare(String(y), "pt-BR")) * sentido;
      });
    }
    trh.querySelectorAll("th").forEach((th, i) => {
      th.setAttribute("aria-sort", colunas[i].campo === chaveOrdem ? (sentido > 0 ? "ascending" : "descending") : "none");
    });
    tbody.replaceChildren(
      ...(ls.length
        ? ls.map((l) => {
            const tr = el("tr");
            colunas.forEach((c) => {
              const td = el("td", c.numero ? "num" : null, c.formato ? c.formato(l[c.campo], l) : l[c.campo] ?? "");
              tr.append(td);
            });
            return tr;
          })
        : [(() => {
            const tr = el("tr");
            const td = el("td", "vazio", vazio);
            td.colSpan = colunas.length;
            tr.append(td);
            return tr;
          })()])
    );
    rodape.textContent = ls.length === linhas.length ? `${linhas.length} registros` : `${ls.length} de ${linhas.length} registros`;
  }
  desenhar();
  return raiz;
}

// ---------------------------------------------------------------- mapa de MS
// valores: Map(código IBGE -> {valor_num, valor, localidade}); zero e ausência ficam em cinza
export function mapaMS(geo, valores, {
  largura = 640, rampa = RAMPA_VERDE, unidade = "", formato = fmt, selecionado = null,
  aoClicar = null, descricao = "Mapa dos municípios de Mato Grosso do Sul", rotuloVazio = "Sem registro",
  mostrarLegenda = true, mostrarDica = true
} = {}) {
  const W = Math.max(260, Math.round(largura));
  const proj = d3.geoMercator().fitWidth(W - 8, geo);
  let caminho = d3.geoPath(proj);
  const [[x0, y0], [, y1]] = caminho.bounds(geo);
  const [tx, ty] = proj.translate();
  proj.translate([tx + 4 - x0, ty + 4 - y0]);
  caminho = d3.geoPath(proj);
  const alturaMapa = Math.ceil(y1 - y0) + 8;
  const temLegenda = mostrarLegenda && [...valores.values()].some((d) => d.valor_num > 0);
  const H = alturaMapa + (temLegenda ? 64 : 8);

  const positivos = [...valores.values()].map((d) => d.valor_num).filter((v) => v != null && v > 0);
  const distintos = new Set(positivos).size;
  const nClasses = Math.max(1, Math.min(rampa.length, distintos));
  const cores = rampa.slice(rampa.length - nClasses);
  const escala = positivos.length ? d3.scaleQuantile(positivos, cores) : null;
  const corDe = (d) => (d && d.valor_num > 0 && escala ? escala(d.valor_num) : COR.nevoa);

  const NS = "http://www.w3.org/2000/svg";
  const raiz = el("figure", "mapa");
  const svg = document.createElementNS(NS, "svg");
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.setAttribute("width", W);
  svg.setAttribute("height", H);
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", descricao);
  svg.setAttribute("font-family", "Avenir Next LT Pro, Avenir Next, Avenir, Segoe UI, Arial, sans-serif");
  const gMun = document.createElementNS(NS, "g");
  const gRealce = document.createElementNS(NS, "g");
  gRealce.setAttribute("pointer-events", "none");
  svg.append(gMun, gRealce);

  const dica = el("div", "mapa-dica");
  dica.hidden = true;
  const caminhos = new Map();
  for (const f of geo.features) {
    const cod = String(f.properties.id);
    const d = valores.get(cod);
    const p = document.createElementNS(NS, "path");
    p.setAttribute("d", caminho(f));
    p.setAttribute("fill", corDe(d));
    p.setAttribute("stroke", "#ffffff");
    p.setAttribute("stroke-width", "0.8");
    p.setAttribute("stroke-linejoin", "round");
    if (aoClicar) p.style.cursor = "pointer";
    p.addEventListener("pointerenter", () => {
      realce.setAttribute("d", p.getAttribute("d"));
      realce.style.display = "";
    });
    p.addEventListener("pointermove", (e) => {
      if (!mostrarDica) return;
      const caixa = raiz.getBoundingClientRect();
      dica.replaceChildren();
      const forte = el("strong");
      if (d && d.valor_num != null) {
        forte.textContent = `${formato(d.valor_num)}${unidade ? " " + unidade : ""}`;
      } else {
        forte.textContent = d?.valor === "X" ? "Valor sob sigilo" : rotuloVazio;
      }
      dica.append(forte, el("span", null, f.properties.name));
      if (aoClicar) dica.append(el("em", null, "Clique para selecionar"));
      dica.hidden = false;
      const x = e.clientX - caixa.left, y = e.clientY - caixa.top;
      dica.style.left = `${Math.min(x + 14, caixa.width - 190)}px`;
      dica.style.top = `${Math.max(0, y - 64)}px`;
    });
    p.addEventListener("pointerleave", () => {
      dica.hidden = true;
      realce.style.display = "none";
    });
    if (aoClicar) p.addEventListener("click", () => aoClicar(cod, f.properties.name));
    gMun.append(p);
    caminhos.set(cod, p);
  }
  // contorno do município selecionado (amarelo sobre traço escuro, visível em qualquer cor)
  if (selecionado && caminhos.has(String(selecionado))) {
    const dsel = caminhos.get(String(selecionado)).getAttribute("d");
    for (const [cor, larg] of [[COR.grafite, 4.2], [COR.amarelo, 2.4]]) {
      const s = document.createElementNS(NS, "path");
      s.setAttribute("d", dsel);
      s.setAttribute("fill", "none");
      s.setAttribute("stroke", cor);
      s.setAttribute("stroke-width", larg);
      s.setAttribute("stroke-linejoin", "round");
      gRealce.append(s);
    }
  }
  const realce = document.createElementNS(NS, "path");
  realce.setAttribute("fill", "none");
  realce.setAttribute("stroke", COR.azulNoite);
  realce.setAttribute("stroke-width", "2");
  realce.setAttribute("stroke-linejoin", "round");
  realce.style.display = "none";
  gRealce.append(realce);

  // legenda por classes (quantis) dentro do SVG, para seguir junto no download
  if (temLegenda && escala) {
    const g = document.createElementNS(NS, "g");
    g.setAttribute("transform", `translate(4, ${alturaMapa + 8})`);
    const larguraLeg = Math.min(W - 8, 420);
    const passo = larguraLeg / (cores.length + 1);
    const lim = escala.quantiles();
    const apertado = passo < 58;
    const titulo = document.createElementNS(NS, "text");
    titulo.setAttribute("y", 10);
    titulo.setAttribute("font-size", 12);
    titulo.setAttribute("font-weight", 600);
    titulo.setAttribute("fill", COR.cinza);
    titulo.textContent = `${unidade || "Valor"}${apertado ? " (cinza: sem registro)" : ""}`;
    g.append(titulo);
    const caixas = [[COR.nevoa, "0 ou sem registro"], ...cores.map((c) => [c, null])];
    caixas.forEach(([c], i) => {
      const r = document.createElementNS(NS, "rect");
      r.setAttribute("x", i * passo);
      r.setAttribute("y", 18);
      r.setAttribute("width", passo - 2);
      r.setAttribute("height", 12);
      r.setAttribute("rx", 2);
      r.setAttribute("fill", c);
      g.append(r);
    });
    const textos = [["", 0]];
    lim.forEach((q, i) => textos.push([curto(q), (i + 2) * passo - 1]));
    const t0 = document.createElementNS(NS, "text");
    t0.setAttribute("x", 0);
    t0.setAttribute("y", 46);
    t0.setAttribute("font-size", 11);
    t0.setAttribute("fill", COR.cinza);
    t0.textContent = apertado ? "" : "sem registro";
    g.append(t0);
    lim.forEach((q, i) => {
      if (apertado && i % 2 === 1 && lim.length > 3) return;
      const t = document.createElementNS(NS, "text");
      t.setAttribute("x", (i + 2) * passo - 1);
      t.setAttribute("y", 46);
      t.setAttribute("font-size", 11);
      t.setAttribute("text-anchor", "middle");
      t.setAttribute("fill", COR.cinza);
      t.textContent = curto(q);
      g.append(t);
    });
    svg.append(g);
  }
  raiz.append(svg, dica);
  return raiz;
}

// ---------------------------------------------------------------- gráficos
const estiloPlot = {fontFamily: "inherit", fontSize: "12.5px", color: COR.cinza, overflow: "visible"};

// Colunas ao longo do tempo (uma série). destacar(d) marca a coluna em cinza (ex.: estimativa).
export function colunasTempo(dados, {x, y, largura = 640, altura = 280, cor = COR.azul, unidade = "", formato = fmt,
  destacar = null, rotuloX = (d) => d} = {}) {
  const n = Math.max(1, new Set(dados.map((d) => d[x])).size);
  const marginLeft = 62, marginRight = 6;
  const passo = Math.max(1, (largura - marginLeft - marginRight) / n);
  const inset = Math.max(1, (passo - 24) / 2);
  const texto = dados.length > 0 && Number.isNaN(Number(dados[0][x]));
  const dominio = [...new Set(dados.map((d) => d[x]))];
  // com muitos períodos, mostra um rótulo a cada k para não sobrepor
  const k = texto ? Math.max(1, Math.ceil(n / Math.max(4, Math.floor((largura - marginLeft) / 64)))) : 1;
  const larguraRotulo = Math.max(0, ...dominio.map((d) => String(rotuloX(d)).length)) * 6.9;
  const girar = texto && passo * k < larguraRotulo + 10;
  const marcarCada = !texto && n > 15 ? (largura < 600 ? 10 : 5) : 1;
  return Plot.plot({
    width: largura, height: altura, marginLeft, marginRight, marginTop: 26, marginBottom: girar ? 62 : 30,
    style: estiloPlot,
    x: {type: "band", label: null, tickSize: 0, padding: 0, domain: dominio, tickRotate: girar ? -38 : 0,
        tickFormat: (d) => (marcarCada > 1 && Number(d) % marcarCada !== 0 ? "" : k > 1 && (dominio.length - 1 - dominio.indexOf(d)) % k !== 0 ? "" : rotuloX(d))},
    y: {label: unidade || null, grid: true, tickSize: 0, nice: true, tickFormat: curto, labelArrow: "none", labelAnchor: "top"},
    marks: [
      Plot.barY(dados, {x, y, fill: (d) => (destacar && destacar(d) ? COR.cinzaMedio : cor), insetLeft: inset, insetRight: inset, ry2: 4}),
      Plot.ruleY([0], {stroke: COR.cinza, strokeWidth: 1}),
      Plot.tip(dados, Plot.pointerX({x, y, fill: "white", stroke: COR.linha,
        title: (d) => `${rotuloX(d[x])}\n${formato(d[y])}${unidade ? " " + unidade : ""}${destacar && destacar(d) ? "\nEstimativa" : ""}`}))
    ]
  });
}

// Barras horizontais ordenadas (uma série), com valor na ponta. comparar: campo de referência (traço cinza).
export function barrasHorizontais(dados, {x, y, largura = 640, cor = COR.azul, unidade = "", formato = fmt, comparar = null,
  margemEsquerda = 190, formatoRotulo = null} = {}) {
  const ordenados = [...dados].sort((a, b) => (b[x] ?? 0) - (a[x] ?? 0));
  // Em telas estreitas, o nome de cada barra fica acima dela, e as barras ocupam toda a largura
  const estreito = largura < 520;
  const passo = estreito ? 46 : 32;
  const altura = Math.max(80, ordenados.length * passo + 36);
  const margens = estreito ? {esq: 2, dir: 8} : {esq: Math.min(margemEsquerda, Math.round(largura * 0.4)), dir: 96};
  const maior = d3.max(ordenados, (d) => Math.max(d[x] ?? 0, comparar ? d[comparar] ?? 0 : 0)) ?? 0;
  const rotulo = formatoRotulo ?? formato;
  const posRotulo = (d) => Math.max(d[x] ?? 0, comparar ? d[comparar] ?? 0 : 0);
  // Reserva espaço para o rótulo de valor ao fim de cada barra, sem que ele saia do gráfico
  const area = largura - margens.esq - margens.dir;
  const limite = d3.max(ordenados, (d) => {
    const livre = Math.max(area * 0.35, area + margens.dir - 7 - String(rotulo(d[x])).length * 7.4);
    return posRotulo(d) * area / livre;
  }) ?? 0;
  const topo = estreito ? 24 : 0, base = estreito ? 6 : 0, centro = (topo - base) / 2;
  return Plot.plot({
    width: largura, height: altura, marginLeft: margens.esq, marginRight: margens.dir, marginTop: 8, marginBottom: 28,
    style: estiloPlot,
    y: estreito ? {axis: null, domain: ordenados.map((d) => d[y]), padding: 0}
      : {label: null, domain: ordenados.map((d) => d[y]), tickSize: 0, padding: 0.36},
    x: {label: unidade || null, grid: true, tickSize: 0, nice: true, domain: [0, Math.max(maior * 1.02, limite)], tickFormat: curto,
      labelArrow: "none", labelAnchor: "right", ticks: estreito ? 3 : undefined},
    marks: [
      Plot.barX(ordenados, {x, y, fill: cor, rx2: 4, insetTop: topo, insetBottom: base}),
      comparar ? Plot.tickX(ordenados, {x: comparar, y, stroke: COR.grafite, strokeWidth: 2,
        insetTop: estreito ? topo - 3 : -3, insetBottom: estreito ? base - 3 : -3}) : null,
      estreito ? Plot.text(ordenados, {x: () => 0, y, text: (d) => d[y], textAnchor: "start", dy: -12, fill: COR.grafite}) : null,
      Plot.text(ordenados, {x: posRotulo, y, text: (d) => rotulo(d[x]), textAnchor: "start", dx: 7, dy: centro, fill: COR.grafite, fontWeight: 600}),
      Plot.ruleX([0], {stroke: COR.cinza}),
      Plot.tip(ordenados, Plot.pointerY({x, y, fill: "white", stroke: COR.linha,
        title: (d) => `${d[y]}\n${formato(d[x])}${unidade ? " " + unidade : ""}${comparar && d[comparar] != null ? `\nReferência: ${formato(d[comparar])}` : ""}`}))
    ]
  });
}

// Linha ao longo do tempo (uma série), com régua e dica que acompanham o ponteiro
export function linhaTempo(dados, {x, y, largura = 640, altura = 300, cor = COR.verde, unidade = "", formato = fmt, rotulo = (d) => ""} = {}) {
  return Plot.plot({
    width: largura, height: altura, marginLeft: 56, marginRight: 16, marginTop: 26, marginBottom: 32,
    style: estiloPlot,
    x: {type: "time", label: null, tickSize: 0,
        tickFormat: (d) => (d.getMonth() === 0 ? `jan\n${d.getFullYear()}` : d.toLocaleDateString("pt-BR", {month: "short"}).replace(".", ""))},
    y: {label: unidade || null, grid: true, tickSize: 0, nice: true, labelArrow: "none", labelAnchor: "top", tickFormat: (v) => nf.format(v)},
    marks: [
      Plot.lineY(dados, {x, y, stroke: cor, strokeWidth: 2, curve: "linear"}),
      Plot.ruleX(dados, Plot.pointerX({x, stroke: COR.cinzaMedio, strokeWidth: 1})),
      Plot.dot(dados, Plot.pointerX({x, y, fill: cor, stroke: "white", strokeWidth: 2, r: 5})),
      Plot.tip(dados, Plot.pointerX({x, y, fill: "white", stroke: COR.linha, title: (d) => `${rotulo(d)}\n${formato(d[y])}${unidade ? " " + unidade : ""}`}))
    ]
  });
}

// Legenda simples: [[cor, texto], ...]
export function legenda(itens) {
  const raiz = el("div", "legenda");
  for (const [cor, texto, tipo] of itens) {
    const i = el("span", "legenda-item");
    const m = el("span", tipo === "traco" ? "legenda-traco" : "legenda-caixa");
    m.style.background = cor;
    i.append(m, document.createTextNode(texto));
    raiz.append(i);
  }
  return raiz;
}

// ---------------------------------------------------------------- downloads
function salvar(blob, nome) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = nome;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

// CSV com separador ";" e vírgula decimal, que o Excel em português abre direto.
export function baixarCSV(linhas, colunas, nome) {
  const cel = (v) => {
    if (v == null) return "";
    if (typeof v === "number") return String(v).replace(".", ",");
    const s = String(v);
    return /[;"\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  };
  const txt = [colunas.map((c) => c.titulo).join(";")]
    .concat(linhas.map((l) => colunas.map((c) => cel(l[c.campo])).join(";")))
    .join("\r\n");
  salvar(new Blob(["﻿" + txt], {type: "text/csv;charset=utf-8"}), nome);
}

// Prepara o SVG de uma figura para download, com título e fonte escritos na imagem
function svgParaExportar(figura, {titulo = "", fonte = ""} = {}) {
  const original = figura.tagName.toLowerCase() === "svg" ? figura : figura.querySelector("svg");
  const svg = original.cloneNode(true);
  const vb = (svg.getAttribute("viewBox") || `0 0 ${original.clientWidth} ${original.clientHeight}`).split(/\s+/).map(Number);
  const [, , w, h] = vb;
  const topo = titulo ? 34 : 8, base = fonte ? 30 : 8;
  const NS = "http://www.w3.org/2000/svg";
  const novo = document.createElementNS(NS, "svg");
  novo.setAttribute("xmlns", NS);
  novo.setAttribute("viewBox", `0 0 ${w + 16} ${h + topo + base}`);
  novo.setAttribute("width", w + 16);
  novo.setAttribute("height", h + topo + base);
  novo.setAttribute("font-family", "Avenir Next LT Pro, Avenir Next, Avenir, Segoe UI, Arial, sans-serif");
  const fundo = document.createElementNS(NS, "rect");
  fundo.setAttribute("width", "100%");
  fundo.setAttribute("height", "100%");
  fundo.setAttribute("fill", "#ffffff");
  novo.append(fundo);
  if (titulo) {
    const t = document.createElementNS(NS, "text");
    t.setAttribute("x", 8);
    t.setAttribute("y", 22);
    t.setAttribute("font-size", 15);
    t.setAttribute("font-weight", 700);
    t.setAttribute("fill", COR.grafite);
    t.textContent = titulo;
    novo.append(t);
  }
  const g = document.createElementNS(NS, "g");
  g.setAttribute("transform", `translate(8, ${topo})`);
  svg.removeAttribute("width");
  svg.removeAttribute("height");
  svg.setAttribute("width", w);
  svg.setAttribute("height", h);
  g.append(svg);
  novo.append(g);
  if (fonte) {
    const t = document.createElementNS(NS, "text");
    t.setAttribute("x", 8);
    t.setAttribute("y", h + topo + 20);
    t.setAttribute("font-size", 11);
    t.setAttribute("fill", COR.cinza);
    t.textContent = fonte;
    novo.append(t);
  }
  return novo;
}

export function baixarSVG(figura, nome, opcoes = {}) {
  const svg = svgParaExportar(figura, opcoes);
  salvar(new Blob([new XMLSerializer().serializeToString(svg)], {type: "image/svg+xml"}), nome);
}

// PNG em resolução dobrada
export async function baixarPNG(figura, nome, opcoes = {}) {
  const svg = svgParaExportar(figura, opcoes);
  const w = +svg.getAttribute("width"), h = +svg.getAttribute("height");
  const url = URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(svg)], {type: "image/svg+xml"}));
  const img = new Image();
  await new Promise((ok, erro) => {
    img.onload = ok;
    img.onerror = erro;
    img.src = url;
  });
  const canvas = document.createElement("canvas");
  canvas.width = w * 2;
  canvas.height = h * 2;
  const ctx = canvas.getContext("2d");
  ctx.scale(2, 2);
  ctx.drawImage(img, 0, 0, w, h);
  URL.revokeObjectURL(url);
  await new Promise((ok) => canvas.toBlob((b) => (salvar(b, nome), ok()), "image/png"));
}

// ---------------------------------------------------------------- uso e ocupação do solo (SIGA-MS)
export const PERIODOS_USO = ["1ª safra", "2ª safra"];
export const ROTULO_PERIODO = {"1ª safra": "1ª safra (verão)", "2ª safra": "2ª safra (inverno)"};
// ordem de exibição das classes, como na legenda do SIGA-WEB
export const ORDEM_USO = {
  "1ª safra": ["Soja", "Milho", "Algodão", "Cana-de-açúcar", "Eucalipto", "Pinus", "Seringueira", "Pastagem", "Vegetação remanescente", "Outros usos"],
  "2ª safra": ["Milho", "Sorgo", "Milheto", "Algodão", "Mandioca", "Soja", "Cana-de-açúcar", "Eucalipto", "Pinus", "Seringueira", "Pastagem", "Vegetação remanescente", "Outros usos"]
};
export const grupoUso = (c) =>
  ["Eucalipto", "Pinus", "Seringueira"].includes(c) ? "Florestas plantadas"
  : ["Pastagem", "Vegetação remanescente", "Outros usos"].includes(c) ? "Outras coberturas do solo" : "Lavouras";
// nome da classe com a safra quando ela existe nas duas (milho e soja)
export const nomeClasse = (classe, periodo) =>
  ["Milho", "Soja"].includes(classe) && !(classe === "Soja" && periodo === "1ª safra") ? `${classe} ${periodo}` : classe;
// soja (1ª safra) e milho (2ª safra) têm também produção e produtividade no SIGA-MS
export const temProducao = (classe, periodo) => (classe === "Soja" && periodo === "1ª safra") || (classe === "Milho" && periodo === "2ª safra");
