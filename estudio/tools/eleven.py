"""Ponte com o ElevenLabs (voz clonada do narrador).

A chave fica SÓ na variável de ambiente ELEVENLABS_API_KEY (do usuário Windows),
colocada por você (nunca no código nem no repositório). Este script nunca imprime nem grava a chave.

Uso:
  py -3.12 tools/eleven.py conta                 # plano e caracteres que sobram
  py -3.12 tools/eleven.py vozes                 # lista vozes (nome + voice_id)
  py -3.12 tools/eleven.py falar VOICE_ID texto.txt saida.mp3 [--modelo eleven_multilingual_v2]
"""
import argparse
import json
import os
import sys

import requests

API = "https://api.elevenlabs.io/v1"


def chave() -> str:
    k = os.environ.get("ELEVENLABS_API_KEY")
    if not k and sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
                k, _ = winreg.QueryValueEx(h, "ELEVENLABS_API_KEY")
        except OSError:
            k = None
    if not k:
        sys.exit("Sem ELEVENLABS_API_KEY. Coloque a SUA chave na variável de ambiente (ver nota Ferramentas e contas).")
    return k.strip()


def get(caminho):
    r = requests.get(API + caminho, headers={"xi-api-key": chave()}, timeout=60)
    if r.status_code != 200:
        sys.exit(f"Erro {r.status_code}: {r.text[:300]}")
    return r.json()


def conta(_):
    s = get("/user/subscription")
    print(f"plano: {s.get('tier')}  usados: {s.get('character_count')}/{s.get('character_limit')} caracteres")


def vozes(_):
    for v in get("/voices").get("voices", []):
        fino = v.get("fine_tuning", {}) or {}
        print(f"{v['voice_id']}  {v.get('category',''):12} {v['name']}  {fino.get('state','') if isinstance(fino.get('state'), str) else ''}")


def falar(a):
    if a.texto.startswith("txt:"):
        texto = a.texto[4:]
    else:
        with open(a.texto, encoding="utf-8") as f:
            texto = f.read().strip()
    corpo = {
        "text": texto,
        "model_id": a.modelo,
        **({"previous_text": a.anterior} if a.anterior else {}),
        **({"next_text": a.seguinte} if a.seguinte else {}),
        **({"seed": a.seed} if a.seed is not None else {}),
        "voice_settings": {"stability": a.estabilidade, "similarity_boost": a.similaridade,
                           "style": a.estilo, "use_speaker_boost": True},
    }
    r = requests.post(f"{API}/text-to-speech/{a.voz}",
                      params={"output_format": a.formato},
                      headers={"xi-api-key": chave(), "Content-Type": "application/json"},
                      data=json.dumps(corpo), timeout=300)
    if r.status_code != 200:
        sys.exit(f"Erro {r.status_code}: {r.text[:300]}")
    with open(a.saida, "wb") as f:
        f.write(r.content)
    print(f"ok: {a.saida} ({len(r.content)//1024} KB, {len(texto)} caracteres)")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("conta").set_defaults(f=conta)
    sub.add_parser("vozes").set_defaults(f=vozes)
    f = sub.add_parser("falar")
    f.add_argument("voz")
    f.add_argument("texto")
    f.add_argument("saida")
    f.add_argument("--modelo", default="eleven_multilingual_v2")
    f.add_argument("--formato", default="mp3_44100_192")
    f.add_argument("--estabilidade", type=float, default=0.45)
    f.add_argument("--similaridade", type=float, default=0.85)
    f.add_argument("--estilo", type=float, default=0.15)
    f.add_argument("--anterior", help="texto que vem antes (só contexto de entonação)")
    f.add_argument("--seguinte", help="texto que vem depois (só contexto)")
    f.add_argument("--seed", type=int)
    f.set_defaults(f=falar)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
