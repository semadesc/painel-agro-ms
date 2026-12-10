// Mapa de MS desenhado em blocos de imagem (XYZ, Web Mercator), para mapas muito detalhados, como o
// zoneamento agroecológico com as APPs. Os blocos são gerados a partir do arquivo original (ferramentas/zae).
// Mesmos controles do mapa por classes: botões, arraste, dois dedos ou Ctrl + rolagem; dica com a classe
// lida da cor do ponto; destaque de uma classe; foco em um município.
import * as d3 from "npm:d3";

const NS = "http://www.w3.org/2000/svg";
const COR = {azulNoite: "#14387f", grafite: "#1d1d1b", amarelo: "#ffd500"};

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
const rgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));

// url: modelo do endereço dos blocos, com {z}, {x} e {y}; blocos: lista "z/x/y" dos blocos existentes
// classes: [{codigo, nome, cor}] na ordem da legenda; dica(classe, municipio) devolve {titulo, linhas}
export function mapaBlocos({url, blocos, zMin, zMax, municipios, largura = 800, classes, dica, descricao = "Mapa de Mato Grosso do Sul"}) {
  const existe = new Set(blocos);
  const W = Math.max(280, Math.round(largura));
  const mundo = d3.geoMercator().scale(256 / (2 * Math.PI)).translate([128, 128]); // pixels no nível 0
  const caminho = d3.geoPath(mundo);
  const [[bx0, by0], [bx1, by1]] = caminho.bounds(municipios);
  const k0 = (W - 16) / (bx1 - bx0);
  const H = Math.ceil((by1 - by0) * k0) + 16;
  const inicial = d3.zoomIdentity.translate(8 - bx0 * k0, 8 - by0 * k0).scale(k0);
  let t = inicial;

  const raiz = el("figure", "mapa mapa-classes mapa-blocos");
  const palco = el("div", "mapa-palco");
  palco.style.position = "relative";
  palco.style.width = `${W}px`;
  palco.style.height = `${H}px`;
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  const tela = el("canvas");
  tela.width = Math.round(W * dpr);
  tela.height = Math.round(H * dpr);
  Object.assign(tela.style, {position: "absolute", inset: "0", width: `${W}px`, height: `${H}px`});
  tela.setAttribute("role", "img");
  tela.setAttribute("aria-label", descricao);
  const ctx = tela.getContext("2d");
  const base = document.createElement("canvas"); // cópia sem destaque, para ler a cor de cada ponto
  base.width = tela.width;
  base.height = tela.height;
  const bctx = base.getContext("2d", {willReadFrequently: true});
  const svg = sv("svg", {viewBox: `0 0 ${W} ${H}`, width: W, height: H});
  Object.assign(svg.style, {position: "absolute", inset: "0", pointerEvents: "none"});
  const g = sv("g");
  const linha = (d, cor, larg, extra = {}) =>
    sv("path", {d, fill: "none", stroke: cor, "stroke-width": larg, "stroke-linejoin": "round", "vector-effect": "non-scaling-stroke", ...extra});
  g.append(linha(caminho(municipios), "#3d3d3d", 0.5, {"stroke-opacity": 0.5}));
  const gSelecionado = sv("g");
  g.append(gSelecionado);
  svg.append(g);
  palco.append(tela, svg);

  // blocos
  const cache = new Map();
  let pedido = 0;
  const redesenhar = () => {
    if (!pedido) pedido = requestAnimationFrame(() => {
      pedido = 0;
      desenhar();
    });
  };
  function imagem(chave) {
    let img = cache.get(chave);
    if (!img) {
      img = new Image();
      img.decoding = "async";
      img.onload = redesenhar;
      img.src = url.replace("{z}", chave.split("/")[0]).replace("{x}", chave.split("/")[1]).replace("{y}", chave.split("/")[2]);
      cache.set(chave, img);
    }
    return img;
  }
  function desenharNivel(z, pedir) {
    const n = 2 ** z, tam = (t.k * 256) / n;
    const x0 = Math.max(0, Math.floor(-t.x / tam)), x1 = Math.min(n - 1, Math.floor((W - t.x) / tam));
    const y0 = Math.max(0, Math.floor(-t.y / tam)), y1 = Math.min(n - 1, Math.floor((H - t.y) / tam));
    for (let x = x0; x <= x1; x++) {
      for (let y = y0; y <= y1; y++) {
        const chave = `${z}/${x}/${y}`;
        if (!existe.has(chave)) continue;
        const img = pedir ? imagem(chave) : cache.get(chave);
        if (!img || !img.complete || !img.naturalWidth) continue;
        const l = Math.round(t.x + x * tam), r = Math.round(t.x + (x + 1) * tam);
        const c = Math.round(t.y + y * tam), b = Math.round(t.y + (y + 1) * tam);
        bctx.drawImage(img, l, c, r - l, b - c);
      }
    }
  }
  let destaque = null;
  const paleta = classes.map((c) => ({codigo: c.codigo, cor: rgb(c.cor)}));
  const memoria = new Map();
  const memoriaDestaque = new Map();
  function classeDaCor(r, gg, b) {
    const chave = (r << 16) | (gg << 8) | b;
    let c = memoria.get(chave);
    if (c === undefined) {
      let melhor = Infinity;
      for (const p of paleta) {
        const d = (p.cor[0] - r) ** 2 + (p.cor[1] - gg) ** 2 + (p.cor[2] - b) ** 2;
        if (d < melhor) {
          melhor = d;
          c = p.codigo;
        }
      }
      memoria.set(chave, c);
    }
    return c;
  }
  function desenhar() {
    const z = Math.max(zMin, Math.min(zMax, Math.round(Math.log2(t.k) + 0.25)));
    bctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    bctx.clearRect(0, 0, W, H);
    bctx.imageSmoothingQuality = "medium";
    for (let zz = zMin; zz <= z; zz++) desenharNivel(zz, zz === z || zz === zMin);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, tela.width, tela.height);
    if (destaque == null || movendo) {
      ctx.drawImage(base, 0, 0);
      return;
    }
    // a classe destacada fica com a cor cheia, inclusive nos pontos em que aparece misturada (como as APPs
    // vistas de longe, mais finas que um ponto da tela); as demais ficam apagadas
    const alvo = paleta.find((c) => c.codigo === destaque).cor;
    const dados = bctx.getImageData(0, 0, base.width, base.height);
    const p = dados.data;
    for (let i = 0; i < p.length; i += 4) {
      if (p[i + 3] < 128) continue;
      const r = p[i], gg = p[i + 1], b = p[i + 2], chave = (r << 16) | (gg << 8) | b;
      let manter = memoriaDestaque.get(chave);
      if (manter === undefined) {
        // mede quanto da cor destacada há no ponto: projeta a cor do ponto na reta entre a cor de fundo
        // mais próxima e a cor destacada; mantém o ponto se a mistura tiver ao menos 10% da cor destacada
        let fundo = null, perto = Infinity;
        for (const c of paleta) {
          if (c.codigo === destaque) continue;
          const d = (c.cor[0] - r) ** 2 + (c.cor[1] - gg) ** 2 + (c.cor[2] - b) ** 2;
          if (d < perto) {
            perto = d;
            fundo = c.cor;
          }
        }
        const v = [alvo[0] - fundo[0], alvo[1] - fundo[1], alvo[2] - fundo[2]];
        const n2 = v[0] ** 2 + v[1] ** 2 + v[2] ** 2 || 1;
        const f = ((r - fundo[0]) * v[0] + (gg - fundo[1]) * v[1] + (b - fundo[2]) * v[2]) / n2;
        const resto = (r - fundo[0] - f * v[0]) ** 2 + (gg - fundo[1] - f * v[1]) ** 2 + (b - fundo[2] - f * v[2]) ** 2;
        manter = f > 0.1 && resto < 0.12 * n2;
        memoriaDestaque.set(chave, manter);
      }
      if (manter) {
        p[i] = alvo[0];
        p[i + 1] = alvo[1];
        p[i + 2] = alvo[2];
      } else {
        p[i] = r * 0.12 + 224;
        p[i + 1] = gg * 0.12 + 224;
        p[i + 2] = b * 0.12 + 224;
      }
    }
    ctx.putImageData(dados, 0, 0);
  }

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
  const esconder = () => (caixaDica.hidden = true);
  function mostrar(evento) {
    const caixa = palco.getBoundingClientRect();
    const mx = ((evento.clientX - caixa.left) / caixa.width) * W, my = ((evento.clientY - caixa.top) / caixa.height) * H;
    const [r, gg, b, a] = bctx.getImageData(Math.floor(mx * dpr), Math.floor(my * dpr), 1, 1).data;
    if (a < 128) return esconder();
    const lonlat = mundo.invert(t.invert([mx, my]));
    const m = municipios.features.find((f) => d3.geoContains(f, lonlat));
    const {titulo, linhas} = dica(classeDaCor(r, gg, b), m ? m.properties.name : null);
    caixaDica.replaceChildren(el("strong", null, titulo));
    for (const [rotulo, texto] of linhas) {
      const s = el("span", "linha-dica");
      s.append(el("em", null, `${rotulo}: `), document.createTextNode(texto));
      caixaDica.append(s);
    }
    caixaDica.hidden = false;
    const fora = raiz.getBoundingClientRect();
    const x = evento.clientX - fora.left, y = evento.clientY - fora.top;
    const w = caixaDica.offsetWidth, h = caixaDica.offsetHeight;
    caixaDica.style.left = `${Math.max(4, Math.min(x + 16, fora.width - w - 4))}px`;
    caixaDica.style.top = `${y - h - 14 >= 0 ? y - h - 14 : Math.min(y + 18, fora.height - h - 4)}px`;
  }
  palco.addEventListener("pointermove", (e) => {
    if (movendo || e.pointerType === "touch") return;
    mostrar(e);
  });
  palco.addEventListener("pointerleave", esconder);
  palco.addEventListener("click", mostrar);

  // aproximação
  const zoom = d3.zoom()
    .scaleExtent([k0, 2 ** (zMax + 0.6)])
    .extent([[0, 0], [W, H]])
    .translateExtent([[bx0 - 8 / k0, by0 - 8 / k0], [bx1 + 8 / k0, by1 + 8 / k0]])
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
    .on("zoom", (e) => {
      t = e.transform;
      g.setAttribute("transform", t);
      redesenhar();
    })
    .on("end", () => {
      movendo = false;
      redesenhar();
    });
  d3.select(palco).call(zoom).call(zoom.transform, inicial).on("dblclick.zoom", null);
  palco.style.touchAction = "pan-y";
  palco.style.cursor = "grab";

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
  botaoZoom("mais", "Aproximar", () => d3.select(palco).transition().duration(250).call(zoom.scaleBy, 1.8));
  botaoZoom("menos", "Afastar", () => d3.select(palco).transition().duration(250).call(zoom.scaleBy, 1 / 1.8));
  botaoZoom("estado", "Ver o estado inteiro", () => d3.select(palco).transition().duration(500).call(zoom.transform, inicial));
  raiz.append(palco, controles, caixaDica, aviso);

  raiz.destacar = (codigo) => {
    destaque = codigo;
    memoriaDestaque.clear();
    redesenhar();
  };
  raiz.focar = (municipio) => {
    gSelecionado.replaceChildren();
    const s = d3.select(palco).transition().duration(650);
    if (!municipio) {
      s.call(zoom.transform, inicial);
      return;
    }
    const [[a, b], [c, d]] = caminho.bounds(municipio);
    const k = Math.max(k0, Math.min(2 ** (zMax + 0.6), 0.8 / Math.max((c - a) / W, (d - b) / H)));
    s.call(zoom.transform, d3.zoomIdentity.translate(W / 2, H / 2).scale(k).translate(-(a + c) / 2, -(b + d) / 2));
    const dm = caminho(municipio);
    gSelecionado.append(linha(dm, COR.grafite, 4.2), linha(dm, COR.amarelo, 2.4));
  };
  desenhar();
  return raiz;
}
