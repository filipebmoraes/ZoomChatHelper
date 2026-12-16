# -*- coding: UTF-8 -*-
# App module do NVDA para o Zoom Workplace - Chat (fora de reunião)
# Uso pessoal - instalado como .nvda-addon (ver ZoomChatHelper).
#
# IMPORTANTE (2026-08-26): este arquivo precisa se chamar
# "msedgewebview2.py", NÃO "zoom.py". Confirmado em log (NVDA+F1 tanto
# na caixa de composição quanto num item da lista de mensagens): o
# chat inteiro do Zoom Workplace agora roda dentro de um processo cujo
# executável é "msedgewebview2.exe" (o runtime Microsoft Edge WebView2
# embutido no cliente Zoom), não "Zoom.exe". O NVDA carrega um
# appModule pelo nome do executável do processo em foco - com o
# arquivo chamado "zoom.py" ele só seria carregado para um processo
# literalmente chamado "Zoom.exe", que não é onde o chat vive mais.
# Como "msedgewebview2" é o nome de um host genérico usado por outras
# aplicações também (Windows Terminal, Office etc.), TODO o
# comportamento deste appModule é condicionado a checar se a janela em
# primeiro plano é mesmo o Zoom Workplace - ver _isZoomWorkplaceWindow()
# e seu uso em getScript()/chooseNVDAObjectOverlayClasses() na classe
# AppModule mais abaixo.

"""Comandos extras para o módulo de Chat do Zoom Workplace.

Este appModule usa o AppModule padrão do NVDA como base (não o
appModule interno do NVDA para "zoom", que trata alertas de reunião e
não se aplica ao processo msedgewebview2.exe onde o chat roda - ver
comentário acima), e adiciona atalhos próprios para tarefas do chat
externo (fora de uma reunião): responder mensagem, focar a lista de
mensagens, anexar arquivo e abrir um anexo recebido.

IMPORTANTE - status atual: os nomes dos controles (botão Responder,
botão Anexar, controle do anexo) foram definidos por heurística
(procura por palavras-chave no nome do controle), pois não foi
possível inspecionar a árvore de acessibilidade real do Zoom Workplace
durante o desenvolvimento. Use o comando de depuração (NVDA+Shift+I)
para gerar, no log do NVDA (consultável com NVDA+F1), a lista de
controles próximos ao foco atual e ajustar as listas de palavras-chave
abaixo caso algum comando não funcione.

Teclas atuais:
- NVDA+Shift+R: responder à mensagem focada
- Ctrl+Shift+U (sem NVDA): focar a última mensagem LIDA da conversa
  atual (ou a lista, se não houver mensagens não lidas, ou se o foco já
  estiver numa caixa de texto editável) - "toma" o atalho nativo do
  Zoom, que na prática não fazia nada
- NVDA+Shift+N: ir para as mensagens não lidas (Alt+N nativo)
- NVDA+Shift+A: anexar arquivo (botão Mais > Anexar arquivo)
- NVDA+Control+Shift+V: ativar a gravação de mensagem de voz (botão
  Mais > Record voice > Iniciar gravação) - três modificadores pelo
  mesmo motivo do NVDA+Control+Shift+O (NVDA+Shift+V já era usado por
  outro addon global instalado)
- NVDA+Control+Shift+O: baixar o anexo da mensagem focada
- NVDA+Shift+E: ler as reações (emojis) da mensagem focada
- NVDA+Shift+C: copiar o texto da mensagem focada para a área de
  transferência (via "Mais opções" > "Copiar" da própria mensagem)
- NVDA+Shift+Q: citar a mensagem focada ao compor uma resposta (via
  "Mais opções" > "Citar")
- NVDA+Shift+U: marcar/desmarcar a mensagem focada como não lida (via
  "Mais opções")
- NVDA+Shift+L: copiar o link da mensagem focada (via "Mais opções" >
  "Copiar link da mensagem")
- NVDA+Shift+F: encaminhar a mensagem focada (abre o diálogo do Zoom)
- NVDA+Shift+M: expandir e ler uma mensagem encaminhada focada
- Seta direita: expandir as respostas da mensagem focada
- Seta esquerda: recolher as respostas da mensagem focada, ou da
  mensagem-pai se o foco estiver dentro de uma resposta
- Ctrl+Shift+F (sem NVDA): abrir a lista de arquivos/anexos da
  conversa atual - só na lista de mensagens (Ctrl+NVDA+F já é usado
  pelo NVDA para localizar, no modo de navegação)
- NVDA+Shift+I: depuração (registra no log os controles perto do foco)
- NVDA+Shift+H: mostra a ajuda com todos os comandos (HELP_TEXT)
- (automático, sem tecla própria) ao navegar por seta na lista de
  mensagens, se a mensagem tiver anexo, o NVDA anuncia "Anexo" antes de
  ler o conteúdo da mensagem (ver _MessageListItem/_hasAttachmentHeuristic
  - detecta via o marcador "📎" que o Zoom já inclui no nome da própria
  mensagem, confirmado em log; sem esse marcador, cai para uma busca de
  melhor esforço que pode não achar anexos ainda não "abertos"). NÃO há
  um aviso equivalente de "mensagem não lida" para toda
  navegação por seta: não existe, nesta árvore de acessibilidade, uma
  forma barata e confiável de saber isso por mensagem individual sem
  reintroduzir o travamento já corrigido no Ctrl+Shift+U - o aviso de
  não lidas fica só no Ctrl+Shift+U acima, onde é confiável.

As teclas Seta direita/esquerda, Ctrl+Shift+U e Ctrl+Shift+F só têm
efeito próprio quando o foco está exatamente no item/lista de
mensagens (não em caixas de texto, diálogos, botões internos etc.) -
em qualquer outro contexto o Zoom recebe a tecla normalmente.

NVDA+Shift+O e NVDA+O já estavam em uso por outros complementos
instalados (addons de jogo de cartas: "Foldar" e "Shift+p automático")
- plugins globais são resolvidos antes dos appModules, então qualquer
combinação já usada por outro addon global sempre vence. Por isso
"baixar anexo" usa três modificadores (NVDA+Control+Shift+O).

Pelo mesmo motivo, "ativar gravação de voz" (NVDA+Shift+V, ver
RECORD_VOICE_KEYWORDS/START_RECORDING_KEYWORDS abaixo) também precisou
virar NVDA+Control+Shift+V: confirmado em log (2026-09-02) que
NVDA+Shift+V já era consumido por outro addon global instalado antes
mesmo de chegar neste appModule - dois toques da combinação produziram
só um bipe (tons diferentes em cada toque, sinal de algum "modo" de
outro addon sendo alternado) e nenhuma fala/log deste arquivo, e o
foco nunca se moveu - ou seja, nosso script_startVoiceRecording nunca
chegou a rodar.

Estrutura real descoberta em 2026-08-22 (inspecionando o Zoom
Workplace pt-BR em uma conversa aberta):
- A lista de mensagens tem role=LIST e nome "Histórico de mensagens
  do chat". Focá-la com .setFocus() é mais confiável do que o atalho
  nativo Ctrl+Shift+U do Zoom, que na prática não moveu o foco.
- O botão "Responder" existe como descendente do item de mensagem
  (role LISTITEM/DATAITEM) e pode ser encontrado e ativado
  diretamente - confirmado funcionando.
- O botão "Anexar arquivo" só aparece na árvore de acessibilidade
  DEPOIS de ativar o botão "Mais" da "Barra de ferramentas de criação
  de mensagens" (isso abre um painel "Ações de composição" com Anexar
  arquivo, Record voice, Gravar vídeo, Código, Auto translate). Por
  isso o comando de anexar é em duas etapas: ativa "Mais", espera o
  painel abrir, depois procura e ativa "Anexar arquivo".
- O botão "Baixar <arquivo>" de um anexo só existe na árvore de
  acessibilidade se a mensagem já estiver com o anexo renderizado -
  em mensagens recolhidas pode ser necessário dar Tab para dentro da
  mensagem primeiro. Por isso essa busca NÃO se afasta da mensagem
  atual (ao contrário do "Mais"): uma busca "em anel" mais ampla já
  causou um falso positivo, ativando o painel "Zoom AI Companion" em
  vez do anexo.
- As respostas de uma thread, quando expandidas, aparecem como itens
  "irmãos" da mensagem original na mesma lista, mas a numeração "N de
  M" que o NVDA anuncia muda ao expandir/recolher (o M muda). A
  navegação por objeto (parent/children OU previous/next) não é
  confiável nesta árvore IA2 - o próprio NVDA registra no log "Base
  implementation used. Relies on child.next which is error prone" para
  este app - e nunca achou de fato a mensagem-pai a partir de uma
  resposta real. Por isso recolher uma thread a partir de uma resposta
  simula Seta para cima nativa (que o Zoom sempre navega corretamente)
  até achar a mensagem com a thread expandida, em vez de tentar
  navegar pela árvore de acessibilidade.
- Essa mesma lentidão/imprecisão de .children nesta árvore IA2 também
  deixava Ctrl+Shift+U e outros comandos baseados em busca "em anel"
  lentos (vários segundos). A busca agora tenta primeiro só subir
  pelos ancestrais (sem olhar irmãos, bem mais rápido) antes de cair
  na busca completa mais lenta.
- Confirmado no log: a partir de dentro da caixa de resposta/edição, o
  Ctrl+Shift+U travava ~6-7s (buscando pela lista) e mesmo assim não
  achava - a caixa de edição parece ficar num ramo da árvore de onde
  subir por ancestrais (mesmo bem mais fundo) não alcança a lista.
  Corrigido em duas partes: profundidade da subida por ancestrais bem
  maior (ainda barata, sem olhar irmãos) e, só se isso falhar, uma
  busca única a partir da janela inteira do Zoom (mais lenta, mas só
  roda como último recurso e o nome+papel exigidos tornam um falso
  positivo bem improvável).
- Confirmado no log: simular Alt+N (usado por Ctrl+Shift+U e
  NVDA+Shift+N para pular para não lidas) a partir de dentro de uma
  caixa de texto editável (mensagem nova/resposta/edição) NÃO aciona o
  atalho do Zoom - o Zoom parece ignorar esse atalho de propósito
  enquanto o usuário está digitando, então o Alt+N simulado cai no
  comportamento padrão do Chromium/teclado, que no layout
  Português-Brasil insere o caractere "Ñ" no campo em vez de mudar o
  foco. Corrigido checando _isEditableTextField(foco atual) ANTES de
  simular Alt+N nesses dois comandos: se o foco já estiver numa caixa
  de texto, nem tenta - cai direto no comportamento seguro (focar a
  lista, no caso do Ctrl+Shift+U) ou avisa que não é possível (no caso
  do NVDA+Shift+N).
- O botão de expandir/recolher respostas tem nome dinâmico ("N
  respostas" / "Recolher respostas") mas mantém os estados
  controlTypes.State.COLLAPSED/EXPANDED, que são usados para decidir
  se a Seta direita/esquerda deve agir ou deixar o Zoom tratar a tecla.
- Botões de reação (curtidas/emojis) têm nome curto com emoji+número
  (ex: "👍🏽 1") e descrição rica com a lista de quem reagiu; são
  distinguidos dos demais botões da mensagem (Responder, N respostas,
  Resumir etc.) por exclusão de palavras-chave conhecidas.
- As caixas de mensagem (nova, resposta, edição) usam
  IAccessibleText::textAtOffset do Chromium, que aqui não relata
  maiúscula/minúscula na navegação por caractere nem dá o retorno
  padrão do NVDA em Ctrl+Seta/Insert/Delete (o log mostra erros
  repetidos desse método vindos do Chromium/Zoom para esses campos).
  Por isso o appModule troca o TextInfo desses campos (só os
  multilinha - "Pesquisar mensagens" etc. não são afetados) para o
  baseado em tela (EditableTextDisplayModelTextInfo), a técnica padrão
  do NVDA para caixas de edição de apps Chromium/Electron com texto
  acessível quebrado. Confirmado funcionando: navegação por
  caractere/palavra e Ctrl+Seta já indicam maiúscula/minúscula e
  pontuação corretamente (ex: "vírgula", "ponto", "interrogação") ao
  navegar com as setas ou apagar com backspace/delete.
- Símbolos avulsos (ex: "@", ",", "?") digitados sozinhos, cercados de
  espaço, continuam sem qualquer fala mesmo depois da troca de TextInfo
  acima - PROBLEMA AINDA ABERTO. Uma tentativa de compensar isso com
  event_typedCharacter() (falando o símbolo manualmente quando a
  configuração global "Falar caracteres digitados" está desligada) foi
  implementada e depois removida a pedido do usuário: não resolveu o
  problema como esperado. Aguardando nova investigação antes de tentar
  de novo.

NOTA: este arquivo é carregado a partir do Scratchpad de
desenvolvedor do NVDA, e não como parte de um pacote de add-on
instalado. Por isso NÃO se deve chamar addonHandler.initTranslation()
aqui - isso lança addonHandler.AddonError("Code does not belong to an
addon package") e quebra a resolução de appModule para TODOS os
processos (não só o Zoom), pois o import deste módulo passa a falhar
sempre que o NVDA tenta carregá-lo. Por isso as strings abaixo estão
fixas em português, sem usar _().
"""

import collections
import ctypes
import time
from ctypes import wintypes
from collections.abc import Iterator
import re

import api
import browseMode
import controlTypes
from controlTypes import Role
import core
import inputCore
import queueHandler
from displayModel import EditableTextDisplayModelTextInfo
from keyboardHandler import KeyboardInputGesture
from logHandler import log
from scriptHandler import script
import speech
import textInfos
import ui

import appModuleHandler
import characterProcessing
import languageHandler
import config
import synthDriverHandler
from speech.commands import CharacterModeCommand, PitchCommand
from speech.extensions import filter_speechSequence
from NVDAObjects import NVDAObject

# Este arquivo é carregado pelo NVDA para todo processo cujo executável
# se chama "msedgewebview2.exe" (não "Zoom.exe"): confirmado em log que
# o chat do Zoom Workplace (lista de conversas, histórico de mensagens
# e caixa de composição) roda inteiramente dentro de um processo
# hospedado pelo runtime Microsoft Edge WebView2, não pelo processo
# principal do Zoom. Por isso a base agora é o AppModule padrão do
# NVDA - o appModule interno do NVDA para "zoom" (nvdaBuiltin.
# appModules.zoom, que trata alertas de reunião) não se aplica aqui, e
# não há mais um único ponto fixo chamado "Zoom.exe" para este chat.
# Como "msedgewebview2" é um nome de processo genérico, compartilhado
# por outras aplicações (Windows Terminal, extensões do Office etc.),
# todo o comportamento deste appModule é condicionado a
# _isZoomWorkplaceWindow() (ver getScript e chooseNVDAObjectOverlayClasses
# na classe AppModule) para não afetar essas outras aplicações.
CoreAppModule = appModuleHandler.AppModule


class _DisplayModelEditableText(NVDAObject):
	"""Mixin que troca o TextInfo de uma caixa de mensagem (nova, resposta
	ou edição) para o baseado na tela (display model) em vez do
	IAccessibleText nativo do Chromium usado por padrão nesses campos.

	Nesses campos o IAccessibleText do Zoom não relata maiúscula/
	minúscula ao navegar por caractere, e Ctrl+Seta/Insert/Delete não dão
	o retorno padrão do NVDA - o log mostra repetidos erros
	"IAccessibleText::textAtOffset failed" vindos do Chromium para esses
	campos, então a leitura via texto acessível está incompleta/instável
	aqui. O display model lê o texto diretamente da tela renderizada
	(a mesma técnica usada por vários appModules para caixas de edição
	de apps Chromium/Electron problemáticas), contornando o problema."""

	def _get_TextInfo(self):
		# Na caixa "Responder para..." a leitura pela tela pode falhar
		# (displayModel_getCaretRect) e as setas ficam mudas: nesse caso
		# usa a leitura normal do NVDA.
		try:
			EditableTextDisplayModelTextInfo(self, textInfos.POSITION_CARET)
		except Exception:
			return super().TextInfo
		return EditableTextDisplayModelTextInfo


# Palavras-chave (em minúsculo) usadas para localizar controles pelo
# nome quando não temos o automationId/role exatos. Ajuste esta lista
# conforme o idioma da interface do Zoom Workplace instalado.
REPLY_KEYWORDS = ("responder", "reply")
ATTACH_KEYWORDS = ("anexar arquivo", "anexar", "attach")
MORE_KEYWORDS = ("mais", "more")
# "Record voice" - item do painel "Ações de composição" (aberto pelo
# botão "Mais") que habilita a gravação de mensagem de voz. Confirmado
# em log (2026-09-02, NVDA+Shift+I): o Zoom usa o nome em inglês
# mesmo com a interface em pt-BR ("Record voice", não "Gravar voz"),
# igual a "Emoji and GIFs" no mesmo painel - por isso as formas em
# português ficam como reforço, não como nome principal esperado.
RECORD_VOICE_KEYWORDS = ("record voice", "gravar voz", "gravar mensagem de voz", "voice message")
# Botão real que INICIA a gravação, que aparece na barra de criação de
# mensagens (perto de "Mais") depois de escolher "Record voice" acima -
# confirmado em log: role BOTÃO com accName "Mic On" e accDescription
# "Iniciar gravação" (a busca compara o NOME, não a descrição - por
# isso "mic on" está na lista e "iniciar gravação"/"start recording"
# ficam como reforço caso o Zoom troque o nome no futuro).
# Origens do arquivo no submenu "Anexar arquivo" (nomes a confirmar no log).
ATTACH_SOURCE_KEYWORDS = ("seu computador", "computador", "computer", "google drive", "dropbox", "onedrive", "sharepoint", "box", "arquivo local")
# Botão de tocar uma mensagem de áudio já enviada (nomes a confirmar no log).
AUDIO_PLAY_KEYWORDS = ("play circle", "pause circle", "stop circle", "reproduzir", "play", "pausar", "pause", "tocar", "reproduzir áudio", "play audio", "pausar áudio")
START_RECORDING_KEYWORDS = ("mic on", "iniciar gravação", "start recording")
MESSAGE_LIST_KEYWORDS = ("histórico de mensagens", "message history")
# "Baixar <nome do arquivo>" - propositalmente específico. Palavras
# genéricas como "abrir"/"open" já causaram falso positivo (ativaram o
# painel "Zoom AI Companion" em vez do anexo) quando a busca precisou
# se afastar da mensagem.
OPEN_ATTACHMENT_KEYWORDS = ("baixar", "download")
# "2 respostas" / "1 resposta" / "Recolher respostas" - botão que expande
# ou recolhe as respostas em thread de uma mensagem.
REPLIES_TOGGLE_KEYWORDS = ("resposta", "reply", "replies")
# Botões que sabemos NÃO serem reações (para não confundir com elas ao
# procurar reações na mensagem).
NON_REACTION_KEYWORDS = (
	REPLY_KEYWORDS
	+ REPLIES_TOGGLE_KEYWORDS
	+ MORE_KEYWORDS
	+ ATTACH_KEYWORDS
	+ OPEN_ATTACHMENT_KEYWORDS
	+ ("resumir", "resuma", "compartilhar", "copiar", "pré-visualizar", "opções")
)
# Aba "Arquivos" (grupos com mais abas) ou "Recursos" (conversas 1:1,
# onde "Arquivos" fica dentro de uma seção da aba "Recursos").
FILES_TAB_KEYWORDS = ("arquivo", "recursos", "files", "resources")
# "Arquivos, lista" - a lista de anexos dentro da aba/seção acima.
FILES_LIST_KEYWORDS = ("arquivos",)
# Texto que o Zoom mostra no lugar do conteúdo de uma mensagem
# encaminhada, até ela ser expandida/focada.
FORWARDED_KEYWORDS = ("mensagem encaminhada", "forwarded message")
# Botão "Encaminhar mensagem" na barra de opções da própria mensagem
# (não confundir com FORWARDED_KEYWORDS acima, que é sobre uma
# mensagem JÁ encaminhada recebida).
FORWARD_KEYWORDS = ("encaminhar mensagem", "forward message")
# Botão "Mais opções" (role MENUBUTTON) na barra de opções da própria
# mensagem - diferente do botão "Mais" (MORE_KEYWORDS) da barra de
# criação de mensagens, que abre o painel de anexar/gravar/etc.
MESSAGE_MORE_OPTIONS_KEYWORDS = ("mais opções", "more options")
# Nome EXATO do item "Copiar" no menu "Mais opções" da mensagem -
# precisa ser exato (não substring) para não confundir com "Copiar
# link da mensagem", que também contém "copiar".
COPY_MESSAGE_EXACT_NAMES = ("copiar", "copy")
# Nome EXATO do item "Citar" no menu "Mais opções" da mensagem - cita a
# mensagem ao abrir a caixa de resposta (diferente de Responder simples).
QUOTE_EXACT_NAMES = ("citar", "quote")
# Nome EXATO do item que alterna o status de leitura da mensagem - o
# nome muda conforme o estado atual ("Marcar como não lido"/"Marcar como
# lido"). Confirmado em log (2026-08-28, NVDA+Shift+I) que o Zoom na
# verdade concorda em gênero com "a mensagem" ("Marcar como lida (U)",
# não "lido") - por isso as formas femininas TAMBÉM precisam estar na
# lista, não só as masculinas; sem elas o item nunca batia e o comando
# sempre falhava com "item não encontrado".
MARK_UNREAD_EXACT_NAMES = (
	"marcar como não lido", "marcar como lido",
	"marcar como não lida", "marcar como lida",
	"mark as unread", "mark as read",
)
# Nome EXATO do item "Copiar link da mensagem" - precisa ser exato para
# não ser confundido com "Copiar" (COPY_MESSAGE_EXACT_NAMES acima).
COPY_LINK_EXACT_NAMES = ("copiar link da mensagem", "copy message link", "copy link")

