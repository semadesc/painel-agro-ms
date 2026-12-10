// Classes oficiais do mapa de Potencial de Terras para Irrigação (ZAE-MS) e fase de relevo, em códigos curtos
module.exports = {
  // 1 Muito alto, 2 Alto, 3 Médio, 4 Médio⁻, 5 Baixo, 6 Muito baixo, 7 Sem aptidão
  POT: {"Muito Alto": 1, "Alto": 2, "Médio": 3, "Baixo": 5, "Muito Baixo": 6, "Inapta": 7},
  REL: {"PLANO": 1, "PLANO E SUAVE ONDULADO": 2, "SUAVE ONDULADO": 3, "ONDULADO": 4, "FORTE ONDULADO": 5},
  // Médio⁻: classe 4 = 60% e classe 3 = 40%, com predomínio de textura arenosa
  medioMenos: (pot, ct, textura) => pot === "Médio" && ct === "4+3" && /^arenosa/i.test(String(textura || "").trim())
};
