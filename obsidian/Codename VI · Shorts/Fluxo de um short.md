---
tags: [cvi, shorts, fluxo]
---
# Fluxo de um short

← [[Comece aqui]]

Pasta de trabalho: o `estudio/` que o PROMPT montou (ex.: `C:\CodenameVI-Shorts\estudio`). Um short = `projetos/NNN.short_gta6_slug/`.

## 1. Tema
- Escolher pelo que está bombando (ameaça ao jogador, polícia, NPC, dinheiro, teste/desafio), nunca o primeiro que aparecer.
- O formato que acerta desde 30/11: **UMA missão com pergunta de sim/não** ("dá pra fugir da prisão?"), 3–5 tentativas que escalam, reação seca ("Nada."), fecho zoeiro. Historinha solta sem desafio = flop (071, 5,3 mil e 72 % assistido, contra 070 com 52,9 mil e 90 %).
- Ver [[Roteiro]].

## 2. Fonte de gameplay
- Achar o vídeo de experimento de outro canal (YouTube) e baixar na maior qualidade:
  `yt-dlp -f "bv*+ba/b" --merge-output-format mkv -o "projetos/NNN.../video/bruto/fonte.mkv" LINK`
  (se aparecer aviso de JavaScript runtime, instalar o `deno`).
- Anotar o ID/link em `video/bruto/fonte-id.txt`.
- Conferir `ffprobe -v error -show_entries format=start_time -of csv=p=0 fonte.mkv`. Se passar de 0,05 s, recodificar com `-vf setpts=PTS-STARTPTS` (senão o quadro do render sai deslocado), guardando o original.
- Ver [[Fontes de gameplay]].

## 3. Transcrever e ver a fonte
- `py -3.12 tools/transcrever.py video/bruto/fonte.mkv transcricao/fonte en` (ou `pt`).
- Olhar a fonte inteira por quadros: `py -3.12 tools/folha-quadros.py video fonte.mkv tmp/NNN/fonte.jpg 1 6`.
- Preencher `editor/mapa-cenas.md`: o que evitar (facecam, texto do editor, Wasted, menus, gore) e os trechos bons.

## 4. Roteiro
- `editor/roteiro-falado.txt`, uma frase por linha, a **última é a pergunta final**. 190–215 palavras para 55–60 s.
- Cada frase conferida na fonte. Ver [[Roteiro]].

## 5. Voz
- Gravada (arquivo original, sem tratamento) ou clonada: `py -3.12 tools/voz_clone_short.py NNN` → `video/bruto/voz-clone.mp3`.
- Transcrever a voz para ter o tempo de cada palavra: `py -3.12 tools/transcrever.py video/bruto/voz-clone.mp3 transcricao pt` → `transcricao/palavras.json`.
- Conferir a transcrição contra o roteiro (palavra trocada, frase engolida). Ver [[Voz]].

## 6. Montar o config
- `editor/config.py` (copiado do `_modelo`): planos `PL` com os tempos da voz, o trecho da fonte e o centro x **no personagem**; `GANCHO`; `SETAS`; `CTA_FUNDO`; `CAPA`; a música.
- Gerar a folha dos planos e conferir cada recorte: `py -3.12 projetos/NNN.../editor/config.py v1 folha`.
- Ver [[Padrão visual]].

## 7. Render
- `py -3.12 projetos/NNN.../editor/config.py v1 tudo` → em `edicoes/NNN.../`: `video-v1.mp4` (YouTube), `video-v1_insta.mp4`, `video-v1_tiktok.mp4`, `capa-v1.jpg`.
- Um render por vez. Para refazer só alguns planos: `SO=3,7` na frente do comando (ou `SO=todos`).

## 8. Conferir antes de entregar
- Folha de contato do vídeo (`tools/folha-quadros.py video …`): nenhum plano com facecam, texto do editor, menu, Wasted; personagem dentro do recorte; gancho legível.
- Transcrever o vídeo final e comparar com o roteiro.
- Ouvir o fim: a pergunta inteira com música embaixo e fade limpo (o `RABO` de 1,25 s cuida disso).
- Duração 50–75 s.

## 9. Textos e entrega
- `edicoes/NNN.../publicacao.md` com a seção "Pra colar" (ver [[Textos de postagem]]) e os créditos (canal + link + trechos usados).
- Mandar ao Pedro só a versão final. Registrar em [[Feedbacks]] como ⏳.
- Ao trocar uma versão, apagar as anteriores (nada de pasta `_antigos`).
