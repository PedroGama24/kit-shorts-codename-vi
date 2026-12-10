---
tags: [cvi, shorts, ferramentas]
---
# Ferramentas e contas

← [[Comece aqui]]

## Programas (o PROMPT instala)
- Python 3.12 (`py -3.12`), ffmpeg/ffprobe, yt-dlp (+ deno), git.
- Pacotes Python: `estudio/requirements.txt` (pillow, numpy, requests, faster-whisper, praat-parselmouth, opencv-python, yt-dlp).
- Obsidian (este vault).
- Claude Code.

## Ferramentas do estúdio (`estudio/tools/`)
| Ferramenta | Faz |
|---|---|
| `short_industria.py` | o motor: planos recortados e com cor, gancho, setas, música, versões Insta/TikTok e capa |
| `transcrever.py` | transcrição local com o tempo de cada palavra (faster-whisper, baixa ~1,6 GB na 1ª vez) |
| `voz_clone_short.py` | narração com a voz clonada no padrão aprovado (pergunta à parte) |
| `eleven.py` | ponte com o ElevenLabs (`conta`, `vozes`, `falar`) |
| `folha-quadros.py` | folha de contato de um vídeo ou pasta de quadros |
| `projetos/_modelo/` | config, roteiro e mapa de cenas para copiar a cada short |

## Contas (cada um usa a SUA)
- **ElevenLabs** (só se for usar voz clonada): criar a sua chave de API no site e guardar **só em variável de ambiente**:
  `setx ELEVENLABS_API_KEY "sua-chave"` e `setx ELEVENLABS_VOICE_ID "id-da-voz"` (o id aparece em `py -3.12 tools/eleven.py vozes`). Nunca colar a chave em arquivo, commit ou conversa. Ver [[O que ainda falta combinar]] sobre qual voz.
- **Pixabay**: para baixar as músicas aprovadas.
- **YouTube/Instagram/TikTok**: a postagem é do Pedro (ver [[O que ainda falta combinar]]).

## Assets que o Pedro manda à parte
Logo `marca-cvi.png`, `cta-insta.wav`, `cta-tiktok.wav`, `pilula-insta.png`, `pilula-tiktok.png` (final de seguir do Insta/TikTok). Sem eles só a versão YouTube e a capa saem.
