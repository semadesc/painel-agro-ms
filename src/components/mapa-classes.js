// Mapa temático de polígonos por classe (por exemplo, os mapas do Zoneamento Agroecológico).
// Projeção cônica equivalente de Albers ajustada a MS. Aproximação por botões, arraste, dois dedos
// ou Ctrl + rolagem; dica ao passar o mouse ou tocar; destaque de uma classe; foco em um município.
import * as d3 from "npm:d3";
import * as topojson from "npm:topojson-client";

export const feature = (topologia, objeto) => topojson.feature(topologia, objeto);

const NS = "http://www.w3.org/2000/svg";
const FONTE = "Avenir Next LT Pro, Avenir Next, Avenir, Segoe UI, Arial, sans-serif";
const COR = {azulNoite: "#14387f", grafite: "#1d1d1b", amarelo: "#ffd500"};
const nf0 = new Intl.NumberFormat("pt-BR", {maximumFractionDigits: 0});
const nf1 = new Intl.NumberFormat("pt-BR", {minimumFractionDigits: 1, maximumFractionDigits: 1});
export const hectares = (v) => `${nf0.format(v)} ha`;

function el(tag, classe, texto) {
  const e = document.createElement(tag);
  if (classe) e.className = classe;
  if (texto != null) e.textContent = texto;
  return e;
}
function sv(tag, atributos = {}) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(atributos)) e.setAttribute(k, v);
  return e;
}

const ICONES = {
  mais: `<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M8 3v10M3 8h10" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>`,
  menos: `<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M3 8h10" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>`,
  estado: `<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M2.5 6V2.5H6M10 2.5h3.5V6M13.5 10v3.5H10M6 13.5H2.5V10" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>`
};