# Papéis considerados "acionáveis" ao procurar um botão/link específico.
ACTIONABLE_ROLES = frozenset({Role.BUTTON, Role.MENUITEM, Role.LINK, Role.GRAPHIC})

# Papéis que costumam representar um item de mensagem na lista de chat.
MESSAGE_ITEM_ROLES = frozenset({Role.LISTITEM, Role.DATAITEM})

SCRCAT_ZOOM_CHAT = "Zoom Workplace - Chat"

HELP_TEXT = """Comandos do addon Zoom Workplace - Chat (fora de reunião)

NVDA+Shift+R - Responder à mensagem focada.

Ctrl+Shift+U (sem tecla NVDA) - Ir para a primeira mensagem não lida da conversa aberta, dizendo quantas há a partir dela. Se não houver, vai para a mensagem mais recente e diz "Nenhuma não lida". Funciona também a partir da caixa de mensagem.

NVDA+Shift+N - O mesmo que Ctrl+Shift+U, mas só a partir da lista de mensagens.

NVDA+Shift+A - Anexar arquivo: abre "Mais" e "Anexar arquivo" na barra de criação de mensagens e para na lista de origens (Seu computador, Dropbox, OneDrive, Google Drive, Box, SharePoint). Escolha com as setas e Enter. Funciona também a partir da lista de mensagens. Espere o aviso "Anexar de" antes de apertar as setas.

NVDA+Control+Shift+V - Gravar mensagem de voz. O foco vai para o botão Parar; Enter nele termina a gravação e leva ao Reproduzir. Tab e Shift+Tab circulam só entre os controles da gravação (Cancelar, Parar, Reproduzir, Enviar); Cancelar e Enviar voltam para a caixa de mensagem. Se já houver gravação em andamento ou pendente, o atalho vai direto aos controles dela. Três modificadores porque NVDA+Shift+V é usado por outros addons.

NVDA+Control+Shift+O - Baixar o anexo da mensagem focada. Com mais de um anexo, abre uma lista para escolher o arquivo, ou "Todos" (um de cada vez: o próximo começa quando você fecha a janela de salvar do anterior). Alguns arquivos (como documentos do Word) o Zoom só deixa pré-visualizar: nesse caso o addon avisa e o foco continua na mensagem. Se não encontrar o botão Baixar, tente a aba Arquivos da conversa (veja Ctrl+Shift+F abaixo).

NVDA+Shift+E - Ler as reações (emojis) da mensagem focada.

NVDA+Shift+C - Copiar o texto da mensagem focada para a área de transferência (abre "Mais opções" da mensagem e ativa "Copiar", como o próprio Zoom faz).

NVDA+Shift+Q - Citar a mensagem focada ao compor uma resposta (abre "Mais opções" da mensagem e ativa "Citar" - diferente de Responder simples, que não inclui a citação).

NVDA+Shift+U - Marcar ou desmarcar a mensagem focada como não lida. Na lista de conversas, marca a conversa inteira como lida ou não lida e volta para ela.

NVDA+Shift+L - Copiar o link direto da mensagem focada para a área de transferência (diferente de NVDA+Shift+C, que copia o texto).

NVDA+Shift+F - Encaminhar a mensagem focada (abre o diálogo de encaminhar do Zoom - escolha o destinatário e envie manualmente).

NVDA+Shift+M - Expandir e ler o conteúdo de uma mensagem encaminhada focada (recurso ainda experimental).

Seta direita - Expandir as respostas da mensagem focada. Diz "Sem respostas para expandir" ou "Respostas já expandidas" quando for o caso.

Seta esquerda - Recolher as respostas. Numa resposta, volta à mensagem principal e recolhe. Diz "Sem respostas para recolher" quando não houver.

Enter numa mensagem de áudio - Reproduz o áudio (Enter de novo para). Nas outras mensagens o Enter continua como no Zoom.

Aviso automático - Ao chegar numa mensagem com respostas, o NVDA diz "Com respostas" antes de ler (ou "Respostas abertas", se já estiverem expandidas).

Page Up e Page Down - Andar 10 mensagens na lista de mensagens.

Control+Page Up e Control+Page Down - Ir para o dia anterior ou seguinte (os separadores de data, como "Ontem").

Home - Primeira mensagem já carregada. Control+Home - Início da conversa, carregando as mais antigas (pode demorar).

End e Control+End - Mensagem mais recente.

Nessas teclas de página, dia, início e fim, qualquer outra tecla para a caminhada e age normalmente.

Enter na lista de conversas - Abre a conversa; se ela já estiver aberta, leva à caixa de mensagem. Em canais em que não se escreve, leva às mensagens, na primeira não lida.

Ctrl+L - Vai para a lista de conversas e volta à última conversa aberta com Enter (até a 30ª posição).

Caixas de mensagem e de resposta - Setas e Control+setas leem o anúncio do próprio Zoom, com tom mais agudo nas maiúsculas e a pontuação pelo nome.

Ctrl+Shift+F (sem tecla NVDA) - Abrir a lista de arquivos (anexos) da conversa atual. Só age quando o foco está na lista de mensagens (Ctrl+NVDA+F já é usado pelo NVDA para localizar, no modo de navegação); nos demais casos, o Zoom recebe a tecla normalmente.

NVDA+Shift+I - Depuração: registra no log do NVDA (consultável com NVDA+F1) os controles próximos ao foco atual. Útil quando um comando não encontra o que precisa.

NVDA+Control+Shift+B - Ir para a barra de ferramentas da conversa aberta (nome da conversa e opções; use seta esquerda e direita). Apertando de novo, volta para a caixa de mensagem.

NVDA+Shift+H - Mostra esta ajuda.

Automático (sem tecla própria) - ao navegar por seta na lista de mensagens, o NVDA diz "Anexo" antes de uma mensagem com anexo, "Mensagem de áudio" com a duração nas mensagens de voz e "Não lida" nas mensagens não lidas encontradas pelo Ctrl+Shift+U.
"""


def _iterDescendants(obj, maxNodes: int = 500) -> Iterator:
	"""Percorre em largura os descendentes de obj, limitando a maxNodes
	para evitar travar o NVDA em árvores muito grandes."""
	if obj is None:
		return
	queue = collections.deque([obj])
	visited = 0
	while queue and visited < maxNodes:
		current = queue.popleft()
		try:
			children = current.children
		except Exception:
			children = []
		for child in children:
			visited += 1
			yield child
			if visited >= maxNodes:
				return
			queue.append(child)


# Sufixo de atalho de teclado que o Zoom passou a acrescentar ao nome
# de alguns itens do menu "Mais opções" (ex: "Citar (Q)", "Marcar como
# não lido (U)", "Copiar link da mensagem (C)"), o que quebrava a
# comparação exata contra os nomes esperados (sem o sufixo). Removido
# antes de comparar em modo exact, para não depender de manter essa
# lista de sufixos em sincronia com o Zoom.
_ACCELERATOR_SUFFIX_RE = re.compile(r"\s*\([a-z]\)\s*$")


def _stripAcceleratorSuffix(name: str) -> str:
	return _ACCELERATOR_SUFFIX_RE.sub("", name)


def _findControl(obj, keywords, roles=None, maxNodes: int = 500, exact: bool = False):
	"""Procura, entre os descendentes de obj, o primeiro controle cujo
	nome contenha alguma das keywords (e, se informado, cujo papel
	esteja em roles). Com exact=True, exige que o nome (ignorando um
	eventual sufixo de atalho como " (Q)") seja igual (não apenas
	contenha) uma das keywords - necessário para distinguir, por
	exemplo, "Copiar" de "Copiar link da mensagem" num mesmo menu."""
	lowered = [k.lower() for k in keywords]
	roles = _expandRoles(roles)
	for candidate in _iterDescendants(obj, maxNodes=maxNodes):
		try:
			name = (candidate.name or "").strip().lower()
			role = candidate.role
		except Exception:
			continue
		if roles and role not in roles:
			continue
		if not name:
			continue
		if exact:
			if name in lowered or _stripAcceleratorSuffix(name) in lowered:
				return candidate
		elif any(k in name for k in lowered):
			return candidate
	return None


def _isMessageListContext(obj) -> bool:
	"""True se obj é um item da lista de mensagens (role LISTITEM/
	DATAITEM) ou a própria lista "Histórico de mensagens do chat".
	Usado para restringir comandos como Ctrl+Shift+F, que não devem
	interceptar a tecla em nenhum outro contexto do Zoom (caixa de
	texto, diálogos, listas de conversas/arquivos etc.)."""
	if obj is None:
		return False
	try:
		role = obj.role
	except Exception:
		return False
	if role in MESSAGE_ITEM_ROLES:
		return True
	if role == Role.LIST:
		try:
			name = (obj.name or "").lower()
		except Exception:
			return False
		return any(k in name for k in (kw.lower() for kw in MESSAGE_LIST_KEYWORDS))
	return False


def _getMessageContainer():
	"""Retorna o objeto que representa a mensagem atual: o próprio
	objeto com foco, ou o ancestral mais próximo com papel de item de
	lista (LISTITEM/DATAITEM), que é o padrão comum para itens de uma
	lista de mensagens de chat."""
	obj = api.getFocusObject()
	if obj is None:
		obj = api.getNavigatorObject()
	ancestor = obj
	depth = 0
	while ancestor is not None and depth < 8:
		if ancestor.role in MESSAGE_ITEM_ROLES:
			return ancestor
		ancestor = ancestor.parent
		depth += 1
	return obj


_savedSpeechMode = None
_muteGeneration = 0


def _mute() -> None:
	"""Desliga a fala guardando o modo atual. Sempre religa sozinho depois
	de alguns segundos, mesmo que um comando falhe no meio do caminho."""
	global _savedSpeechMode, _muteGeneration
	try:
		if _savedSpeechMode is None:
			_savedSpeechMode = speech.getState().speechMode
		_muteGeneration += 1
		generation = _muteGeneration
		core.callLater(6000, lambda: _unmute() if generation == _muteGeneration else None)
		speech.setSpeechMode(speech.SpeechMode.off)
	except Exception:
		log.error("appModule zoom: falha ao silenciar a fala", exc_info=True)


def _unmute() -> None:
	"""Devolve o modo de fala que o usuário usava antes de _mute()."""
	global _savedSpeechMode
	if _savedSpeechMode is None:
		return
	mode, _savedSpeechMode = _savedSpeechMode, None
	speech.setSpeechMode(mode)


def _modifiersHeld() -> bool:
	"""Control, Shift ou Alt ainda apertados fisicamente."""
	return any(ctypes.windll.user32.GetAsyncKeyState(vk) & 0x8000 for vk in (0x10, 0x11, 0x12))


_HELD_RELEASABLE = (0xA0, 0xA1, 0xA2, 0xA3)  # Shift e Control, esquerdo e direito


def _sendKeys(keyName: str) -> None:
	# Control/Shift/Alt ainda apertados se somariam à tecla enviada. Ex.:
	# Control+Page Up mandava setas com o Control apertado e o Zoom trocava
	# de conversa (Ctrl+Seta). Quem aperta Control+Page Up várias vezes
	# segura o Control o tempo todo, então esperar não basta: depois de um
	# instante o Windows é avisado de que Control e Shift foram soltos.
	user32 = ctypes.windll.user32
	for attempt in range(50):
		if not _modifiersHeld():
			break
		if attempt >= 8:
			for vk in _HELD_RELEASABLE:
				if user32.GetAsyncKeyState(vk) & 0x8000:
					user32.keybd_event(vk, 0, 0x2, 0)  # KEYEVENTF_KEYUP
			if not (user32.GetAsyncKeyState(0x12) & 0x8000):
				break
		time.sleep(0.02)
	KeyboardInputGesture.fromName(keyName).send()


def _isOwnRepeat(gesture, startIdentifiers) -> bool:
	"""Tecla que não deve interromper: só um modificador (Control para
	calar a fala, por exemplo) ou a repetição automática da tecla que
	começou o comando, por ela ter ficado apertada."""
	if gesture is None:
		return True
	if getattr(gesture, "isModifier", False):
		return True
	try:
		return bool(startIdentifiers) and tuple(gesture.identifiers) == startIdentifiers
	except Exception:
		return False


def _gestureIds(gesture):
	try:
		return tuple(gesture.identifiers)
	except Exception:
		return None


def _sendKeysWhenReleased(keyName: str, attempt: int = 0) -> None:
	"""Envia a tecla só depois que Control, Shift e Alt forem soltos; antes
	disso elas se somam à tecla enviada e o Zoom não reconhece o atalho."""
	held = any(ctypes.windll.user32.GetAsyncKeyState(vk) & 0x8000 for vk in (0x10, 0x11, 0x12))
	if held and attempt < 40:
		core.callLater(50, lambda: _sendKeysWhenReleased(keyName, attempt + 1))
		return
	_sendKeys(keyName)


def _isZoomWorkplaceWindow() -> bool:
	"""True se a janela em primeiro plano é o Zoom Workplace.

	Este appModule agora é carregado para TODO processo cujo executável
	se chama msedgewebview2.exe (nome do host do Microsoft Edge WebView2
	- ver comentário no topo do arquivo sobre por que o arquivo tem esse
	nome), e não só para o Zoom: várias outras aplicações (Windows
	Terminal, extensões do Office, etc.) também rodam parte da própria
	interface dentro de um processo com esse mesmo nome. Sem esta
	checagem, nossos comandos (Ctrl+Shift+U, NVDA+Shift+R etc.) e os
	overlays de mensagem passariam a agir também nessas outras aplicações.
	A checagem usa api.getForegroundObject() (já mantido pelo próprio
	NVDA, sem busca extra na árvore) e não climba a árvore de
	acessibilidade - é barata o bastante para rodar a cada gesto/foco."""
	# Lê o título da janela em primeiro plano direto do Windows, sem COM.
	# Com o NVDA lendo o Chromium pelo UIA, a escolha dos overlays roda na
	# thread do UIA, onde api.getForegroundObject().name falhava
	# (RPC_E_WRONG_THREAD) e o addon deixava de reconhecer as mensagens e
	# as conversas.
	try:
		user32 = ctypes.windll.user32
		hwnd = user32.GetForegroundWindow()
		length = user32.GetWindowTextLengthW(hwnd)
		buffer = ctypes.create_unicode_buffer(length + 1)
		user32.GetWindowTextW(hwnd, buffer, length + 1)
		name = buffer.value or ""
	except Exception:
		return False
	return "zoom workplace" in name.lower()


def _guardZoomOnly(gesture) -> bool:
	"""Chame como a primeira linha de cada script_* deste addon (única
	forma segura de restringir os comandos ao Zoom Workplace - NÃO fazer
	essa checagem em AppModule.getScript(), ver nota lá). Se a janela em
	primeiro plano não for o Zoom Workplace, devolve a tecla ao
	aplicativo em foco via gesture.send() e retorna False; o script deve
	então dar `return` imediatamente."""
	if _isZoomWorkplaceWindow():
		return True
	gesture.send()
	return False


def _isEditableTextField(obj) -> bool:
	"""True se obj é uma caixa de texto editável (campo de mensagem nova/
	resposta/edição etc.) - usado para NUNCA simular Alt+N a partir daí.
	Confirmado em log: dentro dessas caixas o Zoom não trata Alt+N como
	atalho (provavelmente de propósito, para não atrapalhar quem está
	digitando), e o Alt+N simulado acaba caindo no comportamento padrão
	do Chromium/teclado - no layout Português-Brasil isso insere o
	caractere "Ñ" no campo em vez de mudar o foco."""
	try:
		return obj is not None and obj.role == Role.EDITABLETEXT
	except Exception:
		return False


def _unreadCountBelow(firstUnread) -> int:
	"""Calcula quantas mensagens não lidas existem a partir de
	firstUnread (a primeira não lida, para onde o Alt+N pulou) até o fim
	da lista, usando a posição/total (positionInfo, baseado nos atributos
	IA2 posinset/setsize) que o próprio NVDA já usa para anunciar "N de
	M" - sem nenhuma busca extra pela árvore. Retorna 0 se não conseguir
	calcular (ex: objeto sem essa informação)."""
	try:
		info = firstUnread.positionInfo
		index = info.get("indexInGroup")
		total = info.get("similarItemsInGroup")
	except Exception:
		return 0
	if not index or not total:
		return 0
	count = total - index + 1
	return count if count > 0 else 0


def _forceFocusMode() -> None:
	"""Força o modo de foco (passthrough) no documento atual, caso o
	Zoom tenha aberto um menu/lista (ex: tipos de anexo) que o NVDA
	interpretou como conteúdo de leitura (modo de navegação) em vez de
	um controle interativo - permite navegar o menu com as setas sem
	precisar apertar NVDA+Espaço manualmente."""
	obj = api.getFocusObject()
	if obj is None:
		return
	treeInterceptor = getattr(obj, "treeInterceptor", None)
	if treeInterceptor is not None and not treeInterceptor.passThrough:
		treeInterceptor.passThrough = True
		browseMode.reportPassThrough(treeInterceptor)


