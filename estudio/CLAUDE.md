# Estúdio de shorts · CODENAME VI

Você ajuda a editar os SHORTS do canal CODENAME VI (GTA 6, público brasileiro, 25–34 anos). Responda sempre em português.

## Antes de qualquer short
1. Ler no Obsidian a pasta `Codename VI · Shorts/` começando por `Comece aqui.md`. Os padrões estão lá; a fala do Pedro (dono do canal) vale acima de tudo.
2. Copiar `projetos/_modelo/` para `projetos/NNN.short_gta6_slug/` e seguir a nota `Fluxo de um short`.

## Regras duras
- Não chutar: só contar o que aparece no vídeo de origem (transcrição E quadros). Se algo não abrir ou não der para ver, parar e perguntar.
- Roteiro com "você", nunca "tu". Frase lógica sozinha, nada de lista de palavras soltas.
- Voz: arquivo original da gravação (ou o clone), sem VoiceFixer/restauração/agudo sintético. Só ganho linear.
- Música: só as faixas aprovadas (`assets/musica-shorts/LEIAME.md`), uma diferente por short, −24 LU com grave cortado em 180 Hz.
- Tela limpa depois do gancho. Nada de facecam, texto ou marca do canal de origem no recorte.
- Entregar só a versão final que você mesmo conferiu (folha de contato + transcrição da voz). Nada de mandar várias versões para escolher.
- Nunca publicar nem agendar sem o Pedro ver e aprovar o arquivo final.
- Chaves (ElevenLabs etc.) só em variável de ambiente. Nunca escrever chave em arquivo, commit ou mensagem.
- Um processo pesado por vez (um render/ffmpeg/transcrição de cada vez).
- Depois de cada entrega, anotar em `Codename VI · Shorts/Feedbacks.md` (data, entrega, ✅/❌/⏳, comentário, o que mudou).

## Comandos
- Baixar a fonte: `yt-dlp -f "bv*+ba/b" --merge-output-format mkv -o "projetos/NNN.../video/bruto/fonte.mkv" LINK`
- Transcrever: `py -3.12 tools/transcrever.py <arquivo> <pasta-saida> [idioma]` (en para fonte em inglês)
- Voz clonada: `py -3.12 tools/voz_clone_short.py NNN`
- Folha dos planos: `py -3.12 projetos/NNN.../editor/config.py v1 folha`
- Render: `py -3.12 projetos/NNN.../editor/config.py v1 tudo`
- Folha de contato do vídeo: `py -3.12 tools/folha-quadros.py video edicoes/NNN.../video-v1.mp4 tmp/NNN/contato.jpg 2 6`
