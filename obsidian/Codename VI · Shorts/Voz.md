---
tags: [cvi, shorts, voz]
---
# Voz

← [[Comece aqui]]

## Gravação de verdade
- **Sem VoiceFixer em nada** (Pedro 27/11: "tira ele, não usa mais não"). Vai o arquivo original da gravação, só convertido para wav 48 kHz.
- Se precisar de volume, **só ganho linear** (o modelo usa +1,8 dB). Nada de agudo sintético nem restauração por IA.
- Gravar pelo microfone do celular, **sem fone Bluetooth** (corta em ~7 kHz e sem o VoiceFixer não tem conserto).
- Testes de áudio sempre em arquivo separado com nome claro.

## Voz clonada (ElevenLabs) — como foi aprovado no 075/077/078
- Tudo no **`eleven_multilingual_v2`**, estabilidade **0,28**, estilo **0,5**. **Nunca emendar outro modelo** (a pergunta no v4 soou "totalmente diferente").
- `tools/voz_clone_short.py NNN` faz o padrão aprovado: o corpo numa geração só; a pergunta final gerada à parte com contexto antes ("E você, hein? Me fala aí:") e depois ("Eu? Uns dois dias, no máximo."), 2 tomadas, confere pela transcrição que falou a pergunta, mede a subida de tom e emenda a melhor.
- **Não mudar o texto para forçar entonação** (pausa "…" e "hein?" ficaram ruins). Não mexer no tom com programa (Praat deixou robótico).
- **Economizar créditos**: trocou uma frase? Gerar só a frase nova com contexto, nunca o texto inteiro de novo.
- Fecho: o config põe **+1,25 s de silêncio** depois da voz (senão a música some embaixo da pergunta e o vídeo corta seco).
- Chave e voice_id: ver [[Ferramentas e contas]]. Clonar voz só com o consentimento do dono da voz.
