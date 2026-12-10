"""Narração de short com a voz clonada (ElevenLabs), do jeito aprovado no 075 (02/12/2026).

Uso:
  py -3.12 tools/voz_clone_short.py NNN            # gera corpo + 3 tomadas da pergunta, escolhe e emenda
  py -3.12 tools/voz_clone_short.py NNN --so-emendar   # reusa o que já foi gerado em tmp/NNN-voz/

Entrada: projetos/NNN.*/editor/roteiro-falado.txt
  - todas as linhas menos a última = corpo (uma geração só);
  - última linha = pergunta final (gerada à parte com contexto que prepara pergunta, 3 seeds).
Saída: projetos/NNN.*/video/bruto/voz-clone.mp3 (+ relatório em tmp/NNN-voz/relatorio.txt)
Pergunta: padrão aprovado pelo Pedro em 02/12 (tomada B do 076): contexto "E você, hein? Me fala aí:" antes e "Eu? Uns dois dias, no máximo." depois, 2 tomadas, escolhe sozinho. Nada de "tu": é "você".
Regras: tudo no eleven_multilingual_v2, estabilidade 0,28, estilo 0,5; nunca emendar outro modelo; texto não muda.
"""
import argparse
import glob
import os
import re
import subprocess
import sys
from pathlib import Path

ST = Path(__file__).resolve().parents[1]
VOZ_ID = os.environ.get("ELEVENLABS_VOICE_ID", "")  # voice_id da voz do narrador na SUA conta ElevenLabs (py -3.12 tools/eleven.py vozes)
AJ = ["--estabilidade", "0.28", "--estilo", "0.5"]


def sh(*a, **k):
    return subprocess.run(list(a), check=True, capture_output=True, text=True, **k)


def eleven(*a):
    subprocess.run([sys.executable, str(ST / "tools/eleven.py"), "falar", VOZ_ID, *a, *AJ], check=True)


def dur(p):
    return float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)).stdout)


