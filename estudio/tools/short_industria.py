"""Short no PADRÃO DA INDÚSTRIA (ref. Cloide; aprovado pelo Pedro no 065 RICO v3, 23/11/2026).

Cada projeto tem um `editor/config.py` com os dados (planos, gancho, setas, capa) e chama:
    py -3.12 projetos/<NNN.pasta>/editor/config.py v1 [youtube|social|capa|tudo]
Saídas em edicoes/<NNN.pasta>/: video-vN.mp4 (YouTube), video-vN_insta.mp4, video-vN_tiktok.mp4 (com o final de seguir), capa-vN.jpg.

O que está aqui (cada item veio de um pedido do Pedro):
- jogo em 76 % da altura, a mesma cena borrada atrás (faixas claras, sem escurecer);
- recorte de cada plano centrado no PERSONAGEM (o config dá o centro x de cada plano);
- cor por cena: mede brilho/saturação e leva pra faixa da ref (brilho ~112, curva S, saturação, vibrance, nitidez);
- texto só no gancho: Montserrat Black Italic, branco com contorno preto e sombra, continuação amarela→laranja embaixo,
  palavra nova entra com um pulo; depois do gancho a tela fica limpa;
- setas vermelhas sólidas com contorno preto;
- voz: o arquivo original da gravação, sem VoiceFixer (Pedro 27/11, "tira ele, não usa mais"); música a −24 LU dela com o grave cortado em 180 Hz (padrão desde 27/11, 070 v4), o vídeo todo;
- Insta/TikTok: o mesmo vídeo + final de seguir (logo CVI, pílula SEGUE com o ícone da rede, narração do final), música por baixo até o fim;
- capa 1080x1920 igual às do Cloide: quadro limpo com o personagem + gancho em duas linhas.
"""
import json, math, os, re, statistics, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ST = Path(__file__).resolve().parent.parent
FONTE = str(ST / 'assets/fontes/Montserrat-BlackItalic.ttf')  # Montserrat Italic [wght], usada em 900
FPS, W, H = 60, 1080, 1920
BH = round(H * .76); BY = (H - BH) // 2; ASP = W / BH
ALVO_Y, ALVO_SAT = 112, 14.0
AMARELO = ((255, 226, 40), (255, 150, 0)); BRANCO = ((255, 255, 255), (222, 222, 226))


def duracao(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)]).decode())


def lufs(args):
    """args já com '-af ...ebur128'"""
    err = subprocess.run(['ffmpeg', '-hide_banner', *args, '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', err)[-1])


# ---------- imagem ----------
def medir(arq, t, dur, x, y, w, h):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-t', f'{dur:.3f}', '-i', str(arq), '-vf',
                          f'fps=3,crop={w}:{h}:{x}:{y},scale=360:-2,signalstats,metadata=print:file=-', '-f', 'null', '-'], capture_output=True, text=True).stdout
    d = {}
    for l in out.splitlines():
        m = re.search(r'signalstats.(YAVG|SATAVG)=([\d.]+)', l)
        if m: d.setdefault(m[1], []).append(float(m[2]))
    return statistics.mean(d['YAVG']), statistics.mean(d['SATAVG'])


def grade(arq, t, dur, x, y, w, h, extra=None):
    ya, sa = medir(arq, t, dur, x, y, w, h)
    p = min(1.0, max(0.62, math.log(ALVO_Y / 255) / math.log(max(ya, 20) / 255)))
    sat = min(1.5, max(1.15, ALVO_SAT / max(sa, 4) * .72))
    if extra: p = extra.get('curva', p); sat = extra.get('sat', sat)
    print(f'    brilho {ya:.0f} sat {sa:.1f} -> curva {p:.2f} sat x{sat:.2f}')
    return (f"lutyuv=y='clip(255*pow(val/255,{p:.3f}),0,255)',"
            f"curves=master='0/0 0.12/0.07 0.5/0.52 0.82/0.9 1/1',"
            f"eq=saturation={sat:.2f},vibrance=intensity=0.35,unsharp=5:5:0.9:5:5:0")