// feicoes: polígonos GeoJSON; contorno: contorno do estado; municipios: FeatureCollection com properties.name
// classes: [{codigo, nome, cor, contorno?}]; classeDe(f) devolve o código; dica(f, municipio) devolve {titulo, linhas}
export function mapaClasses(feicoes, {contorno, municipios = null, largura = 800, classes, classeDe, dica,
  descricao = "Mapa de Mato Grosso do Sul"} = {}) {
  const W = Math.max(280, Math.round(largura));
  const proj = d3.geoConicEqualArea().parallels([-18, -22]).rotate([54.5, 0]).fitWidth(W - 16, contorno);
  let caminho = d3.geoPath(proj);
  const [[x0, y0], [, y1]] = caminho.bounds(contorno);
  const [tx, ty] = proj.translate();
  proj.translate([tx + 8 - x0, ty + 8 - y0]);
  caminho = d3.geoPath(proj);
  const H = Math.ceil(y1 - y0) + 16;

  const raiz = el("figure", "mapa mapa-classes");
  const svg = sv("svg", {viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: "img", "aria-label": descricao, "font-family": FONTE});
  const g = sv("g");
  const gPol = sv("g");
  const gLinhas = sv("g", {"pointer-events": "none"});
  g.append(gPol, gLinhas);
  svg.append(g);

  const porCodigo = new Map(classes.map((c) => [c.codigo, c]));
  const caminhos = feicoes.map((f) => {
    const codigo = classeDe(f);
    const c = porCodigo.get(codigo);
    const cor = c?.cor ?? "#eeeeee";
    const p = sv("path", {d: caminho(f), fill: cor, stroke: c?.contorno ?? cor, "stroke-width": c?.contorno ? 0.8 : 0.6,
      "stroke-linejoin": "round", "vector-effect": "non-scaling-stroke"});
    p.__feicao = f;
    p.__codigo = codigo;
    gPol.append(p);
    return p;
  });
  const linha = (d, cor, larg, extra = {}) =>
    sv("path", {d, fill: "none", stroke: cor, "stroke-width": larg, "stroke-linejoin": "round", "vector-effect": "non-scaling-stroke", ...extra});
  if (municipios) gLinhas.append(linha(caminho(municipios), "#3d3d3d", 0.5, {"stroke-opacity": 0.45}));
  gLinhas.append(linha(caminho(contorno), "#3d3d3d", 1));
  const gSelecionado = sv("g");
  const realce = linha("", COR.azulNoite, 2.2, {display: "none"});
  gLinhas.append(gSelecionado, realce);

  // dica
  const caixaDica = el("div", "mapa-dica mapa-dica-larga");
  caixaDica.hidden = true;
  const aviso = el("div", "mapa-aviso", "Use Ctrl + rolagem do mouse para aproximar o mapa");
  let tempoAviso = null;
  const avisar = () => {
    aviso.classList.add("visivel");
    clearTimeout(tempoAviso);
    tempoAviso = setTimeout(() => aviso.classList.remove("visivel"), 1600);
  };
  let movendo = false;
  const esconder = () => {
    caixaDica.hidden = true;
    realce.setAttribute("display", "none");
  };
  function municipioEm(evento) {
    if (!municipios) return null;
    const lonlat = proj.invert(d3.zoomTransform(svg).invert(d3.pointer(evento, svg)));
    const m = municipios.features.find((f) => d3.geoContains(f, lonlat));
    return m ? m.properties.name : null;
  }
  function mostrar(evento, p) {
    if (!dica) return;
    const {titulo, linhas} = dica(p.__feicao, municipioEm(evento));
    caixaDica.replaceChildren(el("strong", null, titulo));
    for (const [rotulo, texto] of linhas) {
      const s = el("span", "linha-dica");
      s.append(el("em", null, `${rotulo}: `), document.createTextNode(texto));
      caixaDica.append(s);
    }
    realce.setAttribute("d", p.getAttribute("d"));
    realce.removeAttribute("display");
    caixaDica.hidden = false;
    const caixa = raiz.getBoundingClientRect();
    const x = evento.clientX - caixa.left, y = evento.clientY - caixa.top;
    const w = caixaDica.offsetWidth, h = caixaDica.offsetHeight;
    caixaDica.style.left = `${Math.max(4, Math.min(x + 16, caixa.width - w - 4))}px`;
    caixaDica.style.top = `${y - h - 14 >= 0 ? y - h - 14 : Math.min(y + 18, caixa.height - h - 4)}px`;
  }
  svg.addEventListener("pointermove", (e) => {
    if (movendo || e.pointerType === "touch") return;
    if (e.target.__feicao) mostrar(e, e.target);
    else esconder();
  });
  svg.addEventListener("pointerleave", esconder);
  svg.addEventListener("click", (e) => {
    if (e.target.__feicao) mostrar(e, e.target);
    else esconder();
  });

  // aproximação
  const zoom = d3.zoom()
    .scaleExtent([1, 14])
    .extent([[0, 0], [W, H]])
    .translateExtent([[0, 0], [W, H]])
    .filter((e) => {
      if (e.type === "wheel") {
        if (e.ctrlKey || e.metaKey) return true;
        avisar();
        return false;
      }
      if (e.type.startsWith("touch")) return e.touches.length > 1;
      return !e.button;
    })
    .on("start", () => {
      movendo = true;
      esconder();
    })
    .on("zoom", (e) => g.setAttribute("transform", e.transform))
    .on("end", () => {
      movendo = false;
    });
  d3.select(svg).call(zoom).on("dblclick.zoom", null);
  svg.style.touchAction = "pan-y";

  const controles = el("div", "mapa-zoom");
  const botaoZoom = (icone, titulo, acao) => {
    const b = el("button");
    b.type = "button";
    b.title = titulo;
    b.setAttribute("aria-label", titulo);
    b.innerHTML = ICONES[icone];
    b.addEventListener("click", acao);
    controles.append(b);
  };
  botaoZoom("mais", "Aproximar", () => d3.select(svg).transition().duration(250).call(zoom.scaleBy, 1.8));
  botaoZoom("menos", "Afastar", () => d3.select(svg).transition().duration(250).call(zoom.scaleBy, 1 / 1.8));
  botaoZoom("estado", "Ver o estado inteiro", () => d3.select(svg).transition().duration(500).call(zoom.transform, d3.zoomIdentity));

  raiz.append(svg, controles, caixaDica, aviso);

  // destaca uma classe (as demais ficam apagadas); null mostra todas
  raiz.destacar = (codigo) => {
    for (const p of caminhos) p.style.opacity = codigo == null || p.__codigo === codigo ? "" : "0.12";
  };
  // aproxima no município (feature) e o contorna em amarelo; null volta ao estado inteiro
  raiz.focar = (municipio) => {
    gSelecionado.replaceChildren();
    const s = d3.select(svg).transition().duration(650);
    if (!municipio) {
      s.call(zoom.transform, d3.zoomIdentity);
      return;
    }
    const [[a, b], [c, d]] = caminho.bounds(municipio);
    const k = Math.max(1, Math.min(14, 0.8 / Math.max((c - a) / W, (d - b) / H)));
    s.call(zoom.transform, d3.zoomIdentity.translate(W / 2, H / 2).scale(k).translate(-(a + c) / 2, -(b + d) / 2));
    const dm = caminho(municipio);
    gSelecionado.append(linha(dm, COR.grafite, 4.2), linha(dm, COR.amarelo, 2.4));
  };
  return raiz;
}