def vol(args):
    r = subprocess.run(["ffmpeg", "-hide_banner", *args, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.search(r"mean_volume: (-?[\d.]+)", r).group(1))


def medir(p, tmp):
    import numpy as np
    import parselmouth
    w = tmp / (Path(p).stem + ".wav")
    sh("ffmpeg", "-v", "error", "-y", "-i", str(p), "-ac", "1", "-ar", "22050", str(w))
    pt = parselmouth.Sound(str(w)).to_pitch_ac(time_step=0.01, pitch_floor=70, pitch_ceiling=450)
    f = pt.selected_array["frequency"]; t = pt.xs(); ok = f > 0; f = f[ok]; t = t[ok]
    st = 12 * np.log2(f / np.median(f)); d = t[-1]
    antes = st[t <= d - 0.8]
    # subida da pergunta: pico nos últimos 0,8 s contra a base (percentil 30) do começo da frase.
    # Calibrado no 075: pergunta aprovada = 11,1; a reprovada ("não teve emoção de pergunta") = 4,2.
    return float(st[t > d - 0.8].max() - np.percentile(antes, 30)) if len(antes) else -99, float(np.median(f))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("nnn"); ap.add_argument("--so-emendar", action="store_true")
    ap.add_argument("--tomadas", type=int, default=2)
    ap.add_argument("--forcar", help="usar esta tomada da pergunta (ex.: q-9), escolhida pelo Pedro")
    ap.add_argument("--mais", type=int, default=0, help="gera N tomadas novas da pergunta (seeds seguintes) e reescolhe")
    a = ap.parse_args()
    if not VOZ_ID:
        sys.exit("Sem ELEVENLABS_VOICE_ID. Rode tools/eleven.py vozes e coloque o voice_id na variável de ambiente.")
    proj = Path(glob.glob(str(ST / f"projetos/{a.nnn}.*"))[0])
    tmp = ST / f"tmp/{a.nnn}-voz"; tmp.mkdir(parents=True, exist_ok=True)
    linhas = [l.strip() for l in (proj / "editor/roteiro-falado.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    corpo_txt, pergunta = "\n".join(linhas[:-1]), linhas[-1]
    (tmp / "corpo.txt").write_text(corpo_txt, encoding="utf-8")
    if not a.so_emendar:
        eleven(str(tmp / "corpo.txt"), str(tmp / "corpo.mp3"), "--seguinte", pergunta)
        for s in range(9, 9 + a.tomadas):
            eleven(f"txt:{pergunta}", str(tmp / f"q-{s}.mp3"), "--seed", str(s),
                   "--anterior", f"{linhas[-2]} E você, hein? Me fala aí:",
                   "--seguinte", "Eu? Uns dois dias, no máximo.")
    if a.mais:
        ja = len(list(tmp.glob("q-*.mp3")))
        for s in range(ja + 1, ja + 1 + a.mais):
            eleven(f"txt:{pergunta}", str(tmp / f"q-{s}.mp3"), "--seed", str(s),
                   "--anterior", f"{linhas[-2]} E você, hein? Me fala aí:",
                   "--seguinte", "Eu? Uns dois dias, no máximo.")
    _, tom_corpo = medir(tmp / "corpo.mp3", tmp)
    # confere por transcrição se a tomada falou a pergunta (às vezes o modelo fala o texto de contexto no lugar)
    from faster_whisper import WhisperModel
    import unicodedata
    def norm(x):
        x = unicodedata.normalize("NFKD", x.lower()); return re.sub(r"[^a-z ]", "", "".join(c for c in x if not unicodedata.combining(c)))
    alvo = set(w for w in norm(pergunta).split() if len(w) > 3)
    wm = WhisperModel("small", compute_type="int8")
    tomadas = []; descartes = []
    for q in sorted(tmp.glob("q-*.mp3")):
        txt = norm(" ".join(x.text for x in wm.transcribe(str(q), language="pt")[0]))
        if len(alvo & set(txt.split())) < max(1, len(alvo) - 1) or len(txt.split()) > len(pergunta.split()) + 3:
            descartes.append(f"{q.name} DESCARTADA (falou: {txt})"); continue
        subida, tom = medir(q, tmp)
        dif = abs(12 * __import__("math").log2(tom / tom_corpo))
        tomadas.append((subida - 3 * max(0, dif - 3), subida, dif, q))
    tomadas.sort(reverse=True)
    rel = [f"tom do corpo {tom_corpo:.0f} Hz"] + descartes + [f"{q.name}: sobe {s:.1f} st, tom a {d:.1f} st do corpo" for _, s, d, q in tomadas]
    melhor = tmp / f"{a.forcar}.mp3" if a.forcar else tomadas[0][3]
    ref = vol(["-i", str(tmp / "corpo.mp3")]); g = ref - vol(["-i", str(melhor)])
    trim = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
    F = "aresample=44100,aformat=sample_rates=44100:channel_layouts=mono"
    out = proj / "video/bruto/voz-clone.mp3"
    fc = (f"[0:a]{F},areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse[a];"
          f"[1:a]{F},{trim},volume={g:.2f}dB[b];anullsrc=r=44100:cl=mono,atrim=0:0.35[p];"
          f"anullsrc=r=44100:cl=mono,atrim=0:0.3[p2];[a][p][b][p2]concat=n=4:v=0:a=1[o]")
    sh("ffmpeg", "-v", "error", "-y", "-i", str(tmp / "corpo.mp3"), "-i", str(melhor), "-filter_complex", fc,
       "-map", "[o]", "-c:a", "libmp3lame", "-b:a", "192k", str(out))
    rel.append(f"escolhida: {melhor.name} · saída {out.relative_to(ST)} ({dur(out):.2f} s)")
    (tmp / "relatorio.txt").write_text("\n".join(rel), encoding="utf-8")
    print("\n".join(rel))


if __name__ == "__main__":
    main()