def recorte(c, alt):
    """c = centro x (0-1) do recorte vertical, ou (x, y, h) em px de 1080p (zoom)."""
    k = alt / 1080
    if isinstance(c, (tuple, list)) and len(c) == 4:   # (x, y, w, h) px de 1080p: encaixa inteiro na largura (27/11, 070)
        return tuple(round(v * k) for v in c)
    if isinstance(c, (tuple, list)):
        x, y, h = (round(v * k) for v in c); return x, y, round(h * ASP), h
    w = round(alt * ASP); lw = round(alt * 16 / 9)
    x = min(max(round(c * lw - w / 2), 0), lw - w); return x, 0, w, alt


def render_plano(C, saida, f, ini, dur, c, extra=None):
    arq, t, alt = C['fonte'](f, ini)
    x, y, w, h = recorte(c, alt)
    print(f'  {saida.name}: {f} {ini:.2f} +{dur:.2f}')
    g = grade(arq, t, dur, x, y, w, h, extra)
    encaixa = isinstance(c, (tuple, list)) and len(c) == 4
    esc = f"scale={W}:{BH}:force_original_aspect_ratio=decrease:flags=lanczos" if encaixa else f"scale={W}:{BH}:flags=lanczos"
    pos = f"(W-w)/2:{BY}+({BH}-h)/2" if encaixa else f"0:{BY}"
    vf = (f"[0:v]fps={FPS},split[a][b];"
          f"[a]scale=-2:{H},crop={W}:{H},gblur=sigma=28,eq=brightness=-0.04:saturation=1.25[bg];"
          f"[b]crop={w}:{h}:{x}:{y},{esc},{g}[fg];"
          f"[bg][fg]overlay={pos},setsar=1[v]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', str(arq), '-t', f'{dur:.4f}',
                    '-filter_complex', vf, '-map', '[v]', '-an', '-c:v', 'libx264', '-preset', 'fast', '-crf', '12',
                    '-pix_fmt', 'yuv420p', '-r', str(FPS), str(saida)], check=True)
    return saida


# ---------- texto ----------
def fnt(tam):
    f = ImageFont.truetype(FONTE, tam)
    try: f.set_variation_by_axes([900])
    except Exception: pass
    return f


def gradiente(w, h, c1, c2):
    g = Image.new('RGBA', (w, h)); px = g.load()
    for yy in range(h):
        t = yy / max(h - 1, 1); c = tuple(round(c1[k] + (c2[k] - c1[k]) * t) for k in range(3)) + (255,)
        for xx in range(w): px[xx, yy] = c
    return g


def img_linha(txt, am, tam, maxw=W - 80):
    f = fnt(tam); bb = f.getbbox(txt)
    while bb[2] - bb[0] > maxw:
        tam -= 3; f = fnt(tam); bb = f.getbbox(txt)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad = 40; cw, ch = tw + 2 * pad, th + 2 * pad
    x, yy = pad - bb[0], pad - bb[1]
    sw = max(5, round(tam * .07))
    mask = Image.new('L', (cw, ch)); ImageDraw.Draw(mask).text((x, yy), txt, font=f, fill=255)
    borda = Image.new('L', (cw, ch)); ImageDraw.Draw(borda).text((x, yy), txt, font=f, fill=255, stroke_width=sw, stroke_fill=255)
    img = Image.new('RGBA', (cw, ch))
    sh = Image.new('RGBA', (cw, ch), (0, 0, 0, 0)); sh.putalpha(borda.filter(ImageFilter.GaussianBlur(sw)).point(lambda v: v * .7))
    img.alpha_composite(sh, (round(sw * .6), sw))
    preto = Image.new('RGBA', (cw, ch), (10, 10, 12, 255)); preto.putalpha(borda); img.alpha_composite(preto)
    gr = Image.new('RGBA', (cw, ch)); gr.paste(gradiente(cw, th + 8, *(AMARELO if am else BRANCO)), (0, pad - 4)); gr.putalpha(mask)
    img.alpha_composite(gr)
    return img, th