def _passToBrowseMode(obj, gesture) -> bool:
	"""Se o foco atual estiver em modo de navegação/leitura do NVDA
	(treeInterceptor existe e passThrough é False), devolve a seta para o
	próprio NVDA tratar (ex.: soletragem por caractere com seta esquerda/
	direita) em vez de deixar este addon capturá-la para expandir/recolher
	respostas. Sem isso, o script deste addon SEMPRE vence a seta (scripts
	de appModule são resolvidos antes do treeInterceptor na ordem do
	NVDA), então mesmo chamar gesture.send() aqui seria errado: isso manda
	a tecla crua para o Zoom (bypassando o NVDA por completo), não para o
	modo de navegação - e foi exatamente por isso que soletrar com
	seta esquerda/direita parava de funcionar dentro da lista de
	mensagens. Devolve True se tratou (o chamador deve dar `return`)."""
	if obj is None:
		return False
	treeInterceptor = getattr(obj, "treeInterceptor", None)
	if treeInterceptor is None or treeInterceptor.passThrough:
		return False
	try:
		script = treeInterceptor.getScript(gesture)
	except Exception:
		script = None
	if script is None:
		return False
	script(gesture)
	return True


def _isCollapsed(obj) -> bool:
	try:
		return controlTypes.State.COLLAPSED in obj.states
	except Exception:
		return False


def _isExpanded(obj) -> bool:
	try:
		return controlTypes.State.EXPANDED in obj.states
	except Exception:
		return False


def _collectForwardedText(container) -> str:
	"""Tenta reunir o texto do conteúdo encaminhado dentro de container.
	Melhor esforço: como não foi possível confirmar a estrutura exata
	de uma mensagem encaminhada expandida, procura por nomes de texto/
	link/imagem entre os descendentes, ignorando o próprio rótulo
	"[Mensagem encaminhada]"."""
	parts = []
	for candidate in _iterDescendants(container, maxNodes=150):
		try:
			role = candidate.role
			name = (candidate.name or "").strip()
		except Exception:
			continue
		if not name:
			continue
		if role not in (Role.STATICTEXT, Role.LINK, Role.GRAPHIC) and role not in MESSAGE_ITEM_ROLES:
			continue
		lowered = name.lower()
		if any(k in lowered for k in FORWARDED_KEYWORDS):
			continue
		if name not in parts:
			parts.append(name)
	return ". ".join(parts)


def _findFirstByRole(obj, roles, maxNodes: int = 300):
	"""Retorna o primeiro descendente de obj cujo papel esteja em
	roles, sem filtrar por nome - usado para achar um alvo genérico
	como o grupo de um anexo, cujo nome (nome do arquivo) não é
	conhecido de antemão."""
	for candidate in _iterDescendants(obj, maxNodes=maxNodes):
		try:
			role = candidate.role
		except Exception:
			continue
		if role in roles:
			return candidate
	return None


def _restoreFocusQuietly(obj, announcement: str) -> None:
	"""Devolve o foco para obj sem deixar o NVDA anunciar o objeto
	inteiro de novo (o que soaria como a mensagem sendo repetida) - em
	vez disso, fala só announcement ("Mensagem expandida"/"Mensagem
	retraída") depois."""
	_mute()
	try:
		obj.setFocus()
	except Exception:
		log.error("appModule zoom: falha ao restaurar o foco após expandir/recolher respostas", exc_info=True)
	core.callLater(150, lambda: _finishRestoreFocusQuietly(announcement))


def _finishRestoreFocusQuietly(announcement: str) -> None:
	_unmute()
	if announcement:
		ui.message(announcement)


# Nome de uma reação real: emoji (ou palavra) + espaço + número da
# contagem, ex: "🙏🏾 1", "👍🏽 1", "👏 7". Os botões do seletor rápido de
# reação ("Encaminhar mensagem", ":+1:", "Emoji" etc.) não terminam em
# número, então esse padrão já os exclui sozinho.
_REACTION_NAME_RE = re.compile(r".+\s\d+$")


def _isReactionButton(obj) -> bool:
	"""Reconhece um botão de reação (ex: nome '🙏🏾 1') entre os demais
	botões de uma mensagem (Responder, N respostas, Resumir, itens do
	seletor rápido de reação etc.). Não exige description: a descrição
	completa (com quem reagiu) só é preenchida pelo Zoom depois que o
	controle é focado (carregamento tardio), então exigir isso faria a
	busca direta (sem passar por Tab antes) sempre falhar."""
	try:
		if obj.role != Role.BUTTON:
			return False
		name = (obj.name or "").strip()
	except Exception:
		return False
	if not name or not _REACTION_NAME_RE.match(name):
		return False
	lowered = name.lower()
	if any(k in lowered for k in NON_REACTION_KEYWORDS):
		return False
	return True


# Pelo UIA o Chromium nem sempre dá o mesmo papel que pelo IAccessible
# ("Mais opções" é botão comum, não botão de menu): nas buscas por nome,
# botões e itens de menu valem um pelo outro.
_CLICKABLE_ROLES = frozenset(r for r in (
	Role.BUTTON, Role.MENUBUTTON, getattr(Role, "TOGGLEBUTTON", None), getattr(Role, "SPLITBUTTON", None),
	Role.MENUITEM, getattr(Role, "RADIOMENUITEM", None), getattr(Role, "CHECKMENUITEM", None),
) if r is not None)


def _expandRoles(roles):
	if roles and set(roles) & _CLICKABLE_ROLES:
		return set(roles) | _CLICKABLE_ROLES
	return roles


def _matches(obj, lowered, roles=None, exact: bool = False):
	roles = _expandRoles(roles)
	try:
		name = (obj.name or "").strip().lower()
		role = obj.role
	except Exception:
		return False
	if roles and role not in roles:
		return False
	if exact:
		return name in lowered or _stripAcceleratorSuffix(name) in lowered
	return any(k in name for k in lowered)


def _searchOutwardFromFocus(keywords, roles=None, maxDepth: int = 10, maxNodesPerBranch: int = 120, exact: bool = False):
	"""Procura um controle a partir do foco atual, do jeito mais barato
	que provavelmente funciona primeiro:
	1. o próprio foco;
	2. só os ancestrais (obj.parent, sem olhar irmãos) - muito rápido,
	   pois não precisa enumerar filhos de nada;
	3. os descendentes do próprio foco;
	4. só por último, a busca "em anel" completa (ancestral por
	   ancestral, olhando também os irmãos ainda não visitados em cada
	   nível e os descendentes deles).

	O chat do Zoom Workplace roda dentro de um WebView2 (Chromium) cuja
	implementação IA2 não tem uma forma rápida de listar filhos (o
	NVDA registra "Base implementation used. Relies on child.next which
	is error prone" para este app) - cada acesso a .children percorre
	os irmãos um a um via COM, o que é lento e foi a causa de
	travamentos de vários segundos em comandos como Ctrl+Shift+U. Como
	o alvo normalmente é um ancestral direto (ex: a lista de mensagens)
	ou está dentro do próprio foco (ex: o botão "Mais"), os passos 1-3
	resolvem a maioria dos casos sem nunca chamar .children - só a
	busca "em anel" do passo 4 paga esse custo, e só quando necessário."""
	lowered = [k.lower() for k in keywords]
	obj = api.getFocusObject()
	if obj is None:
		return None
	if _matches(obj, lowered, roles=roles, exact=exact):
		return obj
	ancestor = obj.parent
	depth = 0
	while ancestor is not None and depth < maxDepth:
		if _matches(ancestor, lowered, roles=roles, exact=exact):
			return ancestor
		ancestor = ancestor.parent
		depth += 1
	found = _findControl(obj, keywords, roles=roles, maxNodes=maxNodesPerBranch, exact=exact)
	if found is not None:
		return found
	child = obj
	ancestor = obj.parent
	depth = 0
	while ancestor is not None and depth < maxDepth:
		try:
			siblings = ancestor.children
		except Exception:
			siblings = []
		for sibling in siblings:
			if sibling == child:
				continue
			if _matches(sibling, lowered, roles=roles, exact=exact):
				return sibling
			found = _findControl(sibling, keywords, roles=roles, maxNodes=maxNodesPerBranch, exact=exact)
			if found is not None:
				return found
		child = ancestor
		ancestor = ancestor.parent
		depth += 1
	return None


# O Zoom já inclui "[📎 Arquivo]" (ou "[📎 File]" em inglês) diretamente
# no nome acessível da PRÓPRIA mensagem quando ela tem um anexo de
# arquivo - confirmado em log navegando com seta nativa pela lista, sem
# focar/tabular para dentro da mensagem. O emoji de clipe (📎) é o sinal
# mais barato e confiável que temos: nenhuma busca na árvore é
# necessária, só uma comparação de substring no nome que o NVDA já tem.
ATTACHMENT_NAME_MARKER = "📎"


def _hasAttachmentHeuristic(obj) -> bool:
	"""Detecta se a mensagem tem anexo. Primeiro tenta o jeito barato e
	confiável (ver ATTACHMENT_NAME_MARKER); se o nome não tiver esse
	marcador, cai para uma busca de melhor esforço pelos descendentes.
	LIMITAÇÃO CONHECIDA desse fallback: o botão "Baixar <arquivo>" só
	existe na árvore depois que o grupo do anexo é focado (ver
	script_openAttachment) - então ele pode não detectar anexos em
	mensagens que o usuário ainda não "abriu" e que, por algum motivo,
	não tragam o marcador no nome."""
	try:
		name = obj.name or ""
	except Exception:
		name = ""
	# Só o marcador: vasculhar a mensagem custava até 1 s por seta em
	# mensagens grandes.
	return ATTACHMENT_NAME_MARKER in name


def _looksLikeMessageItem(obj) -> bool:
	"""Reconhece um item da lista de mensagens sem subir pela árvore: pela
	classe que o Zoom dá ao elemento (vista pelo UIA) ou pelo próprio nome
	(mensagem com a dica do Tab, separador de data, "Novas mensagens")."""
	try:
		uiaClass = getattr(obj, "UIAClassName", "") or ""
		name = obj.name or ""
	except Exception:
		return False
	if uiaClass.startswith(("_message_", "_dateIndicator_")):
		return True
	return bool(_TAB_HINT_RE.search(name)) or _isDateSeparator(name) or name.strip().lower() == "novas mensagens"


def _doAction(obj) -> None:
	"""Ativa o controle. Pelo UIA o Chromium muitas vezes não oferece a
	ação padrão do NVDA (NotImplementedError); aí usa a ação padrão do
	próprio controle, que todo elemento do Chromium expõe."""
	if _isUIAObject(obj):
		pattern = getattr(obj, "UIALegacyIAccessiblePattern", None)
		if pattern is not None:
			try:
				pattern.DoDefaultAction()
				return
			except Exception:
				log.debugWarning("appModule zoom: clique padrão falhou, tentando a ação do NVDA", exc_info=True)
	obj.doAction()


def _isUIAObject(obj) -> bool:
	try:
		from NVDAObjects.UIA import UIA
		return isinstance(obj, UIA)
	except Exception:
		return False


def _press(obj, key: str = "enter") -> None:
	"""Aperta um botão. No caminho normal usa a ação do NVDA; pelo UIA
	foca o botão e manda Enter, como o próprio usuário faria."""
	if not _isUIAObject(obj):
		_doAction(obj)
		return
	try:
		wanted = (obj.name, obj.role)
	except Exception:
		wanted = None
	obj.setFocus()

	def check(attempt: int) -> None:
		focus = api.getFocusObject()
		try:
			arrived = wanted is not None and (focus.name, focus.role) == wanted
		except Exception:
			arrived = False
		if arrived:
			_sendKeys(key)
		elif attempt < 5:
			core.callLater(100, lambda: check(attempt + 1))
		else:
			# O foco não chegou ao botão: Enter aqui apertaria outra coisa.
			log.info("appModule zoom: foco não chegou a %r; usando a ação do controle" % (wanted,))
			try:
				_doAction(obj)
			except Exception:
				log.debugWarning("appModule zoom: ação do controle falhou", exc_info=True)

	core.callLater(100, lambda: check(0))


def _audioLabel(obj) -> str:
	"""Pelo UIA o nome da mensagem de áudio vem sem o texto (só autor e
	hora); o "Mensagem de áudio 0:03" fica em textos internos. Só olha
	mensagens sem texto próprio, para não pesar nas outras."""
	try:
		name = (obj.name or "").lower()
	except Exception:
		return ""
	if "mensagem de áudio" in name or "audio message" in name or name.count(",") > 2:
		return ""
	found = False
	for child in _iterDescendants(obj, maxNodes=40):
		try:
			text = (child.name or "").strip()
		except Exception:
			continue
		if text.lower() in ("mensagem de áudio", "audio message"):
			found = True
		elif found and re.fullmatch(r"\d{1,2}:\d{2}", text):
			return "Mensagem de áudio, " + text
	return "Mensagem de áudio" if found else ""


def _attachmentFiles(container):
	"""Lista (nome do arquivo, objeto) dos anexos da mensagem, sem repetir.
	O Zoom mostra cada arquivo num grupo cujo nome termina na extensão (às
	vezes seguido do tamanho: "x.pdf, 104.93 KB")."""
	files = []
	seen = set()
	for candidate in _iterDescendants(container, maxNodes=300):
		try:
			if candidate.role not in (Role.SECTION, Role.GROUPING, getattr(Role, "REGION", None)):
				continue
			match = re.match(r"\s*(.+?\.[a-z0-9]{2,5})\s*(,|$)", candidate.name or "", re.IGNORECASE)
		except Exception:
			continue
		if match and match.group(1) not in seen:
			seen.add(match.group(1))
			files.append((match.group(1), candidate))
	return files


def _findDownloadButton(container, fileName):
	wanted = re.split(r"[\\/]", fileName)[-1].lower()
	for candidate in _iterDescendants(container, maxNodes=300):
		try:
			name = (candidate.name or "").strip().lower()
			if candidate.role in _expandRoles(ACTIONABLE_ROLES) and name.startswith(("baixar", "download")) and name.endswith(" " + wanted):
				return candidate
		except Exception:
			continue
	return None


def _clickCenter(obj) -> None:
	"""Clica com o mouse no centro do objeto e devolve o ponteiro ao lugar."""
	left, top, width, height = obj.location
	user32 = ctypes.windll.user32
	old = wintypes.POINT()
	user32.GetCursorPos(ctypes.byref(old))
	user32.SetCursorPos(int(left + width / 2), int(top + height / 2))
	user32.mouse_event(0x0002, 0, 0, 0, 0)  # botão esquerdo para baixo
	user32.mouse_event(0x0004, 0, 0, 0, 0)  # botão esquerdo para cima
	user32.SetCursorPos(old.x, old.y)


def _logMenuContext() -> None:
	"""Registra o foco e os irmãos dele (o menu aberto), para saber os nomes
	e papéis que o Zoom usa."""
	try:
		focus = api.getFocusObject()
		log.info("appModule zoom: menu, foco role=%s nome=%r" % (focus.role, focus.name))
		parent = focus.parent
		for level in range(3):
			if parent is None:
				break
			for index, child in enumerate(_iterDescendants(parent, maxNodes=40)):
				try:
					log.info("  nível %d [%d] role=%s nome=%r" % (level, index, child.role, child.name))
				except Exception:
					continue
			if len(list(_iterDescendants(parent, maxNodes=5))) > 3:
				break
			parent = parent.parent
	except Exception:
		log.debugWarning("appModule zoom: falha ao registrar o menu", exc_info=True)


def _logFocusForDebug(context: str) -> None:
	try:
		obj = api.getFocusObject()
		log.info("appModule zoom: %s; foco: role=%s nome=%r" % (context, obj.role, (obj.name or "")[:80]))
	except Exception:
		log.info("appModule zoom: %s; foco ilegível" % context)


def _uiaFindMessageList():
	"""Com o NVDA lendo o Zoom pelo UIA, pede ao próprio UIA a lista de
	mensagens (busca feita dentro do Zoom, em milissegundos) em vez de
	percorrer a árvore controle a controle, que levava de 4 a 6 segundos."""
	try:
		import UIAHandler
		from NVDAObjects.UIA import UIA
		focus = api.getFocusObject()
		if not isinstance(focus, UIA):
			return None
		client = UIAHandler.handler.clientObject
		root = client.ElementFromHandle(focus.windowHandle)
		# 30003 = tipo de controle, 50008 = lista, 30005 = nome, 4 = descendentes
		condition = client.CreateAndCondition(
			client.CreatePropertyCondition(30003, 50008),
			client.CreateOrCondition(
				client.CreatePropertyCondition(30005, "Histórico de mensagens do chat"),
				client.CreatePropertyCondition(30005, "Chat message history"),
			),
		)
		element = root.FindFirst(4, condition)
		if not element:
			return None
		element = element.buildUpdatedCache(UIAHandler.handler.baseCacheRequest)
		return UIA(windowHandle=focus.windowHandle, UIAElement=element)
	except Exception:
		log.debugWarning("appModule zoom: busca da lista pelo UIA falhou", exc_info=True)
		return None


def _isInMessageHistoryList(obj, maxDepth: int = 6) -> bool:
	"""Confirma que obj é um item da lista de HISTÓRICO DE MENSAGENS (não
	da lista de conversas, que usa o mesmo papel LISTITEM/DATAITEM) -
	checagem barata subindo só pelos ancestrais (sem olhar irmãos nem
	filhos), como em _searchOutwardFromFocus."""
	ancestor = obj
	depth = 0
	while ancestor is not None and depth < maxDepth:
		try:
			role = ancestor.role
			name = (ancestor.name or "").lower()
		except Exception:
			return False
		if role == Role.LIST and any(k in name for k in (kw.lower() for kw in MESSAGE_LIST_KEYWORDS)):
			return True
		try:
			ancestor = ancestor.parent
		except Exception:
			return False
		depth += 1
	return False


def _isUnreadByBoundary(obj) -> bool:
	"""Detecta se obj (um item da lista de histórico de mensagens) está na
	região "não lida", comparando sua posição (indexInGroup) com a
	fronteira mais recente conhecida - gravada em
	appModule._unreadBoundaryIndex/_unreadBoundaryTotal só nos momentos em
	que ISSO é confiável (Ctrl+Shift+U/NVDA+Shift+N, que usam o Alt+N
	nativo do Zoom para achar a primeira mensagem não lida de verdade -
	ver _recordUnreadBoundary). Continua sem fazer nenhuma busca cara pela
	árvore a cada seta: só reaproveita o mesmo dado de posinset/setsize
	que o NVDA já calcula para falar "N de M" (mesma técnica de
	_unreadCountBelow), então é tão barato quanto a checagem de anexo.

	Requer que similarItemsInGroup ainda bata com o valor gravado na
	fronteira - se mudou (chegou mensagem nova, uma thread expandiu/
	recolheu, ou o usuário trocou de conversa), a fronteira está
	desatualizada e isto devolve False em vez de arriscar uma informação
	errada. Por isso só funciona depois de um Ctrl+Shift+U/NVDA+Shift+N
	bem-sucedido nesta conversa, nesta sessão."""
	appModule = getattr(obj, "appModule", None)
	boundaryIndex = getattr(appModule, "_unreadBoundaryIndex", None)
	boundaryTotal = getattr(appModule, "_unreadBoundaryTotal", None)
	if not boundaryIndex or not boundaryTotal:
		return False
	try:
		info = obj.positionInfo
		index = info.get("indexInGroup")
		total = info.get("similarItemsInGroup")
	except Exception:
		return False
	if not index or not total or total != boundaryTotal:
		return False
	return index >= boundaryIndex


