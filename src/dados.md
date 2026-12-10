---
title: Downloads e fontes
toc: false
---

```js
import {botao, baixarCSV} from "./components/util.js";
const REPO = "https://github.com/semadesc/painel-agro-ms/tree/main/data";
const SIGA_APROSOJA = [
  {nome: "Uso e ocupação do solo", fonte: "SIGA-MS (Aprosoja/MS)", recorte: "79 municípios, 1ª e 2ª safra, desde 2020/21", arq: FileAttachment("data/uso_solo.parquet"), pasta: "aprosoja"},
  {nome: "Produção de soja e milho por município", fonte: "SIGA-MS (Aprosoja/MS)", recorte: "79 municípios, soja 1ª safra e milho 2ª safra, desde 2013/14", arq: FileAttachment("data/siga_municipios.parquet"), pasta: "aprosoja"},
  {nome: "Produção de soja e milho, total do estado", fonte: "SIGA-MS (Aprosoja/MS)", recorte: "Estado, soja 1ª safra e milho 2ª safra, desde 2013/14", arq: FileAttachment("data/siga_estado.parquet"), pasta: "aprosoja"},
  {nome: "Preços: média das fontes", fonte: "Aprosoja/MS", recorte: "12 praças, diário, desde março de 2024", arq: FileAttachment("data/precos_medias.parquet"), pasta: "aprosoja"},
  {nome: "Preços: cotações por fonte", fonte: "Aprosoja/MS", recorte: "12 praças, diário, desde maio de 2026", arq: FileAttachment("data/precos_fontes.parquet"), pasta: "aprosoja"},
  {nome: "Custo de produção: composição", fonte: "Aprosoja/MS", recorte: "Estado, por safra e item de custo", arq: FileAttachment("data/custo_composicao.parquet"), pasta: "aprosoja"},
  {nome: "Custo de produção: total por safra", fonte: "Aprosoja/MS", recorte: "Estado, por safra, desde 2020/21", arq: FileAttachment("data/custo_total.parquet"), pasta: "aprosoja"},
  {nome: "Custo de produção: indicadores", fonte: "Aprosoja/MS", recorte: "Estado, safra em curso", arq: FileAttachment("data/custo_indicadores.parquet"), pasta: "aprosoja"}
];
const OUTRAS_FONTES = [
  {nome: "Lavouras temporárias e permanentes", fonte: "IBGE, PAM (SIDRA 5457)", recorte: "79 municípios, anual, desde 1974", arq: FileAttachment("data/pam.parquet"), pasta: "ibge/pam/lavouras"},
  {nome: "Efetivo dos rebanhos", fonte: "IBGE, PPM (SIDRA 3939)", recorte: "79 municípios, anual, desde 1974", arq: FileAttachment("data/ppm_rebanhos.parquet"), pasta: "ibge/ppm/rebanhos"},
  {nome: "Produção de origem animal", fonte: "IBGE, PPM (SIDRA 74)", recorte: "79 municípios, anual, desde 1974", arq: FileAttachment("data/ppm_origem_animal.parquet"), pasta: "ibge/ppm/producao_origem_animal"},
  {nome: "Área de florestas plantadas", fonte: "IBGE, PEVS (SIDRA 5930)", recorte: "79 municípios, anual, desde 2013", arq: FileAttachment("data/pevs_area.parquet"), pasta: "ibge/pevs/area_silvicultura"},
  {nome: "Produção da silvicultura", fonte: "IBGE, PEVS (SIDRA 291)", recorte: "79 municípios, anual, desde 1986", arq: FileAttachment("data/pevs_producao.parquet"), pasta: "ibge/pevs/producao_silvicultura"},
  {nome: "Estimativa mensal da safra", fonte: "IBGE, LSPA (SIDRA 6588)", recorte: "Estado, mensal, desde 2006", arq: FileAttachment("data/lspa.parquet"), pasta: "ibge/lspa/estimativa_safra"},
  {nome: "Grãos: série histórica", fonte: "CONAB", recorte: "Estado, por safra, desde 1976/77", arq: FileAttachment("data/conab_serie_historica_graos.parquet"), pasta: "conab"},
  {nome: "Grãos: levantamentos", fonte: "CONAB", recorte: "Estado, por levantamento mensal", arq: FileAttachment("data/conab_levantamento_graos.parquet"), pasta: "conab"},
  {nome: "Cana-de-açúcar: série histórica", fonte: "CONAB", recorte: "Estado, por safra", arq: FileAttachment("data/conab_serie_historica_cana.parquet"), pasta: "conab"},
  {nome: "Cana-de-açúcar: levantamentos", fonte: "CONAB", recorte: "Estado, por levantamento", arq: FileAttachment("data/conab_levantamento_cana.parquet"), pasta: "conab"},
  {nome: "Valor Bruto da Produção", fonte: "MAPA", recorte: "Estado, anual, últimos dez anos", arq: FileAttachment("data/vbp.parquet"), pasta: "mapa"}
];

async function csvCompleto(c) {
  const t = await c.arq.parquet();
  const linhas = t.toArray().map((r) => r.toJSON());
  const colunas = t.schema.fields.map((f) => ({campo: f.name, titulo: f.name}));
  baixarCSV(linhas, colunas, c.arq.name.replace(".parquet", ".csv"));
}
function quadro(lista) {
  return html`<div class="tabela"><div class="tabela-rolagem"><table>
    <thead><tr><th><button type="button" disabled>Conjunto</button></th><th><button type="button" disabled>Fonte</button></th><th><button type="button" disabled>Recorte</button></th><th><button type="button" disabled>Baixar</button></th></tr></thead>
    <tbody>${lista.map((c) => html`<tr>
      <td><strong>${c.nome}</strong></td><td>${c.fonte}</td><td>${c.recorte}</td>
      <td><div class="botoes" style="margin:0;flex-wrap:nowrap">${botao("CSV", () => csvCompleto(c))}<a class="botao" href="${c.arq.href}" download>Parquet</a><a class="botao" href="${REPO}/${c.pasta}" target="_blank" rel="noopener">Originais</a></div></td>
    </tr>`)}</tbody>
  </table></div></div>`;
}
```