TAM_BRANCO, TAM_AMARELO, TOPO = 100, 104, 190


def pulo(im, t0, t, frames=6, forca=.22):
    """palavra nova: escala 1+forca → 1 e alfa 0 → 1"""
    u = min(1, max(0, (t - t0) * FPS / frames)); esc = 1 + forca * (1 - u) ** 2
    alfa = min(1, max(0, (t - t0) * FPS / 3))
    cw, ch = im.size
    im2 = im.resize((round(cw * esc), round(ch * esc)), Image.BILINEAR) if esc != 1 else im
    if alfa < 1:
        a = im2.getchannel('A').point(lambda v: v * alfa); im2 = im2.copy(); im2.putalpha(a)
    return im2


def gravar_video(saida, n, desenha):
    proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                             '-c:v', 'qtrle', str(saida)], stdin=subprocess.PIPE)
    for q in range(n):
        fr = Image.new('RGBA', (W, H)); desenha(fr, q / FPS); proc.stdin.write(fr.tobytes())
    proc.stdin.close(); proc.wait()
    return saida


def video_gancho(C, saida):
    G = C['GANCHO']; cache = {}
    def linha(txt, am):
        if (txt, am) not in cache: cache[(txt, am)] = img_linha(txt, am, TAM_AMARELO if am else TAM_BRANCO)
        return cache[(txt, am)]
    def desenha(fr, t):
        ativo = next(((i, g) for i, g in enumerate(G) if g[0] <= t < g[1]), None)
        if not ativo: return
        i, (de, ate, linhas) = ativo
        ant = G[i - 1][2] if i else []
        y = TOPO
        for k, (txt, am) in enumerate(linhas):
            im, th = linha(txt, am)
            nova = not (k < len(ant) and ant[k] == (txt, am))
            im2 = pulo(im, de, t) if nova else im
            fr.alpha_composite(im2, (round(W / 2 - im2.size[0] / 2), round(y + th / 2 - im2.size[1] / 2)))
            y += th + 8
    return gravar_video(saida, round(G[-1][1] * FPS) + 1, desenha)


# ---------- setas ----------
def img_seta(ponta, ang, comp=290, curva=.4):
    S = 2; img = Image.new('RGBA', (W * S, H * S))
    a = math.radians(ang); tx, ty = ponta[0] * S, ponta[1] * S; comp *= S
    ux, uy = math.cos(a), -math.sin(a)
    sx, sy = tx + ux * comp, ty + uy * comp
    nx, ny = -uy, ux
    mx, my = (tx + sx) / 2 + nx * comp * curva, (ty + sy) / 2 + ny * comp * curva
    cab, larg = 110 * S, 84 * S
    pts = [((1 - t) ** 2 * sx + 2 * (1 - t) * t * mx + t * t * tx, (1 - t) ** 2 * sy + 2 * (1 - t) * t * my + t * t * ty) for t in (i / 60 for i in range(61))]
    j = next(k for k in range(len(pts) - 1, -1, -1) if math.hypot(pts[k][0] - tx, pts[k][1] - ty) >= cab)
    corpo = pts[:j + 1]; bx, by = corpo[-1]
    dx, dy = tx - bx, ty - by; n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
    esq, dir_ = [], []
    for k, (px, py) in enumerate(corpo):
        q = corpo[min(k + 1, len(corpo) - 1)]; r = corpo[max(k - 1, 0)]
        tx2, ty2 = q[0] - r[0], q[1] - r[1]; m = math.hypot(tx2, ty2) or 1; tx2, ty2 = tx2 / m, ty2 / m
        lw = (6 + 30 * (k / (len(corpo) - 1)) ** .8) * S
        esq.append((px - ty2 * lw, py + tx2 * lw)); dir_.append((px + ty2 * lw, py - tx2 * lw))
    cabeca = [(bx - dy * larg, by + dx * larg), (tx, ty), (bx + dy * larg, by - dx * larg)]
    poly = esq + cabeca + dir_[::-1]
    sombra = Image.new('RGBA', img.size); ImageDraw.Draw(sombra).polygon([(p[0] + 8 * S, p[1] + 10 * S) for p in poly], fill=(0, 0, 0, 150))
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(8 * S)))
    ImageDraw.Draw(img).polygon(poly, fill=(236, 16, 16, 255), outline=(8, 8, 10, 255), width=7 * S)
    return img.resize((W, H), Image.LANCZOS)