# Separadores de data na lista de mensagens: "Hoje", "Ontem", "qua",
# "4 de dez.", "18 de dez de 2025".
_DATE_RE = re.compile(r"^(hoje|ontem|seg|ter|qua|qui|sex|s[áa]b|dom|\d{1,2} de [a-zç]+\.?( de \d{4})?)$", re.IGNORECASE)


def _isDateSeparator(name: str) -> bool:
	return bool(_DATE_RE.match((name or "").strip()))


def _messageKey(obj):
	try:
		return (obj.name, obj.positionInfo.get("indexInGroup"))
	except Exception:
		return (getattr(obj, "name", None), None)


_REPLIES_STATE_RE = re.compile(r", (recolhido|expandido)(?=, |$)")
_TAB_HINT_RE = re.compile(r",?\s*(Imprensa|Pressione|Press) TAB (para mais opções do chat|for more chat options)\.?\s*$", re.IGNORECASE)


def _repliesState(name):
	match = _REPLIES_STATE_RE.search(name or "")
	return match.group(1) if match else None


def _cleanMessageName(name):
	if not name:
		return name
	name = _TAB_HINT_RE.sub("", name)
	return _REPLIES_STATE_RE.sub("", name)


# Botões da gravação de voz do Zoom, reconhecidos pela descrição (nomes em
# inglês: Close, Mic On, Stop, Play, Send).
_RECORDING_DESCRIPTIONS = {
	"cancelar": "Cancelar", "iniciar gravação": "Iniciar gravação",
	"interromper gravação": "Parar", "reproduzir": "Reproduzir",
	"pausar": "Pausar", "enviar": "Enviar",
}
_RECORDING_NAMES = {"close", "mic on", "stop", "play", "pause", "send"}


def _isRecordingButton(obj) -> bool:
	try:
		return (obj.role == Role.BUTTON
			and (obj.name or "").strip().lower() in _RECORDING_NAMES
			and (obj.description or "").strip().lower() in _RECORDING_DESCRIPTIONS)
	except Exception:
		return False


def _recordingButtons(start):
	"""Botões da gravação perto de start (mesmo grupo), na ordem da tela."""
	node = start
	for _ in range(3):
		parent = getattr(node, "parent", None)
		if parent is None:
			break
		found = [o for o in _iterDescendants(parent, maxNodes=60) if _isRecordingButton(o)]
		if len(found) >= 2:
			return found
		node = parent
	return []


class _RecordingButton(NVDAObject):
	"""Nos controles da gravação o Tab saía do chat (ia para a janela
	principal do Zoom) e Cancelar/Enviar deixavam o foco na página.
	Aqui o Tab circula só entre os botões da gravação, e depois de
	Cancelar ou Enviar o foco volta para a caixa de mensagem."""

	def _cycle(self, gesture, step: int) -> None:
		buttons = _recordingButtons(self)
		if len(buttons) < 2:
			gesture.send()
			return
		try:
			index = next(i for i, b in enumerate(buttons) if b == self)
		except StopIteration:
			index = -1 if step > 0 else 0
		buttons[(index + step) % len(buttons)].setFocus()

	@script(gesture="kb:tab")
	def script_nextRecordingButton(self, gesture):
		self._cycle(gesture, +1)

	@script(gesture="kb:shift+tab")
	def script_previousRecordingButton(self, gesture):
		self._cycle(gesture, -1)

	@script(gestures=["kb:enter", "kb:space"])
	def script_pressRecordingButton(self, gesture):
		description = (self.description or "").strip().lower()
		appModule = self.appModule
		gesture.send()
		if description == "interromper gravação":
			# O foco caía na página depois de parar a gravação.
			core.callLater(500, appModule._focusAfterStop)
		if description in ("cancelar", "enviar"):
			label = "Gravação cancelada" if description == "cancelar" else "Gravação enviada"
			core.callLater(500, lambda: (_sendKeys("alt+shift+e"), core.callLater(300, lambda: ui.message(label))))


class _MessageListItem(NVDAObject):
	"""Mixin para itens da lista de histórico de mensagens (não a lista de
	conversas) - anuncia "Não lida" e/ou "Anexo" antes da leitura normal
	do NVDA ao navegar com as setas, quando aplicável (ver
	_isUnreadByBoundary/_hasAttachmentHeuristic acima)."""

	@script(gesture="kb:enter")
	def script_playAudioMessage(self, gesture):
		name = (self.name or "").lower()
		isAudio = "mensagem de áudio" in name or "audio message" in name
		button = _findControl(self, AUDIO_PLAY_KEYWORDS, roles={Role.BUTTON, Role.GRAPHIC}, maxNodes=120, exact=True)
		if button is None and not isAudio:
			if name.count(",") <= 2:
				# Mensagem sem texto (provável áudio ou figura): registra os
				# controles para descobrir o nome do botão de tocar.
				log.info("appModule zoom: Enter numa mensagem sem texto %r; controles:" % (self.name,))
				for index, child in enumerate(_iterDescendants(self, maxNodes=60)):
					try:
						log.info("  [%d] role=%s nome=%r" % (index, child.role, child.name))
					except Exception:
						continue
			gesture.send()
			return
		if button is None:
			log.info("appModule zoom: botão de reproduzir áudio não encontrado; controles da mensagem:")
			for index, child in enumerate(_iterDescendants(self, maxNodes=60)):
				try:
					log.info("  [%d] role=%s nome=%r" % (index, child.role, child.name))
				except Exception:
					continue
			ui.message("Botão de reproduzir não encontrado nesta mensagem de áudio")
			return
		label = (button.name or "").strip().lower()
		try:
			if button.role == Role.GRAPHIC:
				# Figura clicável (o ícone de play): clique do mouse no centro dela.
				_clickCenter(button)
			else:
				_doAction(button)
		except Exception:
			log.error("appModule zoom: falha ao reproduzir o áudio", exc_info=True)
			ui.message("Não foi possível reproduzir o áudio")
			return
		if label.startswith(("stop", "parar")):
			ui.message("Parado")
		elif label.startswith(("pausa", "pause")):
			ui.message("Pausado")
		else:
			ui.message("Reproduzindo")

	def _get_name(self):
		# Sem o estado das respostas (vira aviso antes da leitura) e sem a
		# dica "Imprensa TAB...", tradução errada de "Press TAB", repetida
		# em toda mensagem.
		return _cleanMessageName(super()._get_name())

	def event_gainFocus(self):
		prefixes = []
		state = _repliesState(super()._get_name())
		if state == "recolhido":
			prefixes.append("Com respostas")
		elif state == "expandido":
			prefixes.append("Respostas abertas")
		if _isUnreadByBoundary(self):
			prefixes.append("Não lida")
		if _hasAttachmentHeuristic(self):
			prefixes.append("Anexo")
		audio = _audioLabel(self)
		if audio:
			prefixes.append(audio)
		if prefixes:
			ui.message(", ".join(prefixes))
		super().event_gainFocus()

	# Seta direita/esquerda ficam presas AQUI (só existem nos itens de
	# mensagem do Zoom) e não no AppModule: este arquivo vale para todo
	# msedgewebview2.exe, inclusive o WhatsApp, e lá o gesture.send()
	# movia o cursor sem o NVDA falar a letra.
	@script(gesture="kb:rightArrow")
	def script_expandReplies(self, gesture):
		self.appModule.script_expandReplies(gesture)

	# Teclas de página, início, fim e dia. O Zoom não trata nenhuma delas
	# na lista (End só vai à última mensagem já carregada), então o addon
	# anda com as setas, em silêncio, e fala onde parou.
	@script(gesture="kb:pageDown")
	def script_pageDown(self, gesture):
		self.appModule._startMove(self, gesture, +1, count=10, edge="Fim da lista")

	@script(gesture="kb:pageUp")
	def script_pageUp(self, gesture):
		self.appModule._startMove(self, gesture, -1, count=10, edge="Início das mensagens carregadas")

	@script(gestures=["kb:end", "kb:control+end"])
	def script_lastMessage(self, gesture):
		self.appModule._startMove(self, gesture, +1, label="Mensagem mais recente", patient=True, limit=500)

	@script(gesture="kb:home")
	def script_firstLoaded(self, gesture):
		self.appModule._startMove(self, gesture, -1, label="Primeira mensagem carregada", limit=300)

	@script(gesture="kb:control+home")
	def script_conversationStart(self, gesture):
		self.appModule._startMove(self, gesture, -1, label="Início da conversa", patient="muito", limit=1500)

	@script(gesture="kb:control+pageDown")
	def script_nextDay(self, gesture):
		self.appModule._startMove(self, gesture, +1, stopAt=_isDateSeparator, edge="Não há dia seguinte", patient=True, limit=400)

	@script(gesture="kb:control+pageUp")
	def script_previousDay(self, gesture):
		self.appModule._startMove(self, gesture, -1, stopAt=_isDateSeparator, edge="Não há dia anterior", patient=True, limit=400)

	@script(gesture="kb:leftArrow")
	def script_collapseReplies(self, gesture):
		self.appModule.script_collapseReplies(gesture)


def _openMessageMoreOptions(container, onOpened) -> None:
	"""Abre "Mais opções" da mensagem em container e, se conseguir, chama
	onOpened(container) depois de um atraso - usado por todos os
	comandos que passam por esse menu (Copiar, Citar, Marcar como não
	lido, Copiar link). Silencia a fala ANTES de abrir o menu: o Zoom
	move o foco para o primeiro item ("Marcar como não lido") assim que
	o menu abre, e o NVDA anunciaria isso automaticamente."""
	try:
		isMessage = container is not None and container.role in MESSAGE_ITEM_ROLES
		# A linha "Responder para Fulano" no fim das respostas é a caixa de
		# resposta, não uma mensagem: o "Mais opções de envio" dela é outro menu.
		if isMessage and (container.name or "").lower().startswith(("responder para", "reply to")):
			isMessage = False
	except Exception:
		isMessage = False
	if not isMessage:
		ui.message("Vá até uma mensagem na lista de mensagens para usar este comando")
		return
	moreButton = _findControl(container, MESSAGE_MORE_OPTIONS_KEYWORDS, roles={Role.MENUBUTTON}, maxNodes=200, exact=True)
	if moreButton is None:
		log.info(f"appModule zoom: botão 'Mais opções' da mensagem não encontrado a partir de {container!r}")
		ui.message("Opções da mensagem não encontradas. Use NVDA+Shift+I para depurar.")
		return
	_mute()
	try:
		_press(moreButton, "space") if _isUIAObject(moreButton) else _doAction(moreButton)
	except Exception:
		log.error("appModule zoom: falha ao abrir 'Mais opções' da mensagem", exc_info=True)
		_unmute()
		ui.message("Não foi possível abrir as opções da mensagem")
		return
	# Pelo UIA o Espaço só vai depois de o foco chegar ao botão: espera mais.
	core.callLater(700 if _isUIAObject(moreButton) else 300, lambda: onOpened(container))


def _isZoomMessageBox(obj) -> bool:
	"""Caixa de mensagem ou de resposta do chat (também a de dentro da
	reunião, reconhecida pelo nome, já que o título da janela é outro)."""
	try:
		if obj.role != Role.EDITABLETEXT:
			return False
		name = (obj.name or "").lower()
		if "ctrl+enter para enviar uma mensagem" in name:
			return True
		return controlTypes.State.MULTILINE in obj.states and _isZoomWorkplaceWindow()
	except Exception:
		return False


class _ZoomMessageBox(NVDAObject):
	"""Nestas caixas o NVDA não vê o cursor andar e falava "em branco": a
	tecla só é repassada, e quem lê é o anúncio do próprio Zoom."""

	@script(gestures=[
		"kb:leftArrow", "kb:rightArrow", "kb:control+leftArrow",
		"kb:control+rightArrow", "kb:home", "kb:end",
		"kb:upArrow", "kb:downArrow",
		"kb:backspace", "kb:delete", "kb:control+backspace", "kb:control+delete",
	])
	def script_zoomCaret(self, gesture):
		gesture.send()

	@script(gesture="kb:control+a")
	def script_selectAllZoom(self, gesture):
		gesture.send()
		core.callLater(80, lambda: ui.message("Tudo selecionado"))


# Os anúncios do Zoom terminam em dois espaços; alguns vêm em inglês.
_ZOOM_WORDS = {"space": "espaço", "new line": "nova linha", "espaço": "espaço", "nova linha": "nova linha"}


def _filterZoomAnnouncement(sequence):
	"""Relê o anúncio do Zoom como o NVDA leria: letra soletrada, com tom
	de maiúscula, e pontuação pelo nome."""
	try:
		texts = [item for item in sequence if isinstance(item, str)]
		if not texts or not isinstance(api.getFocusObject(), _ZoomMessageBox):
			return sequence
		# Caracteres invisíveis (espaço de largura zero) que o Zoom põe no
		# texto: não devem ser falados.
		sequence = [item.replace("\u200b", "") if isinstance(item, str) else item for item in sequence]
		texts = [item for item in sequence if isinstance(item, str)]
		if len(texts) != 1 or not texts[0].endswith("  "):
			return sequence
		text = texts[0].replace("​", "").strip()
		if text.lower() in _ZOOM_WORDS:
			return [_ZOOM_WORDS[text.lower()]]
		if len(text) != 1:
			return sequence
		if not text.isalnum():
			# Pontuação vai pelo nome; em modo de caractere ela era soletrada
			# ("p o n t o") ou nem falava.
			return [characterProcessing.processSpeechSymbol(languageHandler.getLanguage(), text)]
		result = [CharacterModeCommand(True), text, CharacterModeCommand(False)]
		if text.isupper():
			synth = synthDriverHandler.getSynth().name
			offset = config.conf["speech"][synth]["capPitchChange"]
			if offset:
				result = [PitchCommand(offset=offset)] + result[:2] + [PitchCommand()] + result[2:]
		return result
	except Exception:
		log.error("appModule zoom: falha ao tratar o anúncio do Zoom", exc_info=True)
		return sequence


# Registrado uma vez só: o Zoom tem vários processos msedgewebview2.
filter_speechSequence.register(_filterZoomAnnouncement)


# Itens da lista de conversas: o nome termina em ", 4 de 87, ..., Nível 1".
_CONVERSATION_RE = re.compile(r", \d+ de \d+,.*Nível \d+$")


def _conversationKey(name: str) -> str:
	"""Parte do nome que não muda com a posição, rascunho ou não lidas."""
	parts = re.split(r", \d+ de \d+,", name or "")[0].split(", ")
	return ", ".join(parts[:2])


def _isConversationListTop(obj) -> bool:
	try:
		return (obj.name or "").startswith("Chat, ") and "Use a tecla de seta" in obj.name
	except Exception:
		return False


class _ConversationItem(NVDAObject):
	@script(gesture="kb:enter")
	def script_openConversation(self, gesture):
		position = re.search(r", (\d+) de \d+,", self.name or "")
		self.appModule._lastConversationPosition = int(position.group(1)) if position else None
		self.appModule._lastConversationKey = _conversationKey(self.name)
		gesture.send()
		appModule = self.appModule
		core.callLater(900, appModule._afterOpenConversation)


def _isWhatsAppProcess(processID) -> bool:
	"""True se o processo pertence ao pacote do WhatsApp Desktop."""
	kernel32 = ctypes.WinDLL("kernel32")
	kernel32.OpenProcess.restype = wintypes.HANDLE
	kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
	kernel32.GetPackageFullName.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.UINT), wintypes.LPWSTR]
	kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
	handle = kernel32.OpenProcess(0x1000, False, processID)  # consulta limitada
	if not handle:
		return False
	try:
		length = wintypes.UINT(256)
		name = ctypes.create_unicode_buffer(256)
		if kernel32.GetPackageFullName(handle, ctypes.byref(length), name) != 0:
			return False
		return "whatsappdesktop" in name.value.lower()
	finally:
		kernel32.CloseHandle(handle)


def getAppNameFromHost(processId: int) -> str:
	"""Mesmo papel do módulo msedgewebview2 que já vem no NVDA, que este
	arquivo substitui: cada app que usa o WebView2 (busca do Windows,
	WhatsApp, Outlook...) recebe o módulo do próprio app. Sem isso a busca
	do Windows perdia a proteção do NVDA e o foco pulava para a página de
	resultados, em modo de navegação, comendo as letras digitadas. Só o
	Zoom fica com este módulo (LookupError = o NVDA usa msedgewebview2)."""
	parentProcessId = appModuleHandler.getWmiProcessInfo(processId).parentProcessId
	if not parentProcessId:
		raise LookupError
	name = appModuleHandler.getAppNameFromProcessID(parentProcessId)
	if name.lower() in ("zoom", "msedgewebview2"):
		raise LookupError
	return name


