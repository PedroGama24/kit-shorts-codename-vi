"""Folha de quadros: junta PNG/JPG de uma pasta (ou quadros de um vídeo a cada N s) numa grade com o tempo escrito.

Uso:
    py312 tools/folha-quadros.py pasta <pasta-com-qNNNNNN.png> <saida.jpg> [colunas] [fps]
    py312 tools/folha-quadros.py video <video.mp4> <saida.jpg> [a-cada-s] [colunas]
"""
import subprocess, sys, tempfile
from pathlib import Path
import cv2
import numpy as np


def grade(imgs, rotulos, colunas, largura=480):
    h = int(largura * 9 / 16)
    cel = []
    for im, r in zip(imgs, rotulos):
        im = cv2.resize(im, (largura, h), interpolation=cv2.INTER_AREA)
        cv2.rectangle(im, (0, 0), (len(r) * 13 + 12, 26), (0, 0, 0), -1)
        cv2.putText(im, r, (6, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
        cel.append(cv2.copyMakeBorder(im, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=(30, 30, 30)))
    while len(cel) % colunas:
        cel.append(np.zeros_like(cel[0]))
    linhas = [np.hstack(cel[i:i + colunas]) for i in range(0, len(cel), colunas)]
    return np.vstack(linhas)


def mmss(s):
    return f'{int(s // 60)}:{s % 60:04.1f}'


modo, ent, saida = sys.argv[1:4]
if modo == 'pasta':
    col = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    fps = float(sys.argv[5]) if len(sys.argv) > 5 else 30
    arqs = sorted(Path(ent).glob('q*.png'))
    imgs = [cv2.imread(str(a)) for a in arqs]
    rot = [f'{int(a.stem[1:])} · {mmss(int(a.stem[1:]) / fps)}' for a in arqs]
else:
    passo = float(sys.argv[4]) if len(sys.argv) > 4 else 5
    col = int(sys.argv[5]) if len(sys.argv) > 5 else 8
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', ent, '-vf', f'fps=1/{passo},scale=480:270', '-q:v', '3', f'{d}/f%04d.jpg'], check=True)
        arqs = sorted(Path(d).glob('f*.jpg'))
        imgs = [cv2.imread(str(a)) for a in arqs]
    rot = [mmss(i * passo) for i in range(len(imgs))]
cv2.imwrite(saida, grade(imgs, rot, col), [cv2.IMWRITE_JPEG_QUALITY, 85])
print(len(imgs), 'quadros →', saida)