# ---------- final de seguir (Insta/TikTok) ----------
CTA_DUR = 6.35


def video_cta(rede, saida):
    logo = Image.open(ST / 'assets/marca-cvi.png').convert('RGBA'); lw = 600; logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
    pil = Image.open(ST / f'assets/cta/pilula-{rede}.png').convert('RGBA'); ph = 170; pil = pil.resize((round(pil.width * ph / pil.height), ph), Image.LANCZOS)
    pal = json.load(open(ST / f'assets/cta/cta-{rede}-palavras.json', encoding='utf8'))
    pulsos = [p['s'] for p in pal if p['w'].lower().startswith('segue')]
    # pedaços de frase (não palavra solta): SEGUE A GENTE AGORA / NO INSTAGRAM / TODO DIA TEM / SEGREDO NOVO / DO GTA 6 / E QUEM NÃO SEGUE / FICA DE FORA
    quebra = ['no', 'todo', 'segredo', 'do', 'e', 'fica']; grupos, atual = [], []
    for k, p in enumerate(pal):
        w = re.sub(r'[.,!?]', '', p['w']).lower()
        if quebra and w == quebra[0] and atual: grupos.append(atual); atual = []; quebra.pop(0)
        atual.append(k)
    grupos.append(atual)
    pal = [{'w': ' '.join(re.sub(r'[.,!?]', '', pal[k]['w']) for k in g), 's': pal[g[0]]['s'], 'e': pal[g[-1]]['e']} for g in grupos]
    cache = {}
    def palavra(i):
        if i not in cache:
            cache[i] = img_linha(pal[i]['w'].upper(), True, 100)
        return cache[i]
    def desenha(fr, t):
        im = pulo(logo, 0, t, 8, .3); fr.alpha_composite(im, (round(W / 2 - im.size[0] / 2), round(700 - im.size[1] / 2)))
        esc = 1
        for p0 in pulsos:
            if 0 <= t - p0 < .3: esc = 1 + .12 * math.sin(math.pi * (t - p0) / .3)
        im = pulo(pil, .15, t, 8, .3)
        if esc != 1: im = im.resize((round(im.width * esc), round(im.height * esc)), Image.BILINEAR)
        fr.alpha_composite(im, (round(W / 2 - im.size[0] / 2), round(1120 - im.size[1] / 2)))
        i = max((k for k, p in enumerate(pal) if p['s'] <= t), default=None)
        if i is not None and t < pal[-1]['e'] + .4:
            im, th = palavra(i); im = pulo(im, pal[i]['s'], t, 5, .18)
            fr.alpha_composite(im, (round(W / 2 - im.size[0] / 2), round(1430 - im.size[1] / 2)))
    return gravar_video(saida, round(CTA_DUR * FPS), desenha)


# ---------- montagem ----------
def preparar(C, V, so):
    P = C['P']; TMP = ST / 'tmp' / C['NUM']; (TMP / 'planos').mkdir(parents=True, exist_ok=True)
    planos = []
    for i, (de, ate, f, ini, c, nota, *ex) in enumerate(C['PL']):
        o = TMP / 'planos' / f'{V}-{i:02d}.mp4'
        if not o.exists() or so == 'todos' or (so and str(i) in so.split(',')):
            render_plano(C, o, f, ini, ate - de, c, ex[0] if ex else None)
        planos.append(o)
    return TMP, planos


def camadas_base(C, V, TMP):
    cam = [(0, C['GANCHO'][-1][1], video_gancho(C, TMP / f'{V}-gancho.mov'))]
    for i, s in enumerate(C['SETAS']):
        p = TMP / f'{V}-seta{i}.png'; img_seta((s['tx'], s['ty']), s['ang'], s.get('comp', 290), s.get('curva', .4)).save(p)
        cam.append((s['de'], s['ate'], p))
    return cam


