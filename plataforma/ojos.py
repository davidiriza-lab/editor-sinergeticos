"""Ojos de la persona en cada cuadro (versión Windows/Linux de ojos.swift), para difuminar ojeras en piel.py.
Uso: ojos <carpeta de cuadros .jpg>  → una línea por cuadro: "n  ix0 ix1 iy0 iy1  dx0 dx1 dy0 dy1" (px, 0 = arriba;
ojo izquierdo y derecho de la imagen) o "n -1" si no hay cara
"""
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2
from comun import modelo

det = None
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.jpg"))):
    n = int(os.path.basename(f)[:5]); img = cv2.imread(f)
    if img is None: print(n, -1); continue
    H, W = img.shape[:2]; s = 640 / max(H, W); peq = cv2.resize(img, (round(W * s), round(H * s)))
    if det is None: det = cv2.FaceDetectorYN.create(modelo("yunet.onnx"), "", (peq.shape[1], peq.shape[0]), 0.6, 0.3, 5000)
    det.setInputSize((peq.shape[1], peq.shape[0])); _, caras = det.detect(peq)
    if caras is None or not len(caras): print(n, -1); continue
    c = max(caras, key=lambda r: r[2] * r[3]) / s
    fw = c[2]; ew, eh = fw * .22, fw * .1          # YuNet da el centro de cada ojo: caja del tamaño típico del ojo
    ojos = sorted([(c[4], c[5]), (c[6], c[7])])
    v = []
    for x, y in ojos: v += [x - ew / 2, x + ew / 2, y - eh / 2, y + eh / 2]
    print(n, " ".join(f"{q:.1f}" for q in v), flush=True)
