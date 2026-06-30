# 🛡️ Filtro de Moderação para Sites

Mesmo motor anti-burla do bot do Discord, mas pronto pra usar em qualquer
site: formulários de comentário, chat em tempo real, campos de cadastro, etc.
Vem em duas versões — escolha a que combina com seu backend.

## Versão Python (Flask)

```bash
pip install -r requirements.txt
python app.py
# API em http://localhost:5000
```

Chame assim do seu frontend:
```js
fetch("http://localhost:5000/verificar", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ texto: "mensagem do usuário" }),
})
  .then((r) => r.json())
  .then((resultado) => {
    if (resultado.bloqueado) {
      alert("Mensagem não permitida.");
    }
  });
```

## Versão Node.js (Express)

```bash
npm install
node server.js
# API em http://localhost:3000
```

Mesma chamada de fetch acima, só troca a porta para `3000`.

## Versão só-JavaScript (sem backend, direto no navegador)

Se seu site não tem backend (ex: página estática), pode usar `filtro.js`
direto no HTML:

```html
<script src="filtro.js"></script>
<script>
  const resultado = contemPalavraProibida(document.getElementById("comentario").value);
  if (resultado.bloqueado) {
    alert("Mensagem não permitida!");
  }
</script>
```

⚠️ **Atenção:** filtro no navegador é fácil de burlar editando o código no
DevTools. Pra moderação de verdade, sempre valide também no backend (use a
versão Flask ou Express acima como camada principal).

## ⚙️ Editar palavras banidas

- Versão Python: edite `config.py`
- Versão JS: edite as listas `BANNED_WORDS` e `WORD_WHITELIST` no topo de `filtro.js`

Ambas têm slots vazios (`""`) prontos pra você preencher, e ambas ignoram
slots em branco automaticamente.

## 🧱 Por que não trava

Toda chamada ao filtro está dentro de um `try/except` (Python) ou
`try/catch` (JS), e as rotas da API capturam qualquer erro inesperado sem
derrubar o servidor. Em caso de falha interna, a resposta padrão é "não
bloqueado" — ou seja, um bug no filtro nunca impede um usuário legítimo de
postar.

## 📁 Estrutura

```
site_moderation/
├── filtro_palavras.py   # motor Python (igual ao usado no bot Discord)
├── filtro.js             # motor JavaScript (Node ou navegador)
├── config.py             # palavras banidas (versão Python)
├── app.py                # exemplo de API Flask
├── server.js              # exemplo de API Express
├── package.json
├── requirements.txt
└── README.md
```