def mfiltro(C):
    """EQ da música. MUSICA_HP (Hz) corta o grave, como nos shorts do Cloide (27/11, 070 v3)."""
    hp = C.get('MUSICA_HP', 180)
    return (f'highpass=f={hp}:p=2,' if hp else '') + 'equalizer=f=2500:t=q:w=1:g=-5,equalizer=f=1000:t=q:w=1:g=-2'


def mvol(C, inicio, dur, voz):
    m = lufs(['-ss', str(inicio), '-t', f'{dur:.2f}', '-i', str(C['MUSICA']), '-af', mfiltro(C) + ',ebur128'])
    v = lufs(['-i', str(voz), '-af', 'ebur128'])
    vol = 10 ** ((v - C.get('MUSICA_LU', 24) - m) / 20)
    print(f'  música {m:.1f} LUFS, voz {v:.1f} → volume {vol:.4f} (−{C.get("MUSICA_LU", 24)} LU)')
    return vol


def juntar(C, V, saida, planos, cam, dur, rede=None):
    TMP = ST / 'tmp' / C['NUM']; voz = C['P'] / C['VOZ']
    lista = TMP / f'planos-{V}-{rede or "yt"}.txt'; lista.write_text(''.join(f"file '{p.as_posix()}'\n" for p in planos))
    total = dur + (CTA_DUR if rede else 0)
    vol = mvol(C, C.get('MUSICA_INICIO', 0), total, voz)
    args = ['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lista)]
    for _, _, c in cam: args += (['-i', str(c)] if str(c).endswith('.mov') else ['-loop', '1', '-framerate', str(FPS), '-i', str(c)])
    args += ['-i', str(voz), '-ss', str(C.get('MUSICA_INICIO', 0)), '-i', str(C['MUSICA'])]
    nv = len(cam); iv, im = nv + 1, nv + 2
    if rede: args += ['-i', str(ST / f'assets/cta/cta-{rede}.wav')]
    fc, ant = [], '0:v'
    for k, (de, ate, c) in enumerate(cam):
        if str(c).endswith('.mov'):
            fc.append(f"[{k + 1}:v]format=rgba,setpts=PTS-STARTPTS+{de}/TB[c{k}]")
        else:
            fc.append(f"[{k + 1}:v]format=rgba,trim=0:{ate + .1}[c{k}]")
        fc.append(f"[{ant}][c{k}]overlay=0:0:enable='between(t,{de},{ate - 0.001})':eof_action=pass[o{k}]"); ant = f'o{k}'
    fc.append(f"[{ant}]trim=0:{total},setpts=PTS-STARTPTS[v]")
    fc.append(f"[{im}:a]atrim=0:{total},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,{mfiltro(C)},volume={vol:.4f},afade=t=out:st={total - 1.5}:d=1.5[m]")
    fc.append(f"[{iv}:a]aformat=sample_rates=48000:channel_layouts=stereo,apad,atrim=0:{total}[vz]")
    if rede:
        ms = round(dur * 1000)
        fc.append(f"[{im + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms},apad,atrim=0:{total}[ct]")
        fc.append("[vz][ct][m]amix=inputs=3:duration=first:normalize=0,volume=1.19,aresample=192000,alimiter=limit=0.84:level=0,aresample=48000,aformat=sample_rates=48000[a]")
    else:
        fc.append("[vz][m]amix=inputs=2:duration=first:normalize=0,volume=1.19,aresample=192000,alimiter=limit=0.84:level=0,aresample=48000,aformat=sample_rates=48000[a]")
    args += ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
             '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', f'{total:.3f}', str(saida)]
    subprocess.run(args, check=True)
    print('  →', saida, f'{total:.2f}s')