// Legenda com a área de cada classe; um clique destaca a classe no mapa.
// itens: [{codigo, nome, cor, contorno?, area, grupo}]; o grupo "outras" fica abaixo de um separador
export function legendaClasses(itens, {total, aoDestacar = () => {}, tituloGrupoOutras = "Outras áreas"} = {}) {
  const raiz = el("div", "legenda-classes");
  const faixa = el("div", "faixa-classes");
  faixa.setAttribute("aria-hidden", "true");
  for (const it of itens) {
    if (!(it.area > 0) || it.contorno) continue;
    const s = el("span");
    s.style.flexGrow = it.area;
    s.style.background = it.cor;
    faixa.append(s);
  }
  const tabela = el("table");
  const cab = el("thead");
  const tr0 = el("tr");
  tr0.append(el("th", null, "Classe"), el("th", "num", "Área (ha)"), el("th", "num", "%"));
  cab.append(tr0);
  const corpo = el("tbody");
  let ativo = null;
  const linhas = [];
  let separou = false;
  for (const it of itens) {
    if (it.grupo === "outras" && !separou) {
      const sep = el("tr", "separador");
      const td = el("td", null, tituloGrupoOutras);
      td.colSpan = 3;
      sep.append(td);
      corpo.append(sep);
      separou = true;
    }
    const tr = el("tr", "linha-classe");
    tr.tabIndex = 0;
    tr.setAttribute("role", "button");
    tr.setAttribute("aria-pressed", "false");
    const amostra = el("span", "amostra");
    amostra.style.background = it.cor;
    if (it.contorno) amostra.style.boxShadow = `inset 0 0 0 1px ${it.contorno}`;
    const tdNome = el("td");
    tdNome.append(amostra, document.createTextNode(it.nome));
    tr.append(tdNome, el("td", "num", nf0.format(it.area || 0)), el("td", "num", nf1.format((100 * (it.area || 0)) / total)));
    const alternar = () => {
      ativo = ativo === it.codigo ? null : it.codigo;
      for (const [l, c] of linhas) l.setAttribute("aria-pressed", String(c === ativo));
      aoDestacar(ativo);
    };
    tr.addEventListener("click", alternar);
    tr.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        alternar();
      }
    });
    corpo.append(tr);
    linhas.push([tr, it.codigo]);
  }
  const rodape = el("tfoot");
  const trT = el("tr");
  trT.append(el("td", null, "Total"), el("td", "num", nf0.format(total)), el("td", "num", "100"));
  rodape.append(trT);
  tabela.append(cab, corpo, rodape);
  raiz.append(faixa, tabela);
  return raiz;
}
