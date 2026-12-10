# NNN · TÍTULO DO SHORT (Canal da fonte, link do vídeo de origem) · v1 DD/MM/AAAA
# Modelo tirado do 078/079 (padrão vigente em 12/2026). Copie a pasta _modelo para projetos/NNN.short_gta6_slug/ e troque o que está em MAIÚSCULAS.
# Antes de preencher PL: ver a fonte inteira, anotar no mapa-cenas.md o que EVITAR (facecam, texto do editor, Wasted, menus, gore)
# e conferir `ffprobe -v error -show_entries format=start_time -of csv=p=0 video/bruto/fonte.mkv` (se passar de 0,05 s, ver nota Fluxo).
# Uso:  py -3.12 projetos/NNN.short_gta6_slug/editor/config.py v1 folha   → tmp/NNN/folha-v1-NN.png (4 quadros por plano, grade de 10 %)
#       py -3.12 projetos/NNN.short_gta6_slug/editor/config.py v1 tudo    → edicoes/NNN.../video-v1.mp4, _insta, _tiktok e capa-v1.jpg
#       (youtube | social | capa em vez de tudo; SO=3,7 refaz só os planos 3 e 7; SO=todos refaz todos)
import sys
from pathlib import Path
ST = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ST / 'tools'))
import short_industria as S

PASTA = 'NNN.short_gta6_slug'
SRC = ST / f'projetos/{PASTA}/video/bruto/fonte.mkv'
ALTURA_FONTE = 1080          # 1080, 1440 ou 2160: altura real do vídeo baixado (ffprobe)
fonte = lambda f, t: (SRC, t, ALTURA_FONTE)   # f = rótulo da fonte ('F'); com 2 fontes, devolva o arquivo certo por rótulo

VOZ_MP3 = 'video/bruto/voz-clone.mp3'   # ou a gravação original convertida (sem tratamento nenhum)
GANHO_DB = 1.8      # só ganho linear; nada de VoiceFixer/restauração
RABO = 1.25         # silêncio depois da pergunta final: a música não some embaixo dela e o fim não corta seco (lição do 078)
FECHO_MIN, FECHO_FIM = 0.00, 0.00   # trecho da fonte que pode ir no último plano (embaixo da pergunta)

C = dict(
    NUM='NNN', PASTA=PASTA, fonte=fonte,
    VOZ=VOZ_MP3.replace('bruto/', '').replace('.mp3', '-ganho.wav'),
    MUSICA=ST / 'assets/musica-shorts/NOME-DA-FAIXA.mp3', MUSICA_INICIO=0, MUSICA_LU=24, MUSICA_HP=180,
    # Planos: (início na voz, fim na voz, fonte, início na fonte, centro x 0–1 OU zoom (x, y, h) em px de 1080p, 'o que aparece')
    # Tempos da voz = palavras.json da narração. Centro x no PERSONAGEM (olhar a folha). O último plano fica com fim None (o motor fecha na voz).
    PL=[
        (0.00, 1.50, 'F', 0.00, .50, 'GANCHO · o plano mais forte entra até ~1,7 s'),
        (1.50, 4.80, 'F', 0.00, .50, 'frase 2'),
        (4.80, None, 'F', 0.00, .50, 'pergunta final'),
    ],
    # Texto só no gancho: (de, até, [(texto, 0=branco | 1=amarelo)]); no máximo 2 linhas amarelas; depois tela limpa
    GANCHO=[
        (0.00, 1.50, [('PALAVRA', 0)]),
        (1.50, 4.80, [('PALAVRA', 0), ('FORTE', 1)]),
    ],
    # Setas vermelhas (opcional): dict(de=1.7, ate=3.2, tx=540, ty=900, ang=135, comp=290, curva=.4)
    SETAS=[],
    CTA_FUNDO=('F', 0.00, .50),   # fundo do final de seguir (Insta/TikTok): 6,35 s contínuos da fonte
    CAPA=dict(plano=1, t=0.5, topo=280, tam=120, linhas=[('LINHA BRANCA', 0), ('LINHA AMARELA', 1)]),
)


def preparar_voz(C):
    import subprocess
    P = ST / 'projetos' / C['PASTA']; wav = P / C['VOZ']
    if not wav.exists() or wav.stat().st_mtime < (P / VOZ_MP3).stat().st_mtime:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(P / VOZ_MP3), '-af', f'volume={GANHO_DB}dB,apad=pad_dur={RABO}', '-c:a', 'pcm_f32le', str(wav)], check=True)
    print('  voz:', wav.name)


def ajustar_fecho(C):
    if not FECHO_FIM: return
    dur = S.duracao(ST / 'projetos' / C['PASTA'] / C['VOZ']) + .25
    de, ate, f, ini, *resto = C['PL'][-1]
    ini = max(FECHO_MIN, min(ini, FECHO_FIM - (dur - de)))
    C['PL'][-1] = (de, ate, f, round(ini, 2), *resto)
    print(f'  fecho: voz {dur - .25:.2f}s, plano {de:.2f}-{dur:.2f} na fonte {ini:.2f}-{ini + dur - de:.2f}')


if __name__ == '__main__':
    preparar_voz(C); ajustar_fecho(C)
    if len(sys.argv) > 2 and sys.argv[2] == 'folha':
        C['PL'][-1] = (C['PL'][-1][0], S.duracao(ST / 'projetos' / C['PASTA'] / C['VOZ']) + .25, *C['PL'][-1][2:])
        (ST / 'tmp' / C['NUM']).mkdir(parents=True, exist_ok=True)
        S.folha_fontes(C, ST / f'tmp/{C["NUM"]}/folha-{sys.argv[1]}.png'); sys.exit()
    S.rodar(C)
