# ZoomChatHelper

Complemento para o leitor de telas [NVDA](https://www.nvaccess.org/) que melhora a acessibilidade e a produtividade no chat do Zoom Workplace (fora de reuniões).

Requer NVDA 2026.1 ou mais novo e o Zoom Workplace com a interface em português do Brasil. Funciona tanto no modo normal do NVDA quanto quando o NVDA lê o Zoom pelo UIA (por exemplo, com o Zoom aberto como administrador).

## O que ele faz

- Comandos para responder, citar, encaminhar, copiar o texto ou o link de uma mensagem e marcar mensagens como lidas ou não lidas.
- Anexar arquivos e baixar anexos, inclusive vários de uma vez.
- Ouvir mensagens de áudio com Enter e gravar mensagens de voz.
- Navegar por página, por dia, até a primeira não lida e pelas respostas de uma thread.
- Ler maiúsculas e pontuação nas caixas de texto do chat.

A lista completa de comandos fica na ajuda do complemento (NVDA+Shift+H dentro do Zoom) e em [addon/doc/pt_BR/readme.html](addon/doc/pt_BR/readme.html).

## Instalação

Baixe o arquivo `.nvda-addon` da [página de versões](https://github.com/filipebmoraes/ZoomChatHelper/releases), abra-o com o NVDA ligado, confirme e reinicie o NVDA.

## Gerar o pacote

```
python build.py
```

## Observação

O complemento usa o arquivo `msedgewebview2.py` (o mesmo nome do módulo do NVDA para o WebView2), mas só age no Zoom: outros aplicativos que usam o WebView2 continuam com o tratamento normal. Pode entrar em conflito com outro complemento que use o mesmo nome de arquivo.

## Licença

GNU General Public License, versão 2. Veja [LICENSE](LICENSE).

---

## English

NVDA add-on that improves accessibility and productivity in the Zoom Workplace chat (outside meetings): reply, quote, forward, copy message text or link, mark as unread, attach and download files (one or all), play voice messages with Enter, record voice messages, and navigate by page, day, unread and thread replies. It works in NVDA's normal mode and when NVDA reads Zoom through UIA.

Requires NVDA 2026.1 or later and Zoom Workplace with the Brazilian Portuguese interface. The add-on's messages and documentation are in Portuguese.

License: GPL v2.