class AppModule(CoreAppModule):

	scriptCategory = SCRCAT_ZOOM_CHAT

	def __new__(cls, processID, appName=None):
		# Este arquivo também é carregado para o WhatsApp Desktop, que usa o
		# mesmo msedgewebview2.exe: nesse caso entrega o módulo do whatsAppNG.
		if cls is AppModule and _isWhatsAppProcess(processID):
			try:
				from appModules import whatsapp_root
				if getattr(whatsapp_root, "SUPPORTS_WEBVIEW2", False):
					return whatsapp_root.AppModule(processID, appName)
			except ImportError:
				pass  # sem o whatsAppNG instalado
			except Exception:
				log.error("appModule zoom: falha ao carregar o whatsAppNG", exc_info=True)
		return super().__new__(cls, processID, appName)

	# Fronteira "primeira mensagem não lida" mais recente conhecida nesta
	# conversa, como (indexInGroup, similarItemsInGroup) - ver
	# _recordUnreadBoundary/_isUnreadByBoundary logo abaixo. None até o
	# primeiro Ctrl+Shift+U/NVDA+Shift+N bem-sucedido.
	_unreadBoundaryIndex = None
	_unreadBoundaryTotal = None

	# NOTA IMPORTANTE (2026-08-26): cheguei a colocar o guard de
	# _isZoomWorkplaceWindow() aqui, sobrescrevendo getScript(). Isso
	# quebrou TODOS os comandos: getScript() é chamado de forma síncrona
	# na própria thread do hook de teclado do Windows (winInputHook, não
	# a thread principal do NVDA - o NVDA precisa decidir instantaneamente
	# se "engole" a tecla), e api.getForegroundObject().name dispara uma
	# chamada COM/IAccessible2 que só é válida na thread principal. O log
	# mostrou "accRole failed: ...interface marshalled para um outro
	# thread" (RPC_E_WRONG_THREAD) toda vez que um comando nosso era
	# pressionado, o que fazia _isZoomWorkplaceWindow() cair no
	# `except Exception: return False` e getScript() devolver None -
	# ou seja, o próprio guard se autodesarmava sempre. Por isso o guard
	# agora fica DENTRO de cada script_* (ver _guardZoomOnly logo abaixo)
	# - o corpo de um script já roda enfileirado na thread principal
	# (é por isso que sempre foi seguro ler propriedades de objetos de
	# acessibilidade lá dentro, ao longo de todo este arquivo), então
	# chamar api.getForegroundObject() ali não tem esse problema.

	_lastConversationPosition = None
	_lastConversationKey = None

	def _afterOpenConversation(self) -> None:
		"""Se o Enter não levou à caixa de mensagem (conversa já aberta),
		vai até ela com o atalho Alt+Shift+E do Zoom."""
		obj = api.getFocusObject()
		if "mensagem de chat rápida" in (getattr(obj, "name", "") or "").lower():
			_sendKeys("escape")
			core.callLater(400, lambda: _sendKeys("alt+shift+e"))
		elif _isConversationListTop(obj):
			_sendKeys("alt+shift+e")
			core.callLater(500, self._afterComposerAttempt)

	def _afterComposerAttempt(self) -> None:
		"""Canais em que não se escreve não têm caixa de mensagem: leva às
		mensagens, como o Control+Shift+U."""
		if not _isConversationListTop(api.getFocusObject()) or self._unreadBusy():
			return
		self._unreadBusyUntil = time.monotonic() + 2.5
		_mute()
		self._focusMessageListFallback()
		core.callLater(250, self._afterEscapingForFocusList)

	_unreadBusyUntil = 0.0

	def _unreadBusy(self) -> bool:
		"""Um pulo para as não lidas já está em andamento (por exemplo o
		automático ao abrir um canal só de leitura)."""
		return time.monotonic() < self._unreadBusyUntil

	@script(
		description="Vai para a lista de conversas, voltando à última conversa aberta",
		gesture="kb:control+l",
	)
	def script_conversationList(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		self._restoreStart = _gestureIds(gesture)
		gesture.send()
		core.callLater(500, self._restoreConversation)

	_moving = False

	def _startMove(self, item, gesture, direction, count=None, stopAt=None, label="", edge="", patient=False, limit=60):
		"""Anda pela lista de mensagens com a seta, em silêncio, até contar
		count mensagens, achar stopAt ou não andar mais. Qualquer tecla
		interrompe e fala onde parou."""
		if _passToBrowseMode(item, gesture):
			return
		if self._moving:
			return
		self._moving = True
		self._move = dict(direction=direction, remaining=count, stopAt=stopAt, label=label,
			edge=edge, patient=patient, limit=limit, done=0, resends=0,
			start=_gestureIds(gesture), last=api.getFocusObject())
		inputCore.decide_executeGesture.register(self._cancelMove)
		self._moveStep()

	def _moveStep(self) -> None:
		m = self._move
		if not self._moving:
			return
		if m["remaining"] == 0 or m["done"] >= m["limit"]:
			self._endMove(m["label"])
			return
		_mute()
		before = _messageKey(api.getFocusObject())
		_sendKeys("downArrow" if m["direction"] > 0 else "upArrow")
		core.callLater(30, lambda: self._checkMove(before, 0))

	def _checkMove(self, before, waits: int) -> None:
		m = self._move
		if not self._moving:
			return
		obj = api.getFocusObject()
		if _messageKey(obj) == before:
			# Não andou ainda: o Zoom pode estar carregando mais mensagens.
			# Muito paciente só no Control+Home: o Zoom demora para carregar
			# as mensagens mais antigas.
			patience = {True: 24, False: 8, "muito": 50}[m["patient"]]
			if waits < patience:
				core.callLater(30, lambda: self._checkMove(before, waits + 1))
				return
			if m["patient"] and m["resends"] < (3 if m["patient"] == "muito" else 2):
				m["resends"] += 1
				self._moveStep()
				return
			self._endMove(m["label"] or m["edge"])
			return
		try:
			role = obj.role
		except Exception:
			# O UIA às vezes falha ao ler um objeto que acabou de mudar:
			# espera o foco assentar em vez de interromper a caminhada.
			if waits < 50:
				core.callLater(30, lambda: self._checkMove(before, waits + 1))
				return
			role = None
		if role not in MESSAGE_ITEM_ROLES:
			# Saiu da lista: passou da última mensagem para a caixa de
			# mensagem, ou o Zoom recarregou a lista e o foco caiu na página.
			self._backToList(m["last"], m["label"] or m["edge"])
			return
		m["last"] = obj
		m["resends"] = 0
		m["done"] += 1
		if m["remaining"] is not None:
			m["remaining"] -= 1
		if m["stopAt"] is not None and m["stopAt"](getattr(obj, "name", "")):
			self._endMove("")
			return
		self._moveStep()

	def _backToList(self, last, announcement: str) -> None:
		self._moving = False
		try:
			last.setFocus()
		except Exception:
			pass
		core.callLater(250, lambda: self._afterBackToList(announcement))

	def _afterBackToList(self, announcement: str) -> None:
		if getattr(api.getFocusObject(), "role", None) not in MESSAGE_ITEM_ROLES:
			target = self._findMessageList()
			try:
				target.setFocus()
			except Exception:
				pass
			announcement = "O Zoom recarregou a lista. Use as setas"
		self._finishMove(announcement)

	def _cancelMove(self, gesture=None) -> bool:
		if not self._moving:
			return True
		if _isOwnRepeat(gesture, self._move.get("start")):
			# Modificador sozinho passa; repetição da própria tecla é descartada.
			return getattr(gesture, "isModifier", False) or gesture is None
		# Tecla do usuário: para a caminhada e deixa a tecla agir normalmente
		# (antes ela era descartada e o usuário tinha de apertar de novo).
		log.info("appModule zoom: caminhada parada por %r" % (_gestureIds(gesture),))
		self._moving = False
		queueHandler.queueFunction(queueHandler.eventQueue, self._stopQuietly)
		return True

	def _stopQuietly(self) -> None:
		inputCore.decide_executeGesture.unregister(self._cancelMove)
		_unmute()

	def _endMove(self, announcement: str) -> None:
		self._moving = False
		self._finishMove(announcement)

	def _finishMove(self, announcement: str) -> None:
		inputCore.decide_executeGesture.unregister(self._cancelMove)
		_unmute()
		if announcement:
			ui.message(announcement)
		obj = api.getFocusObject()
		if obj is not None:
			speech.speakObject(obj, controlTypes.OutputReason.FOCUS)

	_restoring = False

	def _restoreConversation(self) -> None:
		"""Volta à última conversa aberta com Enter, descendo desde o topo
		com a fala desligada. (Procurar o item pela árvore travava o NVDA
		por 1 s e o Zoom não aceitava o foco direto.)"""
		position = self._lastConversationPosition
		# Só age se o foco ainda estiver no topo da lista.
		if self._restoring or not position or position > 30 or not _isConversationListTop(api.getFocusObject()):
			log.info("appModule zoom: Ctrl+L sem volta (voltando=%s, posição=%r, foco=%r)" % (
				self._restoring, position, getattr(api.getFocusObject(), "name", None)))
			return
		self._startStepping(position)

	def _startStepping(self, position: int, key: str = None) -> None:
		self._stepKey = key or self._lastConversationKey
		self._restoring = True
		inputCore.decide_executeGesture.register(self._cancelRestore)
		_mute()
		self._stepToConversation(1, position + 10)

	def _cancelRestore(self, gesture=None) -> bool:
		"""Uma tecla do usuário para a busca e age normalmente."""
		if not self._restoring:
			return True
		if _isOwnRepeat(gesture, getattr(self, "_restoreStart", None)):
			return getattr(gesture, "isModifier", False) or gesture is None
		log.info("appModule zoom: volta à conversa parada por %r" % (_gestureIds(gesture),))
		self._restoring = False
		queueHandler.queueFunction(queueHandler.eventQueue, self._reportStopped)
		return True

	def _reportStopped(self) -> None:
		inputCore.decide_executeGesture.unregister(self._cancelRestore)
		_unmute()

	def _endRestore(self, announcement: str) -> None:
		self._restoring = False
		inputCore.decide_executeGesture.unregister(self._cancelRestore)
		_unmute()
		ui.message(announcement)

	def _stepToConversation(self, step: int, limit: int) -> None:
		if not self._restoring:
			return
		_sendKeys("downArrow")
		core.callLater(100, lambda: self._checkConversation(step, limit))

	def _checkConversation(self, step: int, limit: int) -> None:
		if not self._restoring:
			return
		try:
			name = api.getFocusObject().name or ""
		except Exception:
			name = ""
		if _conversationKey(name) == getattr(self, "_stepKey", self._lastConversationKey):
			self._endRestore(name)
		elif step < limit:
			self._stepToConversation(step + 1, limit)
		else:
			# Não achou: volta ao topo em vez de deixar o usuário no meio.
			_sendKeys("control+l")
			core.callLater(400, lambda: self._restoring and self._endRestore("Última conversa não encontrada"))

	def _isChatToolbar(self, obj) -> bool:
		try:
			if obj.role != Role.TOOLBAR:
				return False
			text = f"{obj.name or ''} {obj.description or ''}".lower()
		except Exception:
			return False
		return "opções de chat" in text or "chat options" in text

	def _findChatToolbar(self):
		"""A barra é filha direta do marco (landmark) do painel da conversa,
		o mesmo que contém a caixa de mensagem e as mensagens."""
		node = api.getFocusObject()
		document = None
		for _ in range(30):
			if node is None:
				break
			if node.role == Role.LANDMARK:
				for child in node.children:
					if self._isChatToolbar(child):
						return child
			if node.role == Role.DOCUMENT:
				document = node
				break
			node = node.parent
		if document is None:
			return None
		# Fora do painel (ex: lista de conversas): desce só pelos contêineres.
		queue = collections.deque([(document, 0)])
		visited = 0
		while queue and visited < 200:
			current, depth = queue.popleft()
			for child in current.children:
				visited += 1
				if self._isChatToolbar(child):
					return child
				if depth < 4 and child.role in (Role.SECTION, Role.LANDMARK, Role.PROPERTYPAGE):
					queue.append((child, depth + 1))
		return None

	@script(
		description="Vai para a barra de ferramentas da conversa aberta (de novo: volta à caixa de mensagem)",
		gesture="kb:NVDA+control+shift+b",
	)
	def script_chatToolbar(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		ancestor = api.getFocusObject()
		for _ in range(5):
			if ancestor is None:
				break
			if self._isChatToolbar(ancestor):
				_sendKeysWhenReleased("alt+shift+e")
				return
			ancestor = ancestor.parent
		toolbar = self._findChatToolbar()
		if toolbar is None:
			log.info("appModule zoom: barra de ferramentas da conversa não encontrada")
			ui.message("Barra da conversa não encontrada")
			return
		# Na barra só um item aceita o foco por vez (o último usado).
		target = next((c for c in _iterDescendants(toolbar, maxNodes=60)
			if controlTypes.State.FOCUSABLE in c.states), toolbar)
		target.setFocus()

	# True depois que a seta direita expande uma conversa: só então a seta
	# esquerda numa resposta sai procurando a mensagem principal.
	_threadExpanded = False
	_climbing = False

	def _waitThenRestore(self, obj, attempt: int = 0) -> None:
		# O Zoom leva um tempo variável para jogar o foco na caixa de
		# resposta; devolver o foco antes disso não adianta.
		if not _isEditableTextField(api.getFocusObject()) and attempt < 15:
			core.callLater(100, lambda: self._waitThenRestore(obj, attempt + 1))
			return
		try:
			obj.setFocus()
		except Exception:
			log.error("appModule zoom: falha ao voltar para a mensagem expandida", exc_info=True)
		core.callLater(300, self._reportExpanded)

	def _reportExpanded(self) -> None:
		_unmute()
		label = getattr(self, "_repliesLabel", "") or "Respostas"
		message = (f"{label} expandida" if label.startswith("1 ") else f"{label} expandidas") if label[:1].isdigit() else "Respostas expandidas"
		if _isEditableTextField(api.getFocusObject()):
			message += ". O foco ficou na caixa de resposta"
		ui.message(message)

	def chooseNVDAObjectOverlayClasses(self, obj, clsList):
		super().chooseNVDAObjectOverlayClasses(obj, clsList)
		if _isZoomMessageBox(obj):
			clsList.insert(0, _ZoomMessageBox)
		elif _isRecordingButton(obj):
			clsList.insert(0, _RecordingButton)
		if not _isZoomWorkplaceWindow():
			return
		if _CONVERSATION_RE.search(obj.name or ""):
			clsList.insert(0, _ConversationItem)
		# No Zoom, documentos novos (ex: depois do Ctrl+L) já começam em
		# modo de foco; NVDA+Espaço continua alternando.
		self.disableBrowseModeByDefault = True
		# Só as caixas de mensagem (nova/resposta/edição) são
		# multilinha - o campo "Pesquisar mensagens" e outros campos de
		# busca não são, então não são afetados por esta troca.
		try:
			isEditText = obj.role == Role.EDITABLETEXT
			isMultiline = controlTypes.State.MULTILINE in obj.states
		except Exception:
			isEditText = isMultiline = False
		# A caixa "Responder para..." fica de fora: nela o cursor da
		# leitura pela tela nao anda e cada seta falava "em branco".
		try:
			isReplyBox = (obj.name or "").lower().startswith(("responder", "reply"))
		except Exception:
			isReplyBox = False
		if isEditText and isMultiline and not isReplyBox:
			clsList.insert(0, _DisplayModelEditableText)
		# Só os itens da lista de HISTÓRICO DE MENSAGENS (não a lista de
		# conversas, que usa o mesmo papel) recebem o anúncio de anexo -
		# ver _isInMessageHistoryList.
		try:
			isMessageItem = obj.role in MESSAGE_ITEM_ROLES
		except Exception:
			isMessageItem = False
		if isMessageItem and (_looksLikeMessageItem(obj) or _isInMessageHistoryList(obj)):
			clsList.insert(0, _MessageListItem)

	@script(
		description="Responde à mensagem focada/selecionada no chat",
		gesture="kb:NVDA+shift+r",
	)
	def script_replyToMessage(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		container = _getMessageContainer()
		target = _findControl(container, REPLY_KEYWORDS, roles={Role.BUTTON, Role.MENUITEM})
		if target is None:
			log.info(
				f"appModule zoom: botão Responder não encontrado a partir de {container!r}"
			)
			ui.message("Opção de responder não encontrada. Use NVDA+Shift+I para depurar.")
			return
		try:
			_doAction(target)
			ui.message("Respondendo mensagem")
		except Exception:
			log.error("appModule zoom: falha ao ativar o botão Responder", exc_info=True)
			ui.message("Não foi possível responder automaticamente")

	@script(
		description="Foca a última mensagem lida da conversa atual (ou a lista, se não houver mensagens não lidas)",
		gesture="kb:control+shift+u",
	)
	def script_focusMessageList(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		if self._unreadBusy():
			# Já está indo para as não lidas: um segundo pulo junto fazia
			# dizer "Primeira não lida" e logo depois "Nenhuma não lida".
			return
		self._unreadBusyUntil = time.monotonic() + 2.5
		# O atalho nativo do Zoom (Ctrl+Shift+U) não move o foco de
		# forma confiável - então "tomamos" essa combinação para o
		# nosso próprio appModule (nada se perde, já que o Zoom não
		# fazia nada útil com ela). Em vez de navegar pela árvore de
		# acessibilidade (frágil neste app), reaproveitamos o atalho
		# nativo Alt+N (o mesmo do NVDA+Shift+N, já confirmado
		# confiável) para pular para a primeira mensagem NÃO lida e, se
		# achou uma, subimos uma vez com Seta para cima para ficar
		# exatamente na ÚLTIMA mensagem LIDA - um passo antes da
		# fronteira.
		before = api.getFocusObject()
		if _isEditableTextField(before) or not _isMessageListContext(before):
			# Confirmado em log (2026-08-26): o Alt+N simulado só pula
			# para a mensagem não lida da conversa ATUAL quando o foco
			# já está dentro da lista de mensagens dessa conversa. A
			# partir de QUALQUER outro lugar - a caixa de mensagem (bug
			# do "Ñ", ver _isEditableTextField) OU, mais surpreendente,
			# a lista de CONVERSAS na barra lateral - simular Alt+N faz
			# o Zoom trocar de CONVERSA (pula para a próxima conversa
			# não lida) em vez de pular dentro da conversa atual. Isso
			# fazia o comando "se perder": ou inseria "Ñ", ou levava
			# para uma conversa totalmente diferente. Correção: primeiro
			# foca com segurança a lista de mensagens da conversa ATUAL
			# (mesma busca do fallback de sempre) e só then, já em
			# contexto seguro, tenta o pulo para a última lida - em vez
			# de simplesmente desistir e focar a lista "pelada" sem
			# mensagem nenhuma.
			_mute()
			self._focusMessageListFallback()
			core.callLater(250, self._afterEscapingForFocusList)
			return
		beforeKey = (getattr(before, "name", None), getattr(before, "role", None))
		_sendKeys("alt+n")
		core.callLater(400, lambda: self._afterJumpForFocusList(beforeKey))

	def _afterEscapingForFocusList(self):
		_unmute()
		before = api.getFocusObject()
		if before is None or not _isMessageListContext(before):
			# _focusMessageListFallback já avisou o problema (lista não
			# encontrada) - nada mais a fazer.
			self._unreadBusyUntil = 0.0
			return
		beforeKey = (getattr(before, "name", None), getattr(before, "role", None))
		_sendKeys("alt+n")
		core.callLater(400, lambda: self._afterJumpForFocusList(beforeKey))

	def _recordUnreadBoundary(self, obj) -> None:
		"""Grava a posição de obj (a primeira mensagem NÃO lida, achada via
		Alt+N nativo) como a fronteira usada por _isUnreadByBoundary para
		anunciar "Não lida" durante navegação normal por seta. Só usa o
		posinset/setsize que o NVDA já calcula - nenhuma busca extra."""
		try:
			info = obj.positionInfo
			index = info.get("indexInGroup")
			total = info.get("similarItemsInGroup")
		except Exception:
			return
		if index and total:
			self._unreadBoundaryIndex = index
			self._unreadBoundaryTotal = total

	def _afterJumpForFocusList(self, beforeKey):
		after = api.getFocusObject()
		afterKey = (getattr(after, "name", None), getattr(after, "role", None))
		if afterKey != beforeKey:
			# Havia mensagem(ns) não lida(s): Alt+N pulou para a
			# primeira delas - avisa quantas são (calculado a partir da
			# posição/total que o NVDA já expõe para essa mensagem, sem
			# busca extra), grava essa posição como a fronteira "não lida"
			# conhecida (ver _isUnreadByBoundary, usada pela navegação
			# normal por seta) e sobe uma vez para ficar na última
			# mensagem LIDA.
			self._recordUnreadBoundary(after)
			# Fica na primeira não lida (antes subia para a última lida, o
			# que confundia).
			self._unreadBusyUntil = 0.0
			self._announceUnread(after)
			return
		# Sem mensagens não lidas (Alt+N não moveu o foco): a "última
		# lida" é simplesmente a mensagem mais recente (o fim) da
		# conversa. Como o foco já está confirmado dentro da lista de
		# mensagens neste ponto (script_focusMessageList/
		# _afterEscapingForFocusList só chegam até aqui depois de
		# garantir isso), pula direto para lá com a tecla nativa Fim -
		# padrão ARIA listbox, mesmo tipo de navegação nativa por teclado
		# que já sustenta seta cima/baixo nesta lista - em vez de só focar
		# a lista "pelada" como antes (que não pousava em mensagem
		# nenhuma). Best-effort: ainda sem confirmação em log de que o
		# Zoom trata Fim aqui; se não pousar corretamente, revisar com um
		# log usando NVDA+Shift+I logo depois.
		self._unreadBoundaryIndex = None
		self._unreadBoundaryTotal = None
		_sendKeys("end")
		self._unreadBusyUntil = 0.0
		core.callLater(300, lambda: ui.message("Nenhuma não lida"))

	def _focusAfterStop(self) -> None:
		buttons = self._findRecordingControls() or []
		for button in buttons:
			if (button.description or "").strip().lower() == "reproduzir":
				button.setFocus()
				core.callLater(250, lambda: ui.message("Gravação parada. Tab para Enviar ou Cancelar"))
				return

	def _findRecordingControls(self):
		"""Botões de uma gravação já começada (Parar) ou pendente
		(Reproduzir/Enviar), procurados no painel da conversa."""
		toolbar = self._findChatToolbar()
		panel = getattr(toolbar, "parent", None)
		if panel is None:
			return None
		queue = collections.deque([panel])
		visited = 0
		while queue and visited < 600:
			current = queue.popleft()
			try:
				children = current.children
			except Exception:
				continue
			for child in children:
				visited += 1
				if getattr(child, "role", None) == Role.LIST:
					continue
				if _isRecordingButton(child):
					group = _recordingButtons(child)
					return group or None
				queue.append(child)
		return None

	def _findComposerMoreButton(self):
		"""Botão "Mais" da barra de criação de mensagens, achado pelo painel
		da conversa. A busca antiga, a partir de uma mensagem, vasculhava a
		tela inteira e travava o NVDA por 8 a 9 segundos."""
		toolbar = self._findChatToolbar()
		panel = getattr(toolbar, "parent", None)
		if panel is not None:
			queue = collections.deque([panel])
			visited = 0
			while queue and visited < 600:
				current = queue.popleft()
				try:
					children = current.children
				except Exception:
					continue
				for child in children:
					visited += 1
					role = getattr(child, "role", None)
					if role == Role.LIST:
						continue
					if role == Role.TOOLBAR and "criação de mensagens" in (child.name or "").lower():
						for button in _iterDescendants(child, maxNodes=40):
							if getattr(button, "role", None) == Role.BUTTON and (button.name or "").strip().lower() in MORE_KEYWORDS:
								return button
					queue.append(child)
		# Plano B, só onde a busca antiga é rápida: dentro da caixa de mensagem.
		if _isEditableTextField(api.getFocusObject()):
			return _searchOutwardFromFocus(MORE_KEYWORDS, roles={Role.BUTTON})
		return None

	def _findMessageList(self):
		"""Lista "Histórico de mensagens" da conversa aberta, achada pelo
		painel da conversa (o mesmo da barra), sem entrar em outras listas."""
		fast = _uiaFindMessageList()
		if fast is not None:
			return fast
		toolbar = self._findChatToolbar()
		panel = getattr(toolbar, "parent", None)
		if panel is None:
			return None
		keywords = [k.lower() for k in MESSAGE_LIST_KEYWORDS]
		queue = collections.deque([panel])
		visited = 0
		while queue and visited < 400:
			current = queue.popleft()
			try:
				children = current.children
			except Exception:
				continue
			for child in children:
				visited += 1
				role = getattr(child, "role", None)
				if role == Role.LIST:
					if any(k in (child.name or "").lower() for k in keywords):
						return child
					continue
				queue.append(child)
		return None

	def _focusMessageListFallback(self):
		target = self._findMessageList()
		if target is not None:
			try:
				target.setFocus()
				return
			except Exception:
				log.debugWarning("appModule zoom: falha ao focar a lista pelo painel", exc_info=True)
		if self._findChatToolbar() is not None:
			# Painel da conversa achado e sem lista de mensagens (conversa
			# vazia, por exemplo): a busca antiga só travaria o NVDA (10 s).
			log.info("appModule zoom: lista de mensagens não encontrada no painel")
			_unmute()
			ui.message("Lista de mensagens não encontrada")
			return
		self._focusMessageListByOldSearch()

	def _focusMessageListByOldSearch(self):
		# Busca "em anel" a partir do foco, pois a lista pode ser
		# ancestral do foco atual (se já dentro de uma mensagem) ou
		# próxima dele. maxDepth bem maior aqui: a partir de uma caixa
		# de resposta/edição a lista pode estar muitos níveis acima na
		# árvore do Chromium, mas subir por .parent sem olhar irmãos
		# continua barato mesmo em profundidade alta.
		target = _searchOutwardFromFocus(MESSAGE_LIST_KEYWORDS, roles={Role.LIST}, maxDepth=60)
		if target is None:
			# Confirmado no log: a partir de dentro da caixa de resposta,
			# a busca "em anel" completa (última etapa de
			# _searchOutwardFromFocus, que enumera irmãos via .children)
			# podia travar ~6-7s e ainda assim não achar a lista - a
			# caixa de edição parece ficar num ramo da árvore de onde
			# subir por ancestrais nunca alcança a lista. Como último
			# recurso, busca uma vez só a partir da janela do Zoom
			# inteira: mais lento na pior hipótese, mas só roda quando os
			# passos rápidos já falharam, e exigir role=LIST + o nome
			# "Histórico de mensagens do chat" torna um falso positivo
			# bem improvável.
			foreground = api.getForegroundObject()
			target = _findControl(foreground, MESSAGE_LIST_KEYWORDS, roles={Role.LIST}, maxNodes=2000)
		if target is None:
			log.info("appModule zoom: lista de histórico de mensagens não encontrada")
			ui.message("Lista de mensagens não encontrada. Use NVDA+Shift+I para depurar.")
			return
		try:
			target.setFocus()
		except Exception:
			log.error("appModule zoom: falha ao focar a lista de mensagens", exc_info=True)
			ui.message("Não foi possível focar a lista de mensagens")

	@script(
		description="Vai para o início das mensagens não lidas na conversa atual",
		gesture="kb:NVDA+shift+n",
	)
	def script_jumpToUnread(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		# Reaproveita o atalho nativo do Zoom (Alt+N), que já funciona
		# corretamente, só para ter uma tecla consistente com os demais
		# comandos deste appModule. Alt+N não dá nenhum retorno próprio
		# quando não há mensagens não lidas (o foco simplesmente não se
		# move) - por isso comparamos o foco antes/depois e avisamos
		# nesse caso.
		before = api.getFocusObject()
		if _isEditableTextField(before):
			# Mesmo problema do Ctrl+Shift+U (ver script_focusMessageList):
			# a partir da caixa de mensagem, o Alt+N simulado insere "Ñ"
			# no campo em vez de mudar o foco. Não tenta.
			ui.message("Não é possível ir para não lidas a partir da caixa de mensagem")
			return
		beforeKey = (getattr(before, "name", None), getattr(before, "role", None))
		_sendKeys("alt+n")
		core.callLater(400, lambda: self._checkJumpedToUnread(beforeKey))

	def _checkJumpedToUnread(self, beforeKey):
		after = api.getFocusObject()
		afterKey = (getattr(after, "name", None), getattr(after, "role", None))
		if afterKey == beforeKey:
			ui.message("Nenhuma mensagem não lida nesta conversa")
			return
		# Achou mensagem(ns) não lida(s) - grava a posição como a
		# fronteira "não lida" conhecida (ver _isUnreadByBoundary), do
		# mesmo jeito que Ctrl+Shift+U faz.
		self._recordUnreadBoundary(after)
		self._announceUnread(after)

	def _announceUnread(self, first) -> None:
		count = _unreadCountBelow(first)
		if count == 1:
			ui.message("Primeira não lida, 1 mensagem")
		elif count:
			ui.message(f"Primeira não lida, {count} mensagens a partir desta")
		else:
			ui.message("Primeira não lida")

	@script(
		description="Abre a opção de anexar arquivo (botão Mais > Anexar arquivo)",
		gesture="kb:NVDA+shift+a",
	)
	def script_attachFile(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		self._attachFile(0)

	def _attachFile(self, attempt: int) -> None:
		# "Anexar arquivo" só existe na árvore de acessibilidade depois
		# de abrir o painel do botão "Mais" na barra de criação de
		# mensagens - por isso isto é feito em duas etapas. O botão
		# "Mais" pode estar acima OU abaixo do foco atual dependendo de
		# onde o usuário está (caixa de mensagem nova vs. resposta em
		# thread), por isso a busca "em anel" a partir do foco.
		moreButton = self._findComposerMoreButton()
		if moreButton is None and attempt == 0:
			# Fora da caixa de mensagem (lista, documento) o botão "Mais"
			# não é achado: vai para a caixa de mensagem e tenta de novo.
			log.info("appModule zoom: botão 'Mais' não encontrado; indo para a caixa de mensagem")
			_sendKeysWhenReleased("alt+shift+e")
			core.callLater(700, lambda: self._attachFile(1))
			return
		if moreButton is None:
			log.info("appModule zoom: botão 'Mais' não encontrado")
			ui.message("Opção de anexar não encontrada. Use NVDA+Shift+I para depurar.")
			return
		try:
			_press(moreButton)
		except Exception:
			log.error("appModule zoom: falha ao ativar o botão Mais", exc_info=True)
			ui.message("Não foi possível abrir o menu de opções de mensagem")
			return
		core.callLater(400, lambda: self._waitPanelThenAttach(0))

	def _waitPanelThenAttach(self, attempt: int) -> None:
		focus = api.getFocusObject()
		inPanel = getattr(focus, "role", None) == Role.EDITABLETEXT and not _isZoomMessageBox(focus)
		if not inPanel and attempt < 8:
			core.callLater(150, lambda: self._waitPanelThenAttach(attempt + 1))
			return
		self._activateAttachFileButton()

	def _activateAttachFileButton(self):
		# Ao ativar "Mais", o Zoom abre um painel e move o foco para
		# dentro dele (ex: uma caixa de busca) - então buscar "em anel"
		# a partir do novo foco é rápido, pois "Anexar arquivo" fica
		# bem perto (ao contrário de buscar a partir da janela toda).
		if _isUIAObject(api.getFocusObject()):
			_mute()
			_sendKeys("tab")
			core.callLater(250, lambda: self._stepToAttach(0))
			return
		target = _searchOutwardFromFocus(ATTACH_KEYWORDS, roles={Role.BUTTON})
		if target is None:
			_logFocusForDebug("botão Anexar arquivo não encontrado após abrir 'Mais'")
			ui.message("Botão de anexar não encontrado no menu Mais. Use NVDA+Shift+I para depurar.")
			return
		try:
			if _isUIAObject(target):
				ui.message("Anexar arquivo")
				_press(target)
				core.callLater(700, lambda: self._focusAttachSubmenu(target, 1))
				return
			_press(target)
			ui.message("Anexar arquivo")
		except Exception:
			log.error("appModule zoom: falha ao ativar o botão Anexar arquivo", exc_info=True)
			ui.message("Não foi possível abrir a opção de anexar")
			return
		# O Zoom abre em seguida uma lista com os tipos de anexo (do
		# computador, Google Drive etc.) que às vezes não é marcada de
		# forma a manter o NVDA em modo de foco automaticamente - força
		# o modo de foco para o usuário poder escolher o tipo com as
		# setas sem precisar apertar NVDA+Espaço manualmente.
		core.callLater(350, _forceFocusMode)

	def _stepToAttach(self, attempt: int) -> None:
		"""Pelo UIA: Tab leva ao primeiro item do painel Mais e a seta para
		baixo anda até "Anexar arquivo" (mesmo caminho do Gravar voz)."""
		focus = api.getFocusObject()
		_logFocusForDebug("anexar, passo %d" % attempt)
		if _matches(focus, [k.lower() for k in ATTACH_KEYWORDS], roles={Role.BUTTON}):
			# Caminho feito pelo usuário: Espaço expande "Anexar arquivo" e a
			# seta para baixo entra nas origens ("Seu computador", Dropbox...).
			# Pôr o foco direto no item fechava o submenu.
			_sendKeys("space")
			core.callLater(350, lambda: _sendKeys("downArrow"))
			core.callLater(700, self._checkAttachSource)
			return
		if attempt >= 10:
			_unmute()
			ui.message("Anexar arquivo não encontrado no menu Mais")
			return
		try:
			inSearch = focus.role == Role.EDITABLETEXT
		except Exception:
			inSearch = False
		# Na primeira abertura o painel demora e o Tab chega antes: o foco
		# fica no "Search" e a seta para baixo não sai dele.
		_sendKeys("tab" if inSearch else "downArrow")
		core.callLater(300 if inSearch else 200, lambda: self._stepToAttach(attempt + 1))

	def _checkAttachSource(self) -> None:
		focus = api.getFocusObject()
		_unmute()
		try:
			name = (focus.name or "").strip()
		except Exception:
			name = ""
		_logFocusForDebug("anexar, depois da seta para baixo")
		if name and len(name) <= 40 and any(k in name.lower() for k in ATTACH_SOURCE_KEYWORDS):
			ui.message("Anexar de: setas para escolher a origem, Enter para abrir")
			speech.speakObject(focus, controlTypes.OutputReason.FOCUS)
			return
		_sendKeysWhenReleased("alt+shift+e")
		ui.message("Tipos de anexo não encontrados. Voltei para a caixa de mensagem.")

	def _focusAttachSubmenu(self, target, attempt: int = 0) -> None:
		"""Pelo UIA o submenu com os tipos de anexo (computador, nuvem...) nem
		sempre recebe o foco. Confere onde o foco está; se não entrou no
		submenu, procura pelo nome os itens de origem do arquivo."""
		focus = api.getFocusObject()
		_logFocusForDebug("anexar, submenu (tentativa %d)" % attempt)
		try:
			focusName = (focus.name or "").strip().lower()
			focusRole = focus.role
		except Exception:
			focusName, focusRole = "", None
		if focusRole in _CLICKABLE_ROLES and focusName and "anexar arquivo" not in focusName \
				and len(focusName) <= 40 and any(k in focusName for k in ATTACH_SOURCE_KEYWORDS):
			core.callLater(300, _forceFocusMode)
			return
		item = None
		try:
			import UIAHandler
			from NVDAObjects.UIA import UIA
			client = UIAHandler.handler.clientObject
			root = client.ElementFromHandle(focus.windowHandle)
			# 30003 = tipo de controle; 50011 item de menu, 50007 item de
			# lista, 50000 botão; 4 = descendentes
			condition = client.CreateOrCondition(
				client.CreatePropertyCondition(30003, 50011),
				client.CreateOrCondition(
					client.CreatePropertyCondition(30003, 50007),
					client.CreatePropertyCondition(30003, 50000),
				),
			)
			elements = root.FindAll(4, condition)
			names = []
			for index in range(elements.Length if elements else 0):
				element = elements.GetElement(index)
				name = (element.CurrentName or "").strip()
				names.append(name)
				controlType = element.CurrentControlType
				if item is None and controlType in (50011, 50000) and len(name) <= 40 \
						and any(k in name.lower() for k in ATTACH_SOURCE_KEYWORDS):
					element = element.buildUpdatedCache(UIAHandler.handler.baseCacheRequest)
					item = UIA(windowHandle=focus.windowHandle, UIAElement=element)
			log.info("appModule zoom: itens visíveis (menu, lista, botão): %r" % ([n for n in names if n][:150],))
		except Exception:
			log.debugWarning("appModule zoom: busca do submenu de anexo falhou", exc_info=True)
		if item is None and attempt == 0:
			# Segunda tentativa: Enter no próprio "Anexar arquivo".
			try:
				target.setFocus()
			except Exception:
				pass
			core.callLater(150, lambda: _sendKeys("enter"))
			core.callLater(700, lambda: self._focusAttachSubmenu(target, 1))
			return
		if item is None:
			log.info("appModule zoom: submenu de anexo não encontrado")
			_sendKeysWhenReleased("alt+shift+e")
			ui.message("Tipos de anexo não encontrados. Voltei para a caixa de mensagem.")
			return
		log.info("appModule zoom: submenu de anexo, item %r" % (item.name,))
		item.setFocus()
		core.callLater(350, _forceFocusMode)

	@script(
		description="Ativa a gravação de mensagem de voz (botão Mais > Record voice > Iniciar gravação)",
		gesture="kb:NVDA+control+shift+v",
	)
	def script_startVoiceRecording(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		# Mesma estrutura em etapas do NVDA+Shift+A (anexar arquivo):
		# "Record voice" só existe na árvore de acessibilidade depois de
		# abrir o painel do botão "Mais" na barra de criação de
		# mensagens.
		# Gravação em andamento ou pendente: vai direto aos controles dela
		# em vez de abrir o menu de novo.
		existing = self._findRecordingControls()
		if existing is not None:
			descriptions = [(b.description or "").strip().lower() for b in existing]
			if "interromper gravação" in descriptions:
				target = existing[descriptions.index("interromper gravação")]
				message = "Gravando. Enter no Parar termina"
			elif "reproduzir" in descriptions:
				target = existing[descriptions.index("reproduzir")]
				message = "Gravação pendente. Tab para Enviar, Shift+Tab para Cancelar"
			else:
				target = None
			if target is not None:
				target.setFocus()
				core.callLater(250, lambda: ui.message(message))
				return
		# A sequência passa por vários botões; com a fala ligada o NVDA lia
		# todos eles e confundia. Só o resultado é falado.
		_mute()
		moreButton = self._findComposerMoreButton()
		if moreButton is None:
			log.info("appModule zoom: botão 'Mais' não encontrado (gravar voz)")
			self._recordingSay("Opção de gravar voz não encontrada. Use NVDA+Shift+I para depurar.")
			return
		try:
			_press(moreButton)
		except Exception:
			log.error("appModule zoom: falha ao ativar o botão Mais (gravar voz)", exc_info=True)
			self._recordingSay("Não foi possível abrir o menu de opções de mensagem")
			return
		core.callLater(400, self._activateRecordVoiceButton)

	def _activateRecordVoiceButton(self):
		# CONFIRMADO EM LOG (2026-09-02, duas vezes): a busca "em anel"
		# pela árvore (_searchOutwardFromFocus, mesma técnica usada com
		# sucesso pelo NVDA+Shift+A/"Anexar arquivo") NÃO encontra
		# "Record voice" a partir da caixa "Search" que abre com "Mais" -
		# e ainda custou ~1,5s fazendo isso (o NVDA chegou a acusar
		# "Potential freeze"/watchdog), mesmo com "Anexar arquivo" (item
		# vizinho, uma posição antes) funcionando com essa mesma técnica.
		# Já a navegação REAL por teclado - a mesma feita
		# manualmente nos logs - sempre alcança "Record voice" sem
		# problema: um Tab a partir da caixa "Search" leva a "Compose
		# with AI" (1º item), e Seta para baixo anda pelos itens
		# seguintes ("Anexar arquivo", "Record voice", "Gravar vídeo"...).
		# Por isso este passo simula essa mesma navegação em vez de
		# tentar achar o botão direto pela árvore - conferindo o NOME do
		# foco a cada passo (não um número fixo de Setas), para não
		# quebrar se o Zoom reordenar os itens do painel.
		self._waitPanelThenTab(0)

	def _waitPanelThenTab(self, attempt: int) -> None:
		focus = api.getFocusObject()
		inPanel = getattr(focus, "role", None) == Role.EDITABLETEXT and not _isZoomMessageBox(focus)
		if not inPanel and attempt < 8:
			core.callLater(150, lambda: self._waitPanelThenTab(attempt + 1))
			return
		if not inPanel:
			# O painel "Mais" abre com o foco na caixa de busca dele. Se o foco
			# está em outro lugar, o menu não abriu: andar com setas daqui
			# mexeria em outros menus do Zoom.
			_logFocusForDebug("menu Mais não abriu (gravar voz)")
			self._recordingSay("O menu Mais não abriu. Tente de novo.")
			return
		_sendKeys("tab")
		core.callLater(250, lambda: self._stepToRecordVoice(0))

	def _stepToRecordVoice(self, attempt: int, maxAttempts: int = 8) -> None:
		obj = api.getFocusObject()
		_logFocusForDebug("gravar voz, passo %d" % attempt)
		if _matches(obj, [k.lower() for k in RECORD_VOICE_KEYWORDS], roles={Role.BUTTON}):
			# Confirmado em log: um Enter NATIVO aqui (não doAction()) é
			# o que fecha o painel "Ações de composição" e devolve o foco
			# para a caixa de mensagem, de onde "Mic On"/"Iniciar
			# gravação" passa a ser alcançável por Tab (ver
			# _activateStartRecordingButton) - por isso simula a mesma
			# tecla em vez de doAction(), cujo comportamento aqui nunca
			# foi de fato confirmado.
			_sendKeys("enter")
			core.callLater(400, self._activateStartRecordingButton)
			return
		if attempt >= maxAttempts:
			log.info("appModule zoom: botão Record voice não encontrado navegando pelo painel 'Ações de composição'")
			self._recordingSay("Opção de gravar voz não encontrada no menu Mais. Use NVDA+Shift+I para depurar.")
			return
		_sendKeys("downArrow")
		core.callLater(200, lambda: self._stepToRecordVoice(attempt + 1, maxAttempts))

	def _activateStartRecordingButton(self):
		core.callLater(200, lambda: self._stepToStartRecording(0))

	def _stepToStartRecording(self, attempt: int, maxAttempts: int = 6) -> None:
		# Mesmo raciocínio de _stepToRecordVoice acima: confirmado em log
		# que "Mic On" só é alcançado navegando de verdade por Tab a
		# partir da caixa de mensagem (Mais -> Close/Cancelar -> Mic On),
		# não por busca direta pela árvore.
		obj = api.getFocusObject()
		if _matches(obj, [k.lower() for k in START_RECORDING_KEYWORDS], roles={Role.BUTTON}):
			try:
				if _isUIAObject(obj):
					_sendKeys("enter")
				else:
					_doAction(obj)
				self._recordingSay("Gravando mensagem de voz. Enter no Parar termina; depois Tab até Enviar ou Cancelar.")
			except Exception:
				log.error("appModule zoom: falha ao ativar o botão Iniciar gravação", exc_info=True)
				self._recordingSay("Não foi possível iniciar a gravação de voz")
			return
		# Gravação anterior ainda não enviada: o Zoom mostra Reproduzir/Enviar
		# no lugar de "Mic On". Para ali, em vez de seguir dando Tab para fora.
		# Gravação anterior ainda não enviada: o Zoom mostra os botões Play/Send
		# no lugar de "Mic On". Só vale para botões com esses nomes exatos (a
		# caixa de mensagem tem "Ctrl+Enter para enviar" no nome e dava um
		# falso aviso de gravação pendente).
		try:
			isPendingButton = obj.role == Role.BUTTON and (
				(obj.name or "").strip().lower() in ("play", "send", "reproduzir", "enviar")
				or (obj.description or "").strip().lower() in ("reproduzir", "enviar"))
		except Exception:
			isPendingButton = False
		if isPendingButton:
			self._recordingSay("Já existe uma gravação pendente. Envie, reproduza ou cancele antes de gravar outra.")
			return
		if attempt >= maxAttempts:
			log.info("appModule zoom: botão Iniciar gravação (Mic On) não encontrado")
			# Volta para a caixa de mensagem em vez de deixar o foco perdido.
			_sendKeysWhenReleased("alt+shift+e")
			self._recordingSay("Botão Iniciar gravação não encontrado. Voltei para a caixa de mensagem.")
			return
		_sendKeys("tab")
		core.callLater(200, lambda: self._stepToStartRecording(attempt + 1, maxAttempts))

	def _recordingSay(self, text: str) -> None:
		_unmute()
		ui.message(text)

	@script(
		description="Baixa o anexo da mensagem focada",
		gesture="kb:NVDA+control+shift+o",
	)
	def script_openAttachment(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		# IMPORTANTE: ao contrário do "Mais" (que sempre revela um botão
		# "Anexar arquivo" genérico), o botão "Baixar <arquivo>" só
		# existe na árvore de acessibilidade depois que o grupo do
		# anexo dentro da mensagem recebe o foco (confirmado: dar Tab
		# manualmente até o grupo do anexo revela "Baixar ..." três
		# Tabs depois). Por isso, se não encontrar de primeira, focamos
		# um GROUP dentro da mensagem (como um Tab faria) e procuramos
		# de novo. A busca continua sem se afastar da mensagem atual:
		# se ela se afastar demais em mensagens muito diferentes, corre
		# o risco de ativar um botão errado em outro lugar da tela
		# (isso já aconteceu: acabou abrindo o painel "Zoom AI Companion").
		container = _getMessageContainer()
		files = _attachmentFiles(container)
		if len(files) > 1:
			self._chooseAttachment(container, [name for name, _obj in files])
			return
		if files:
			self._downloadNext(container, [files[0][0]], 1)
			return
		try:
			hasFileMark = re.search(r"\[[^\]]*\b(arquivo|file)\]", (container.name or ""), re.IGNORECASE) is not None
		except Exception:
			hasFileMark = False
		if hasFileMark and container.role in MESSAGE_ITEM_ROLES:
			# O arquivo nem sempre está dentro da mensagem na árvore (modo
			# normal): anda com Tab a partir dela até o Baixar.
			self._downloadNext(container, ["anexo"], 1)
			return
		target = _findControl(container, OPEN_ATTACHMENT_KEYWORDS, roles=ACTIONABLE_ROLES, maxNodes=300)
		if target is not None:
			self._activateAttachmentButton(target)
			return
		group = None
		for candidate in _iterDescendants(container, maxNodes=300):
			try:
				if candidate.role in (Role.SECTION, Role.GROUPING) and re.search(r"\.[a-z0-9]{2,5}$", (candidate.name or "").strip().lower()):
					group = candidate
					break
			except Exception:
				continue
		if group is None:
			group = _findFirstByRole(container, {Role.GROUPING}, maxNodes=300)
		if group is None:
			self._reportAttachmentNotFound(container)
			return
		_mute()
		try:
			group.setFocus()
		except Exception:
			log.error("appModule zoom: falha ao focar o grupo do anexo", exc_info=True)
			_unmute()
			self._reportAttachmentNotFound(container)
			return
		core.callLater(300, lambda: self._retryOpenAttachment(container))

	def _retryOpenAttachment(self, container):
		target = _findControl(container, OPEN_ATTACHMENT_KEYWORDS, roles=ACTIONABLE_ROLES, maxNodes=300)
		_unmute()
		if target is None:
			self._reportAttachmentNotFound(container)
			return
		self._activateAttachmentButton(target)

	def _chooseAttachment(self, container, names) -> None:
		import wx
		import gui
		choices = list(names) + ["Todos (%d arquivos, um de cada vez)" % len(names)]

		def show():
			dialog = wx.SingleChoiceDialog(
				gui.mainFrame,
				"Esta mensagem tem %d anexos. Escolha qual baixar:" % len(names),
				"Baixar anexo",
				choices,
			)

			def done(result):
				if result != wx.ID_OK:
					return
				index = dialog.GetSelection()
				queue = list(names) if index == len(names) else [names[index]]
				# Dá tempo de o foco voltar ao Zoom depois de fechar a lista.
				core.callLater(600, lambda: self._afterAttachmentList(container, queue))

			gui.runScriptModalDialog(dialog, done)

		wx.CallAfter(show)

	def _afterAttachmentList(self, container, queue) -> None:
		focus = api.getFocusObject()
		try:
			editing = focus.role == Role.EDITABLETEXT and "ctrl+enter para enviar" not in (focus.name or "").lower()
		except Exception:
			editing = False
		if editing:
			# O Enter da lista abriu a edição da mensagem no Zoom: cancela.
			log.info("appModule zoom: edição aberta pelo Enter da lista de anexos; cancelando")
			_sendKeys("escape")
			core.callLater(500, lambda: self._downloadNext(container, queue, len(queue)))
			return
		self._downloadNext(container, queue, len(queue))

	def _downloadNext(self, container, queue, total) -> None:
		"""Baixa o primeiro arquivo da fila; com "Todos", espera a janela de
		salvar abrir e fechar antes de passar ao próximo."""
		if not queue:
			# Fim: devolve o foco à mensagem dos anexos (a janela de salvar
			# deixava o foco solto no documento).
			_restoreFocusQuietly(container, "Todos os anexos foram processados" if total > 1 else "")
			return
		fileName = queue.pop(0)
		_mute()
		try:
			container.setFocus()
		except Exception:
			log.debugWarning("appModule zoom: falha ao voltar à mensagem dos anexos", exc_info=True)
		core.callLater(400, lambda: self._downloadFromMessage(container, fileName, queue, total))

	def _downloadFromMessage(self, container, fileName, queue, total) -> None:
		if _isUIAObject(container):
			_mute()
			self._tabToDownload(fileName, queue, total, container, 0)
			return
		button = _findDownloadButton(container, fileName)
		if button is not None:
			_unmute()
			self._startDownload(container, fileName, button, queue, total)
			return
		# O botão Baixar de cada arquivo só aparece quando o arquivo recebe
		# o foco: anda com Tab a partir da mensagem, como no UIA.
		_mute()
		self._tabToDownload(fileName, queue, total, container, 0)

	def _tabToDownload(self, fileName, queue, total, container, steps) -> None:
		focus = api.getFocusObject()
		try:
			name = (focus.name or "").strip().lower()
		except Exception:
			name = ""
		baseName = re.split(r"[\\/]", fileName)[-1].lower()
		try:
			role = focus.role
		except Exception:
			role = None
		log.info("appModule zoom: Baixar, Tab %d; foco: role=%s nome=%r" % (steps, role, name[:80]))
		if steps == 0:
			self._previewSeen = False
		if name in ("pré-visualizar", "pre-visualizar", "visualizar", "preview"):
			self._previewSeen = True
		elif self._previewSeen and name in ("mais opções", "more options") and role in (Role.BUTTON, Role.MENUBUTTON):
			# Arquivo que o Zoom só pré-visualiza: o Baixar fica no menu
			# "Mais opções" do próprio arquivo.
			self._previewSeen = False
			_sendKeys("space")
			core.callLater(700, lambda: self._downloadFromFileMenu(fileName, queue, total, container, focus, 0))
			return
		isDownload = name.startswith(("baixar", "download"))
		# Com um arquivo só, aceita "Baixar" sem o nome do arquivo.
		if isDownload and (name.endswith(" " + fileName.lower()) or name.endswith(" " + baseName) or name in ("baixar", "download") or total == 1 and not queue and len(name) <= 120):
			_unmute()
			self._startDownload(container, fileName, focus, queue, total, pressEnter=True)
			return
		if steps >= 25 or "ctrl+enter para enviar" in name:
			_unmute()
			log.info("appModule zoom: Tab não chegou ao Baixar de %r" % fileName)
			ui.message("Botão Baixar de %s não encontrado" % fileName)
			core.callLater(300, lambda: self._downloadNext(container, queue, total))
			return
		_sendKeys("tab")
		core.callLater(120, lambda: self._tabToDownload(fileName, queue, total, container, steps + 1))

	_previewSeen = False

	def _downloadFromFileMenu(self, fileName, queue, total, container, button, attempt) -> None:
		focus = api.getFocusObject()
		try:
			stillOnButton = (focus.name or "").strip().lower() in ("mais opções", "more options") and focus.role in (Role.BUTTON, Role.MENUBUTTON)
		except Exception:
			stillOnButton = False
		if stillOnButton and attempt < 2:
			# O Espaço não abriu o menu do arquivo: tenta Enter e depois um
			# clique no botão.
			log.info("appModule zoom: menu do arquivo não abriu (tentativa %d)" % attempt)
			if attempt == 0:
				_sendKeys("enter")
			else:
				try:
					_clickCenter(button)
				except Exception:
					log.debugWarning("appModule zoom: falha ao clicar no Mais opções do arquivo", exc_info=True)
			core.callLater(700, lambda: self._downloadFromFileMenu(fileName, queue, total, container, button, attempt + 1))
			return
		target = None if stillOnButton else _searchOutwardFromFocus(
			("baixar", "download", "salvar como", "save as", "salvar", "save"),
			roles={Role.MENUITEM, Role.RADIOMENUITEM, Role.CHECKMENUITEM, Role.BUTTON, Role.LISTITEM},
		)
		_unmute()
		if target is None:
			log.info("appModule zoom: Baixar não achado no menu do arquivo %r" % fileName)
			_logMenuContext()
			if not stillOnButton:
				_sendKeys("escape")
			# Volta para a mensagem do anexo (o Esc deixava o foco solto na lista).
			core.callLater(300, lambda: _restoreFocusQuietly(container, "Este anexo só tem Pré-visualizar, sem Baixar. Para abrir, dê Tab até o arquivo e Enter."))
			if queue:
				core.callLater(700, lambda: self._downloadNext(container, queue, total))
			return
		log.info("appModule zoom: Baixar pelo menu do arquivo: %r" % target.name)
		self._startDownload(container, fileName, target, queue, total, viaPress=True)

	def _retryDownload(self, container, fileName, queue, total) -> None:
		_unmute()
		button = _findDownloadButton(container, fileName)
		if button is None:
			log.info("appModule zoom: botão Baixar de %r não encontrado" % fileName)
			ui.message("Botão Baixar de %s não encontrado" % fileName)
			core.callLater(300, lambda: self._downloadNext(container, queue, total))
			return
		self._startDownload(container, fileName, button, queue, total)

	def _startDownload(self, container, fileName, button, queue, total, pressEnter=False, viaPress=False) -> None:
		try:
			if viaPress:
				_press(button)
			elif pressEnter:
				_sendKeys("enter")
			else:
				_doAction(button)
		except Exception:
			log.error("appModule zoom: falha ao baixar %r" % fileName, exc_info=True)
			ui.message("Não foi possível baixar %s" % fileName)
			core.callLater(300, lambda: self._downloadNext(container, queue, total))
			return
		position = total - len(queue)
		if total > 1:
			ui.message("Baixando %d de %d: %s" % (position, total, fileName))
		else:
			ui.message("Baixando %s" % fileName)
		self._waitSaveDialog(container, queue, total, time.monotonic(), False)

	def _waitSaveDialog(self, container, queue, total, started, opened) -> None:
		"""Espera a janela de salvar abrir e fechar (ou 3 s sem janela, caso o
		Zoom baixe direto) antes do próximo arquivo. Desiste depois de 5 min."""
		elapsed = time.monotonic() - started
		inZoom = _isZoomWorkplaceWindow()
		if elapsed > 300:
			ui.message("Downloads interrompidos: a janela de salvar não fechou")
			return
		if not opened and not inZoom:
			opened = True
		elif (opened and inZoom) or (not opened and elapsed > 3):
			core.callLater(700, lambda: self._downloadNext(container, queue, total))
			return
		core.callLater(400, lambda: self._waitSaveDialog(container, queue, total, started, opened))

	def _activateAttachmentButton(self, target):
		try:
			_doAction(target)
			ui.message("Baixando anexo")
		except Exception:
			log.error("appModule zoom: falha ao abrir o anexo", exc_info=True)
			ui.message("Não foi possível abrir o anexo")

	def _reportAttachmentNotFound(self, container):
		log.info(f"appModule zoom: anexo não encontrado a partir de {container!r}")
		ui.message(
			"Anexo não encontrado nesta mensagem - o Zoom nem sempre renderiza o "
			"botão Baixar aqui. Tente a aba Arquivos da conversa (Tab a partir da "
			"barra de ferramentas do chat até a guia Recursos), onde cada anexo "
			"tem um botão Baixar direto."
		)

	@script(
		description="Lê as reações (curtidas/emojis) da mensagem focada",
		gesture="kb:NVDA+shift+e",
	)
	def script_readReactions(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		container = _getMessageContainer()
		reactions = [
			candidate
			for candidate in _iterDescendants(container, maxNodes=150)
			if _isReactionButton(candidate)
		]
		if not reactions:
			ui.message("Nenhuma reação nesta mensagem")
			return
		parts = []
		for reaction in reactions:
			try:
				name = reaction.name
				description = (reaction.description or "").strip()
			except Exception:
				continue
			# A descrição completa (com quem reagiu) só é preenchida pelo
			# Zoom depois que o controle é focado - se ainda não chegou,
			# falamos só o nome (emoji + contagem) mesmo.
			parts.append(f"{name}: {description}" if description else name)
		ui.message(". ".join(parts) if parts else "Nenhuma reação nesta mensagem")

	@script(
		description="Copia o texto da mensagem focada para a área de transferência (usa a opção Copiar do próprio Zoom)",
		gesture="kb:NVDA+shift+c",
	)
	def script_copyMessageText(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		# Copiar o nome/descrição do item pega autor, horário e outros
		# metadados junto com o texto - em vez disso, replica o caminho
		# que o Zoom já oferece: abre "Mais opções" da mensagem (mesmo
		# padrão de duas etapas do Anexar arquivo) e ativa o item
		# "Copiar" do menu, que copia só o texto da mensagem.
		container = _getMessageContainer()
		_openMessageMoreOptions(container, self._activateCopyMenuItem)

	def _activateCopyMenuItem(self, container):
		target = _searchOutwardFromFocus(
			COPY_MESSAGE_EXACT_NAMES,
			roles={Role.MENUITEM, Role.RADIOMENUITEM},
			exact=True,
		)
		if target is None:
			_unmute()
			log.info("appModule zoom: item 'Copiar' não encontrado no menu Mais opções")
			_logMenuContext()
			ui.message("Opção Copiar não encontrada no menu. Use NVDA+Shift+I para depurar.")
			return
		try:
			_press(target)
		except Exception:
			log.error("appModule zoom: falha ao ativar Copiar", exc_info=True)
			_unmute()
			ui.message("Não foi possível copiar a mensagem")
			return
		# Devolve o foco para a mensagem original (o menu fechado deixa
		# o foco em outro lugar) antes de avisar que copiou.
		core.callLater(200, lambda: _restoreFocusQuietly(container, "Mensagem copiada"))

	@script(
		description="Cita a mensagem focada ao compor uma resposta (usa a opção Citar do próprio Zoom)",
		gesture="kb:NVDA+shift+q",
	)
	def script_quoteMessage(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		container = _getMessageContainer()
		_openMessageMoreOptions(container, self._activateQuoteMenuItem)

	def _activateQuoteMenuItem(self, container):
		target = _searchOutwardFromFocus(
			QUOTE_EXACT_NAMES,
			roles={Role.MENUITEM, Role.RADIOMENUITEM},
			exact=True,
		)
		if target is None:
			_unmute()
			log.info("appModule zoom: item 'Citar' não encontrado no menu Mais opções")
			_logMenuContext()
			ui.message("Opção Citar não encontrada no menu. Use NVDA+Shift+I para depurar.")
			return
		try:
			_press(target)
		except Exception:
			log.error("appModule zoom: falha ao ativar Citar", exc_info=True)
			_unmute()
			ui.message("Não foi possível citar a mensagem")
			return
		# Não devolve o foco para a mensagem: como no Responder, o Zoom
		# move o foco para a caixa de resposta com a citação já inserida
		# - só reativa a fala para o usuário ouvir isso normalmente.
		_unmute()
		ui.message("Citando mensagem")

	@script(
		description="Marca ou desmarca a mensagem focada como não lida (usa a opção do próprio Zoom)",
		gesture="kb:NVDA+shift+u",
	)
	def script_toggleMarkUnread(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		focus = api.getFocusObject()
		name = getattr(focus, "name", "") or ""
		self._markConversation = None
		if _CONVERSATION_RE.search(name):
			# Na lista de conversas o menu marca a conversa inteira; depois
			# o Zoom deixa o foco solto na página.
			position = re.search(r", (\d+) de \d+,", name)
			if position:
				self._markConversation = (int(position.group(1)), _conversationKey(name))
		container = _getMessageContainer()
		self._markPosition = None
		try:
			info = container.positionInfo
			self._markPosition = (info.get("indexInGroup"), info.get("similarItemsInGroup"))
		except Exception:
			pass
		_openMessageMoreOptions(container, self._activateMarkUnreadMenuItem)

	_markConversation = None
	_markPosition = None

	def _activateMarkUnreadMenuItem(self, container):
		target = _searchOutwardFromFocus(
			MARK_UNREAD_EXACT_NAMES,
			roles={Role.MENUITEM, Role.RADIOMENUITEM},
			exact=True,
		)
		if target is None:
			_unmute()
			log.info("appModule zoom: item 'Marcar como (não) lido' não encontrado no menu Mais opções")
			_logMenuContext()
			ui.message("Opção Marcar como não lido não encontrada no menu. Use NVDA+Shift+I para depurar.")
			return
		try:
			itemName = (target.name or "").lower()
		except Exception:
			itemName = ""
		markingAsUnread = "não lido" in itemName or "não lida" in itemName or "unread" in itemName
		try:
			_press(target)
		except Exception:
			log.error("appModule zoom: falha ao marcar mensagem como (não) lida", exc_info=True)
			_unmute()
			ui.message("Não foi possível alterar o status de leitura da mensagem")
			return
		announcement = "Mensagem marcada como não lida" if markingAsUnread else "Mensagem marcada como lida"
		if self._markConversation:
			announcement = "Conversa marcada como não lida" if markingAsUnread else "Conversa marcada como lida"
			core.callLater(200, lambda: self._backToMarkedConversation(announcement))
			return
		core.callLater(200, lambda: self._finishToggleMarkUnread(announcement))

	def _backToMarkedConversation(self, announcement: str) -> None:
		"""Volta ao topo da lista de conversas (Ctrl+L do Zoom) e desce
		em silêncio até a conversa marcada."""
		position, key = self._markConversation
		self._markConversation = None
		_unmute()
		ui.message(announcement)
		_sendKeys("control+l")
		core.callLater(500, lambda: self._stepBackTo(position, key))

	def _stepBackTo(self, position: int, key: str) -> None:
		if self._restoring or position > 30 or not _isConversationListTop(api.getFocusObject()):
			return
		self._restoreStart = None
		self._startStepping(position, key)

	def _finishToggleMarkUnread(self, announcement) -> None:
		# v1.6 tentava só reler o foco atual (_getMessageContainer) em vez
		# do "container" pré-toggle, imaginando que o Zoom já tivesse
		# devolvido o foco a um item de verdade sozinho. Log (2026-08-28,
		# testado com v1.6) provou isso errado: na maioria das vezes,
		# fechar o menu depois de "Marcar como (não) lida" NÃO devolve o
		# foco a NENHUM elemento interativo - o foco real do Windows cai
		# no próprio Document da página inteira
		# (NVDAObjects.IAccessible.chromium.Document), e o Zoom NUNCA se
		# recupera sozinho disso (confirmado: setas cima/baixo pressionadas
		# depois ficaram completamente mudas - sem navegação, sem fala -
		# até um Shift+Tab manual forçar a saída, pousando na lista). Ou
		# seja, o nó da mensagem é mesmo destruído (reforça o "re-keying"
		# já documentado), mas o Zoom não tem, ao contrário do que eu
		# supunha, nenhuma lógica própria de restaurar o foco depois disso.
		# Fix: só reaproveita o foco atual se ele já for mesmo um item de
		# mensagem de verdade (checagem barata, sem custo se já estiver
		# certo); caso contrário (o caso comum: caiu no Document), refaz a
		# mesma busca robusta "em anel" + fallback na janela toda que
		# _focusMessageListFallback já usa para casos difíceis - é o único
		# jeito confirmado de sair do Document e voltar a um estado
		# navegável, evitando que o comando seguinte quebre em cascata.
		_mute()
		fresh = api.getFocusObject()
		try:
			isRealMessage = fresh is not None and fresh.role in MESSAGE_ITEM_ROLES
		except Exception:
			isRealMessage = False
		if isRealMessage:
			try:
				fresh.setFocus()
			except Exception:
				log.error("appModule zoom: falha ao refocar a mensagem após marcar (não) lida", exc_info=True)
			core.callLater(150, lambda: _finishRestoreFocusQuietly(announcement))
			return
		# v1.7 só focava a LISTA de volta aqui (via _focusMessageListFallback)
		# e parava - o que resolvia o travamento no Document, mas deixava o
		# foco na lista "pelada", sem mensagem nenhuma. Confirmado em log
		# (2026-08-28, testado com v1.7): repetir NVDA+Shift+U a partir daí
		# falhava de novo, agora buscando "Mais opções" a partir da lista
		# inteira em vez de uma mensagem - sem faz sentido (a lista em si
		# não tem esse botão). Fix: depois de recuperar a lista, pula até a
		# última mensagem com a tecla nativa Fim - mesma técnica já
		# confirmada funcionando para esse mesmo propósito no Ctrl+Shift+U
		# (v1.5) - para sempre terminar numa mensagem real, não na lista.
		self._focusMessageListFallback()
		core.callLater(200, lambda: self._afterRecoverListForMarkUnread(announcement))

	def _afterRecoverListForMarkUnread(self, announcement) -> None:
		obj = api.getFocusObject()
		if obj is not None and _isMessageListContext(obj):
			_sendKeys("end")
		# Fim cai na última linha; volta com a seta até a mensagem marcada
		# para o próximo comando continuar nela.
		core.callLater(250, lambda: self._stepUpToMarked(announcement, 0))

	def _stepUpToMarked(self, announcement, steps) -> None:
		position = self._markPosition
		focus = api.getFocusObject()
		try:
			current = focus.positionInfo.get("indexInGroup")
		except Exception:
			current = None
		if not position or not position[0] or current is None or current <= position[0] or steps >= 40:
			if position and current is not None and current != position[0]:
				log.info("appModule zoom: depois de marcar, foco em %s em vez de %s" % (current, position[0]))
			core.callLater(100, lambda: _finishRestoreFocusQuietly(announcement))
			return
		_sendKeys("upArrow")
		core.callLater(80, lambda: self._stepUpToMarked(announcement, steps + 1))

	@script(
		description="Copia o link da mensagem focada para a área de transferência",
		gesture="kb:NVDA+shift+l",
	)
	def script_copyMessageLink(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		container = _getMessageContainer()
		_openMessageMoreOptions(container, self._activateCopyLinkMenuItem)

	def _activateCopyLinkMenuItem(self, container):
		target = _searchOutwardFromFocus(
			COPY_LINK_EXACT_NAMES,
			roles={Role.MENUITEM, Role.RADIOMENUITEM},
			exact=True,
		)
		if target is None:
			_unmute()
			log.info("appModule zoom: item 'Copiar link da mensagem' não encontrado no menu Mais opções")
			_logMenuContext()
			ui.message("Opção Copiar link não encontrada no menu. Use NVDA+Shift+I para depurar.")
			return
		try:
			_press(target)
		except Exception:
			log.error("appModule zoom: falha ao copiar o link da mensagem", exc_info=True)
			_unmute()
			ui.message("Não foi possível copiar o link da mensagem")
			return
		core.callLater(200, lambda: _restoreFocusQuietly(container, "Link da mensagem copiado"))

	@script(
		description="Encaminha a mensagem focada (abre o diálogo de encaminhar do Zoom)",
		gesture="kb:NVDA+shift+f",
	)
	def script_forwardMessage(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		container = _getMessageContainer()
		target = _findControl(container, FORWARD_KEYWORDS, roles={Role.BUTTON, Role.MENUITEM})
		if target is None:
			log.info(f"appModule zoom: botão Encaminhar mensagem não encontrado a partir de {container!r}")
			ui.message("Opção de encaminhar não encontrada. Use NVDA+Shift+I para depurar.")
			return
		try:
			_doAction(target)
			ui.message("Encaminhando mensagem")
		except Exception:
			log.error("appModule zoom: falha ao ativar o botão Encaminhar mensagem", exc_info=True)
			ui.message("Não foi possível encaminhar automaticamente")

	@script(
		description="Expande e lê o conteúdo de uma mensagem encaminhada focada",
		gesture="kb:NVDA+shift+m",
	)
	def script_expandForwarded(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		container = _getMessageContainer()
		try:
			name = (container.name or "").lower()
		except Exception:
			name = ""
		if not any(k in name for k in FORWARDED_KEYWORDS):
			ui.message("Esta mensagem não é um encaminhamento")
			return
		text = _collectForwardedText(container)
		if text:
			ui.browseableMessage(text, "Mensagem encaminhada", False)
			return
		# O conteúdo encaminhado pode só aparecer na árvore de
		# acessibilidade depois que seu grupo recebe o foco (mesmo
		# padrão já confirmado no anexo) - tenta focar e procurar de
		# novo antes de desistir.
		group = _findFirstByRole(container, {Role.GROUPING}, maxNodes=300)
		if group is None:
			ui.message("Conteúdo encaminhado não encontrado. Tente Tab dentro da mensagem, ou NVDA+Shift+I para depurar.")
			return
		_mute()
		try:
			group.setFocus()
		except Exception:
			log.error("appModule zoom: falha ao focar o grupo da mensagem encaminhada", exc_info=True)
			_unmute()
			ui.message("Conteúdo encaminhado não encontrado. Tente Tab dentro da mensagem, ou NVDA+Shift+I para depurar.")
			return
		core.callLater(300, lambda: self._retryExpandForwarded(container))

	def _retryExpandForwarded(self, container):
		text = _collectForwardedText(container)
		_unmute()
		if text:
			ui.browseableMessage(text, "Mensagem encaminhada", False)
		else:
			ui.message("Conteúdo encaminhado não encontrado. Tente Tab dentro da mensagem, ou NVDA+Shift+I para depurar.")

	@script(
		description="Expande as respostas da mensagem focada na lista (comportamento padrão do Zoom nos demais casos)",
	)
	def script_expandReplies(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		obj = api.getFocusObject()
		# Se o NVDA estiver em modo de navegação (soletrando/lendo por
		# caractere com seta esquerda/direita), devolve a tecla para o
		# próprio modo de navegação tratar - ver nota em _passToBrowseMode.
		if _passToBrowseMode(obj, gesture):
			return
		# Só intercepta seta direita quando o foco está exatamente no
		# item da lista de mensagens (navegação por setas). Em qualquer
		# outro lugar (caixa de texto, diálogos, dentro de um anexo
		# expandido etc.) deixa o Zoom tratar a tecla normalmente, para
		# não quebrar nada.
		if obj is None or obj.role not in MESSAGE_ITEM_ROLES:
			gesture.send()
			return
		target = _findControl(obj, REPLIES_TOGGLE_KEYWORDS, roles={Role.BUTTON}, maxNodes=80)
		if target is None:
			ui.message("Sem respostas para expandir")
			return
		if not _isCollapsed(target):
			ui.message("Respostas já expandidas")
			return
		self._repliesLabel = (target.name or "").strip()
		if _isUIAObject(target):
			# Pelo UIA o clique no botão não expande; a seta direita do próprio
			# Zoom expande e leva o foco à primeira resposta (visto no log).
			self._threadExpanded = True
			label = self._repliesLabel
			ui.message(((f"{label} expandida" if label.startswith("1 ") else f"{label} expandidas") if label[:1].isdigit() else "Respostas expandidas"))
			gesture.send()
			return
		# Silencia a fala ANTES de clicar: o próprio doAction() já
		# dispara os eventos de nome/estado do botão ("1 resposta,
		# recolhido" -> "Recolher respostas" -> "expandido"), que o
		# NVDA fala automaticamente quase de imediato - muito antes do
		# callLater abaixo. Mutar só perto do setFocus() (como era
		# antes) chega tarde demais para evitar essa repetição.
		_mute()
		try:
			_doAction(target)
		except Exception:
			log.error("appModule zoom: falha ao expandir respostas", exc_info=True)
			_unmute()
			gesture.send()
			return
		# O Zoom costuma mover o foco para a caixa de responder ao
		# expandir - devolvemos o foco para a mensagem original, sem
		# repetir tudo de novo (só "Mensagem expandida").
		self._threadExpanded = True
		self._waitThenRestore(obj)

	@script(
		description=(
			"Recolhe as respostas da mensagem focada, ou da mensagem-pai se o foco "
			"estiver numa resposta (comportamento padrão do Zoom nos demais casos)"
		),
	)
	def script_collapseReplies(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		if self._climbing:
			return
		obj = api.getFocusObject()
		if _passToBrowseMode(obj, gesture):
			return
		if obj is None or obj.role not in MESSAGE_ITEM_ROLES:
			gesture.send()
			return
		target = _findControl(obj, REPLIES_TOGGLE_KEYWORDS, roles={Role.BUTTON}, maxNodes=80)
		if target is not None and _isExpanded(target):
			self._collapseThreadToggle(obj, target)
			return
		# Pode ser uma resposta dentro de uma conversa aberta: sobe até a
		# mensagem principal (navegar pela árvore não é confiável aqui) e,
		# se não achar, volta ao ponto de partida.
		if not self._threadExpanded:
			ui.message("Sem respostas para recolher")
			return
		self._climbing = True
		_mute()
		self._climbForThreadParent()

	def _climbForThreadParent(self, stepsTaken: int = 0, previous=None) -> None:
		if stepsTaken >= 15:
			self._returnFromClimb(stepsTaken)
			return
		obj = api.getFocusObject()
		previous = (getattr(obj, "name", None), obj)
		_sendKeys("upArrow")
		core.callLater(80, lambda: self._checkClimbStep(stepsTaken, previous))

	def _checkClimbStep(self, stepsTaken, previous) -> None:
		try:
			obj = api.getFocusObject()
			if obj is None or (obj == previous[1] and obj.name == previous[0]):
				# Não andou: topo da lista.
				self._returnFromClimb(stepsTaken)
				return
			if obj.role in MESSAGE_ITEM_ROLES:
				toggle = _findControl(obj, REPLIES_TOGGLE_KEYWORDS, roles={Role.BUTTON}, maxNodes=80)
				if toggle is not None and _isExpanded(toggle):
					self._climbing = False
					self._collapseThreadToggle(obj, toggle)
					return
			self._climbForThreadParent(stepsTaken + 1)
		except Exception:
			log.error("appModule zoom: falha ao procurar a mensagem principal", exc_info=True)
			self._returnFromClimb(stepsTaken + 1)

	def _returnFromClimb(self, stepsLeft: int) -> None:
		"""Volta ao ponto de partida quando não há o que recolher."""
		if stepsLeft > 0:
			_sendKeys("downArrow")
			core.callLater(80, lambda: self._returnFromClimb(stepsLeft - 1))
			return
		core.callLater(150, self._finishFailedClimb)

	def _finishFailedClimb(self) -> None:
		self._climbing = False
		_unmute()
		ui.message("Sem respostas para recolher")

	def _collapseThreadToggle(self, parentItem, target):
		if _isUIAObject(target):
			# Mesmo caso do expandir: pelo UIA quem recolhe é a seta esquerda
			# do próprio Zoom.
			self._threadExpanded = False
			_sendKeys("leftArrow")

			def announce():
				_unmute()
				ui.message("Respostas recolhidas")
				focus = api.getFocusObject()
				if focus is not None:
					speech.speakObject(focus, controlTypes.OutputReason.FOCUS)
			core.callLater(200, announce)
			return
		_mute()
		try:
			_doAction(target)
		except Exception:
			log.error("appModule zoom: falha ao recolher respostas", exc_info=True)
			_unmute()
			return
		self._threadExpanded = False
		core.callLater(150, lambda: _restoreFocusQuietly(parentItem, "Respostas recolhidas"))

	@script(
		description="Abre a lista de arquivos (anexos) da conversa atual - só na lista de mensagens",
		gesture="kb:control+shift+f",
	)
	def script_openFilesList(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		# Ctrl+NVDA+F já é usado (localizar, no modo de navegação), por
		# isso este comando usa Ctrl+Shift+F sem o NVDA E só age quando
		# o foco está na lista de mensagens - em qualquer outro lugar
		# (digitando, em diálogos, na lista de conversas etc.) o Zoom
		# recebe a tecla normalmente.
		obj = api.getFocusObject()
		if not _isMessageListContext(obj):
			gesture.send()
			return
		tab = _searchOutwardFromFocus(FILES_TAB_KEYWORDS, roles={Role.TAB})
		if tab is None:
			log.info("appModule zoom: aba de arquivos/recursos não encontrada")
			ui.message("Aba de arquivos não encontrada. Use NVDA+Shift+I para depurar.")
			return
		try:
			_doAction(tab)
		except Exception:
			log.error("appModule zoom: falha ao selecionar a aba de arquivos", exc_info=True)
			ui.message("Não foi possível abrir a aba de arquivos")
			return
		core.callLater(300, self._focusFilesList)

	def _focusFilesList(self):
		# Em conversas 1:1, selecionar "Recursos" só revela uma seção
		# "Arquivos" com a lista dentro - por isso procura de novo aqui,
		# a partir do que ganhou foco ao trocar de aba.
		target = _searchOutwardFromFocus(FILES_LIST_KEYWORDS, roles={Role.LIST})
		if target is None:
			log.info("appModule zoom: lista de arquivos não encontrada após selecionar a aba")
			ui.message("Lista de arquivos não encontrada. Use NVDA+Shift+I para depurar.")
			return
		try:
			target.setFocus()
			ui.message("Lista de arquivos")
		except Exception:
			log.error("appModule zoom: falha ao focar a lista de arquivos", exc_info=True)
			ui.message("Não foi possível focar a lista de arquivos")

	@script(
		description="Mostra a ajuda com os comandos deste addon",
		gesture="kb:NVDA+shift+h",
	)
	def script_showHelp(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		ui.browseableMessage(HELP_TEXT, "Ajuda - Zoom Workplace Chat", False)

	@script(
		description="Depuração: registra no log do NVDA os controles próximos ao foco atual",
		gesture="kb:NVDA+shift+i",
	)
	def script_debugInspect(self, gesture):
		if not _guardZoomOnly(gesture):
			return
		obj = api.getFocusObject()
		log.info("=== appModule zoom: inspeção a partir do foco ===")
		if obj is not None:
			log.info(
				"Foco: role=%s nome=%r className=%r automationId=%r"
				% (
					obj.role,
					obj.name,
					getattr(obj, "windowClassName", None),
					getattr(obj, "UIAAutomationId", None),
				)
			)
			log.info("Classe: %s; na lista de mensagens: %s" % (
				type(obj).__mro__[1].__module__ + "." + type(obj).__mro__[1].__name__,
				_isInMessageHistoryList(obj)))
			ancestor = obj
			for level in range(1, 13):
				try:
					ancestor = ancestor.parent
				except Exception:
					log.info("  ancestral %d: erro ao subir" % level, exc_info=True)
					break
				if ancestor is None:
					break
				try:
					log.info("  ancestral %d: role=%s nome=%r" % (level, ancestor.role, (ancestor.name or "")[:80]))
				except Exception:
					log.info("  ancestral %d: erro ao ler" % level)
		count = 0
		for descendant in _iterDescendants(obj, maxNodes=200):
			count += 1
			try:
				log.info(
					"  [%d] role=%s nome=%r automationId=%r"
					% (
						count,
						descendant.role,
						descendant.name,
						getattr(descendant, "UIAAutomationId", None),
					)
				)
			except Exception:
				continue
		ui.message(f"{count} controles registrados no log")
