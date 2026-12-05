"""Qué modelo de voz a texto (Whisper) usa el editor.

El instalador deja el LIGERO (≈480 MB): con él ya se puede editar. El COMPLETO (≈1.6 GB) es opcional: escribe mejor los
nombres propios y aguanta mejor a quien habla rápido o con ruido. Se baja con `instalar.sh voz-completa`
(`instalar.ps1 voz-completa` en Windows) y desde ese momento el editor lo usa solo: la elección queda en herramientas/voz.txt.
WHISPER_MODELO, si existe, manda sobre todo lo demás.
"""
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARCA = os.path.join(RAIZ, "herramientas", "voz.txt")
LIGERO, COMPLETO = "mlx-community/whisper-small-mlx", "mlx-community/whisper-large-v3-turbo"   # fuera de Mac: «small» y «large-v3-turbo» de faster-whisper


def elegido():
    """«completo» o «ligero», según lo que dejó el instalador."""
    try: return "completo" if open(MARCA, encoding="utf-8").read().strip() == "completo" else "ligero"
    except OSError: return "ligero"


def modelo():
    return os.environ.get("WHISPER_MODELO") or (COMPLETO if elegido() == "completo" else LIGERO)
