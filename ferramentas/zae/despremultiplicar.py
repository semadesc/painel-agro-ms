# Os blocos do gdal2tiles com reamostragem "average" saem com as bordas pré-multiplicadas pela transparência
# (cor escurecida onde o alfa é parcial). Aqui a cor é restaurada: RGB = RGB x 255 / alfa.
import sys, glob, numpy as np
from PIL import Image
n = 0
for f in glob.glob(sys.argv[1] + "/*/*/*.png"):
    a = np.asarray(Image.open(f).convert("RGBA")).astype(np.float32)
    al = a[..., 3:4]
    semi = (al > 0) & (al < 255)
    if semi.any():
        rgb = np.where(semi, np.clip(a[..., :3] * 255.0 / np.maximum(al, 1), 0, 255), a[..., :3])
        Image.fromarray(np.concatenate([rgb, al], axis=-1).round().astype(np.uint8), "RGBA").save(f)
        n += 1
print("blocos corrigidos:", n)
