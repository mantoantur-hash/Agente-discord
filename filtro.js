/**
 * filtro.js — Motor de filtro de palavras anti-burla (versão JavaScript)
 * =========================================================================
 * Funciona tanto no Node.js (backend) quanto direto no navegador (frontend),
 * sem depender de nenhuma biblioteca externa.
 *
 * Mesma lógica anti-burla do bot Python:
 *   1) remove acentos
 *   2) minúsculo
 *   3) leetspeak (@ -> a, 0 -> o, etc.)
 *   4) remove separadores (_, ., espaços, -)
 *   5) colapsa letras repetidas
 *
 * EDITE AQUI suas palavras banidas e domínios permitidos:
 */

const BANNED_WORDS = [
  "porra", "caralho", "merda", "buceta", "puta", "viado", "corno",
  "arrombado", "desgracado", "fdp", "vsf", "vtnc", "cuzao", "tnc",
  "piranha", "otario", "idiota", "imbecil", "retardado",
  // ---- slots vazios extras (preencha como quiser) ----
  "", "", "", "", "", "", "", "", "", "", "",
];

const WORD_WHITELIST = [
  "", "", "", "", "",
];

const LEETSPEAK_MAP = {
  "0": "o", "1": "i", "!": "i", "3": "e", "4": "a", "@": "a",
  "5": "s", "$": "s", "7": "t", "+": "t", "8": "b", "9": "g", "|": "l", "ç": "c",
};

function removerAcentos(texto) {
  return texto.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
}

function aplicarLeetspeak(texto) {
  let resultado = texto;
  for (const [original, substituto] of Object.entries(LEETSPEAK_MAP)) {
    resultado = resultado.split(original).join(substituto);
  }
  return resultado;
}

function colapsarRepeticoes(texto) {
  return texto.replace(/(.)\1+/g, "$1");
}

function normalizar(texto) {
  if (!texto) return "";
  let t = texto.toLowerCase();
  t = removerAcentos(t);
  t = aplicarLeetspeak(t);
  return t;
}

function normalizarCompacto(texto) {
  let t = normalizar(texto);
  t = t.replace(/[^a-z0-9]/g, "");
  t = colapsarRepeticoes(t);
  return t;
}

/**
 * Verifica se o texto contém alguma palavra proibida.
 * Retorna { bloqueado: boolean, palavra: string|null }
 */
function contemPalavraProibida(texto, palavrasBanidas = BANNED_WORDS, whitelist = WORD_WHITELIST) {
  try {
    if (!texto || !texto.trim()) {
      return { bloqueado: false, palavra: null };
    }

    const textoNormal = normalizar(texto);
    const textoCompacto = normalizarCompacto(texto);

    for (const permitido of whitelist) {
      const p = (permitido || "").trim();
      if (p && textoNormal.includes(normalizar(p))) {
        return { bloqueado: false, palavra: null };
      }
    }

    for (const palavraOriginal of palavrasBanidas) {
      const palavra = (palavraOriginal || "").trim();
      if (!palavra) continue; // ignora slots vazios

      const palavraNormal = normalizar(palavra);
      const palavraCompacta = normalizarCompacto(palavra);

      const regexLimite = new RegExp(`\\b${palavraNormal.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}\\b`);
      if (regexLimite.test(textoNormal)) {
        return { bloqueado: true, palavra };
      }

      if (palavraCompacta.length >= 4 && textoCompacto.includes(palavraCompacta)) {
        return { bloqueado: true, palavra };
      }
    }

    return { bloqueado: false, palavra: null };
  } catch (erro) {
    // nunca deixa o filtro quebrar a aplicação — em caso de erro, não bloqueia
    console.error("Erro no filtro de palavras:", erro);
    return { bloqueado: false, palavra: null, erro: true };
  }
}

// Suporte tanto a Node.js (require) quanto a uso direto no navegador (<script>)
if (typeof module !== "undefined" && module.exports) {
  module.exports = { contemPalavraProibida, normalizar, normalizarCompacto, BANNED_WORDS, WORD_WHITELIST };
}
