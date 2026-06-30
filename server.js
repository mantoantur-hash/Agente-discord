/**
 * server.js — Exemplo de API Express usando o filtro de palavras
 * ==================================================================
 * Use isso como middleware/rota no backend do seu site para verificar
 * comentários, mensagens de chat, campos de formulário, etc. antes de
 * salvar ou exibir.
 *
 * Como rodar:
 *   npm install
 *   node server.js
 *   # API em http://localhost:3000
 *
 * Como usar (do frontend):
 *   POST /verificar  { "texto": "sua mensagem aqui" }
 *   Resposta: { "bloqueado": true/false, "motivo": "..." }
 */

const express = require("express");
const { contemPalavraProibida } = require("./filtro.js");

const app = express();
app.use(express.json());

// --------------------------------------------------------------
// ANTI-SPAM simples por IP (em memória — pra produção de alto
// tráfego, troque por Redis; aqui já evita travar em uso normal)
// --------------------------------------------------------------
const FLOOD_MAX_MSG = 8;
const FLOOD_INTERVAL_MS = 10_000;
const floodTracker = new Map(); // ip -> array de timestamps

function verificarFlood(ip) {
  const agora = Date.now();
  const historico = (floodTracker.get(ip) || []).filter(
    (t) => agora - t < FLOOD_INTERVAL_MS
  );
  historico.push(agora);
  floodTracker.set(ip, historico);
  return historico.length > FLOOD_MAX_MSG;
}

app.post("/verificar", (req, res) => {
  try {
    const texto = (req.body && req.body.texto) || "";
    const ip = req.ip || "desconhecido";

    if (verificarFlood(ip)) {
      return res.json({ bloqueado: true, motivo: "flood" });
    }

    const resultado = contemPalavraProibida(texto);
    if (resultado.bloqueado) {
      return res.json({ bloqueado: true, motivo: "palavra_proibida" });
    }

    return res.json({ bloqueado: false });
  } catch (erro) {
    console.error("Erro na rota /verificar:", erro);
    // nunca derruba o servidor — em erro inesperado, não bloqueia à toa
    return res.json({ bloqueado: false, erro: "falha_interna_ignorada" });
  }
});

// rede de segurança extra: captura qualquer erro não tratado
app.use((err, req, res, next) => {
  console.error("Erro não tratado:", err);
  res.status(500).json({ erro: "erro_interno" });
});

const PORTA = process.env.PORT || 3000;
app.listen(PORTA, () => console.log(`Servidor rodando em http://localhost:${PORTA}`));
