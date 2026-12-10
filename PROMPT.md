# PROMPT · montar o estúdio de shorts do CODENAME VI

Copie tudo o que está dentro do bloco abaixo e cole no Claude Code (Windows), numa conversa nova.

```text
Você vai montar no meu PC o estúdio de SHORTS do canal CODENAME VI (GTA 6), a partir do repositório privado
PedroGama24/kit-shorts-codename-vi. Fale comigo sempre em português.

Regras enquanto monta:
- Nunca me peça, mostre, grave ou faça commit de chave, token ou senha. Chave de API só em variável de ambiente que EU coloco.
- Não invente: se um comando falhar ou um arquivo não existir, pare, me mostre o erro e pergunte.
- Um processo pesado por vez (instalação, download, transcrição).
- Não publique nada em lugar nenhum e não faça push para o repositório.

Passo 0 · Perguntas (faça as três juntas, antes de mexer em qualquer coisa)
1. Em que pasta criar o estúdio? (padrão: C:\CodenameVI-Shorts)
2. Qual o caminho do meu vault do Obsidian? (se eu não tiver, crie C:\CodenameVI-Shorts\Obsidian e me diga para abrir essa pasta como vault no Obsidian)
3. Vou usar voz clonada do ElevenLabs? (sim/não/ainda não sei)

Passo 1 · Programas
Confira cada um com --version e instale com winget só o que faltar (me avise antes de instalar):
- Git (Git.Git), GitHub CLI (GitHub.cli), Python 3.12 (Python.Python.3.12), FFmpeg (Gyan.FFmpeg),
  yt-dlp (yt-dlp.yt-dlp), Deno (DenoLand.Deno, o yt-dlp precisa para o YouTube), Obsidian (Obsidian.Obsidian).
Se um ID do winget não for encontrado, use `winget search <nome>` e me mostre antes de escolher.
Depois de instalar, abra um terminal novo (ou atualize o PATH) e confira de novo: git, gh, py -3.12, ffmpeg, ffprobe, yt-dlp, deno.

Passo 2 · Baixar o kit
- Se `gh auth status` disser que não estou logado, me peça para rodar `gh auth login` eu mesmo (não digite nada por mim).
- `gh repo clone PedroGama24/kit-shorts-codename-vi "<pasta do estúdio>\kit"`
- Copie o conteúdo de `kit\estudio\` para `<pasta do estúdio>\estudio\` (não mova o kit; ele fica para atualizações com `git pull`).
- Crie as pastas vazias `estudio\edicoes` e `estudio\tmp`.

Passo 3 · Dependências e fonte
- `py -3.12 -m pip install -r "<pasta do estúdio>\estudio\requirements.txt"`
- `setx PYTHONIOENCODING utf-8` (os scripts escrevem com acento; sem isso o terminal mostra caracteres quebrados).
- Baixe a fonte do gancho (Montserrat Italic variável, Google Fonts, licença OFL):
  https://github.com/google/fonts/raw/main/ofl/montserrat/Montserrat-Italic%5Bwght%5D.ttf
  e salve como `estudio\assets\fontes\Montserrat-BlackItalic.ttf`. Confira que tem 762.376 bytes.

Passo 4 · Obsidian
- Copie a pasta `kit\obsidian\Codename VI · Shorts\` inteira para a raiz do meu vault. Se já existir, me pergunte antes de sobrescrever
  (a nota Feedbacks.md é minha e nunca deve ser apagada).
- Confira que as notas abrem com os links [[...]] funcionando (os nomes dos arquivos têm acento e "·", copie sem renomear).

Passo 5 · Teste rápido
Na pasta `estudio`, rode:
  py -3.12 -c "import sys; sys.path.insert(0,'tools'); import short_industria as S; S.img_linha('TESTE',1,100)[0].save('tmp/teste-gancho.png')"
Abra tmp/teste-gancho.png e me diga se saiu a palavra TESTE em amarelo com contorno preto.
Rode também `py -3.12 tools/transcrever.py` sem argumentos (deve só mostrar o modo de uso) e `ffmpeg -hide_banner -filters | findstr ebur128`.

Passo 6 · ElevenLabs (só se eu disse sim no passo 0)
Me explique, sem fazer por mim, que eu preciso:
1. criar a minha chave de API no site do ElevenLabs;
2. rodar eu mesmo, num terminal: setx ELEVENLABS_API_KEY "minha-chave"
3. abrir um terminal novo e rodar `py -3.12 tools/eleven.py vozes` para ver o voice_id da voz do narrador;
4. rodar: setx ELEVENLABS_VOICE_ID "o-id".
Lembre que a voz clonada do canal está na conta do Pedro: se ela não aparecer na lista, eu preciso combinar com o Pedro.

Passo 7 · Fechamento
- Me mostre a árvore de `estudio\` (sem tmp) e o que ficou instalado.
- Me diga para ler no Obsidian `Codename VI · Shorts/Comece aqui.md` e a nota `O que ainda falta combinar.md`.
- Me lembre de pedir ao Pedro os assets do final de seguir (logo marca-cvi.png, cta-insta.wav, cta-tiktok.wav,
  pilula-insta.png, pilula-tiktok.png) e onde colocar (estudio\assets\ e estudio\assets\cta\).
- Daqui em diante, para editar um short, abro o Claude Code dentro de `estudio\`: lá tem um CLAUDE.md com as regras.
```

## Depois de montar
Para cada short novo, abra o Claude Code na pasta `estudio` e peça, por exemplo:
"Novo short NNN a partir deste vídeo: <link>. Siga a nota Fluxo de um short do Obsidian."