<header class="pagina-topo">
  <span class="selo">Dados abertos</span>
  <h1>Downloads e fontes</h1>
  <p class="lead">Cada conjunto pode ser baixado completo. O CSV abre no Excel; o Parquet abre no Python, no R, no QGIS e no Power BI. Os arquivos originais da coleta ficam no repositório público do projeto.</p>
</header>

## SIGA-MS e Aprosoja/MS

${quadro(SIGA_APROSOJA)}

<h2 class="h2-azul">IBGE, CONAB e MAPA</h2>

${quadro(OUTRAS_FONTES)}

## Fontes

- **SIGA-MS e Aprosoja/MS**: [SIGA-WEB, uso e ocupação do solo](https://paineis.aprosojams.org.br/sigaweb/) (licença CC BY-NC 4.0) e painéis de [produtividade (SIGA-MS)](https://paineis.aprosojams.org.br/produtividade/), [preço diário](https://paineis.aprosojams.org.br/preco-diario/) e [custo de produção](https://paineis.aprosojams.org.br/custo-producao/).
- **IBGE**: [Sistema IBGE de Recuperação Automática (SIDRA)](https://sidra.ibge.gov.br/), API de agregados: PAM, PPM, PEVS e LSPA.
- **CONAB**: [Portal de Informações Agropecuárias](https://portaldeinformacoes.conab.gov.br/), arquivos de dados de safra de grãos e de cana-de-açúcar.
- **MAPA**: [Valor Bruto da Produção Agropecuária](https://www.gov.br/agricultura/pt-br/assuntos/politica-agricola/valor-bruto-da-producao-agropecuaria-vbp), planilha regional mensal, aba de Mato Grosso do Sul.
- **ZAE-MS**: Zoneamento Agroecológico do Estado de Mato Grosso do Sul, SEMADESC e Embrapa Solos: mapas do zoneamento agroecológico, de solos e de potencial de terras para irrigação.
- **Malha municipal**: IBGE.

## Como os dados são apresentados

- Os valores são mantidos como cada fonte publica, sem cálculo nem correção feitos pelo painel.
- No SIGA-MS, a safra mais recente pode ser estimativa e vem identificada como tal; ausência de registro indica dado não publicado pela fonte.
- O milho com produção e produtividade no SIGA-MS é o de 2ª safra (safrinha). O uso e ocupação do solo traz a área das culturas e dos demais usos na 1ª safra (verão) e na 2ª safra (inverno).
- Na página de uso do solo, a área do estado de cada cultura ou uso é a soma das áreas dos municípios.
- Nas tabelas do IBGE, "X" indica valor sob sigilo; células vazias e zeros não são armazenados, e a ausência de registro equivale a zero.
- Preços e custos da Aprosoja/MS ficam acumulados no painel: valores antigos continuam disponíveis mesmo que saiam do painel de origem.
- O VBP do MAPA é substituído a cada nova planilha, porque o MAPA revisa todos os anos a cada divulgação.
- Valores monetários estão na moeda corrente de cada ano, exceto o VBP corrigido pelo IGP-DI, indicado na página.
- A coleta é automática: produção e uso do solo toda segunda-feira; preços e custo de produção, diariamente. O código está no [repositório do projeto](https://github.com/semadesc/painel-agro-ms).