def capa(C, V):
    """capa igual às do Cloide: quadro limpo (sem seta) + gancho em 2 linhas no alto"""
    cfg = C['CAPA']; TMP = ST / 'tmp' / C['NUM']
    de, ate, f, ini, c, *_ = C['PL'][cfg['plano']]
    q = TMP / f'{V}-capa-quadro.mp4'
    render_plano(C, q, f, ini + cfg.get('t', 0), .2, cfg.get('recorte', c))
    fr = TMP / f'{V}-capa-quadro.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(q), '-frames:v', '1', str(fr)], check=True)
    img = Image.open(fr).convert('RGBA'); y = cfg.get('topo', TOPO)
    for txt, am in cfg['linhas']:
        im, th = img_linha(txt, am, cfg.get('tam', 118))
        img.alpha_composite(im, (round(W / 2 - im.size[0] / 2), round(y + th / 2 - im.size[1] / 2))); y += th + 10
    if cfg.get('seta'): img.alpha_composite(img_seta((cfg['seta']['tx'], cfg['seta']['ty']), cfg['seta']['ang']))
    saida = ST / 'edicoes' / C['PASTA'] / f'capa-{V}.jpg'
    img.convert('RGB').save(saida, quality=90); print('  →', saida)
    return saida


def rodar(C):
    V = sys.argv[1] if len(sys.argv) > 1 else 'v1'
    o_que = sys.argv[2] if len(sys.argv) > 2 else 'tudo'
    C['P'] = ST / 'projetos' / C['PASTA']
    (ST / 'edicoes' / C['PASTA']).mkdir(parents=True, exist_ok=True)
    dur = duracao(C['P'] / C['VOZ']) + .25
    C['PL'][-1] = (C['PL'][-1][0], dur, *C['PL'][-1][2:])
    so = os.environ.get('SO')
    if o_que in ('youtube', 'social', 'tudo'):
        TMP, planos = preparar(C, V, so)
        cam = camadas_base(C, V, TMP)
        if o_que in ('youtube', 'tudo'):
            juntar(C, V, ST / 'edicoes' / C['PASTA'] / f'video-{V}.mp4', planos, cam, dur)
        if o_que in ('social', 'tudo'):
            f, ini, cx = C['CTA_FUNDO']
            fundo = TMP / 'planos' / f'{V}-cta-fundo.mp4'
            if not fundo.exists() or so == 'todos': render_plano(C, fundo, f, ini, CTA_DUR, cx)
            for rede in ('insta', 'tiktok'):
                ov = video_cta(rede, TMP / f'{V}-cta-{rede}.mov')
                juntar(C, V, ST / 'edicoes' / C['PASTA'] / f'video-{V}_{rede}.mp4', planos + [fundo], cam + [(dur, dur + CTA_DUR, ov)], dur, rede)
    if o_que in ('capa', 'tudo'):
        capa(C, V)


def folha_fontes(C, saida, idx=None):
    """4 quadros de cada plano (fonte inteira, grade de 10 %) pra decidir o centro do recorte no personagem"""
    linhas = []
    for i, (de, ate, f, ini, c, nota, *_) in enumerate(C['PL']):
        if idx and i not in idx: continue
        d = (ate or de + 3) - de; ins = []
        for fr in (0, .33, .66, .97):
            arq, t, alt = C['fonte'](f, ini + d * fr); ins += ['-ss', f'{t:.3f}', '-i', str(arq)]
        g = 'drawgrid=w=iw/10:h=ih:t=4:c=cyan@0.8'
        fc = ';'.join(f'[{k}:v]scale=1920:1080,{g},scale=480:270[x{k}]' for k in range(4)) + ';[x0][x1][x2][x3]hstack=4'
        o = Path(saida).with_name(f'{Path(saida).stem}-{i:02d}.png')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-frames:v', '1', '-filter_complex', fc, str(o)], check=True); linhas.append(o)
    for parte in range(0, len(linhas), 9):
        grupo = linhas[parte:parte + 9]
        subprocess.run(['ffmpeg', '-v', 'error', '-y'] + sum([['-i', str(x)] for x in grupo], []) + ['-filter_complex', f'vstack={len(grupo)}' if len(grupo) > 1 else 'null',
                        str(Path(saida).with_name(f'{Path(saida).stem}-{parte // 9}.png'))], check=True)
