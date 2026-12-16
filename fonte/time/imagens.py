#!/usr/bin/env python3
# Prepara as imagens da apresentação ao time (assets/img/time/): recortes das fotos da visita a Pinheiros
# (originais do diagnóstico, 14/10/2026) e as capturas das entregas feitas por fonte/time/capturas.mjs.
#   python3 fonte/time/imagens.py <pasta das capturas>
import sys, pathlib
from PIL import Image, ImageOps
R = pathlib.Path(__file__).resolve().parent.parent.parent
OUT = R / 'assets/img/time'; OUT.mkdir(parents=True, exist_ok=True)
FOTOS = pathlib.Path.home() / 'divina-terra-diagnostico/fotos'
DIAG = pathlib.Path.home() / 'divina-terra-diagnostico/img'
CAP = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None

def faixa(n, y, nome, larg=1600, prop=9 / 16):
    "Recorte horizontal de uma foto em pé: y é a posição da faixa, de 0 (topo) a 1 (pé)."
    im = ImageOps.exif_transpose(Image.open(FOTOS / f'foto-{n}.jpg')).convert('RGB')
    W, H = im.size; h = int(W * prop); y0 = int((H - h) * y)
    im.crop((0, y0, W, y0 + h)).resize((larg, int(larg * prop)), Image.LANCZOS).save(OUT / nome, quality=82, optimize=True, progressive=True)

def em_pe(n, nome, larg=900):
    im = ImageOps.exif_transpose(Image.open(FOTOS / f'foto-{n}.jpg')).convert('RGB')
    im.thumbnail((larg, larg * 2)); im.save(OUT / nome, quality=80, optimize=True, progressive=True)

faixa('53', .45, 'capa.jpg')
faixa('73', .5, 'pinheiros.jpg')
em_pe('75', 'barras.jpg')
for f in ['f16', 'f30', 'f31', 'f61', 'f39', 'f50', 'f03', 'f64']:
    im = Image.open(DIAG / f'{f}.jpg').convert('RGB'); im.thumbnail((640, 640)); im.save(OUT / f'd-{f}.jpg', quality=80, optimize=True)

# Dia da montagem em Pinheiros (30/11/2026): fotos do Google Fotos do Caique, salvas no HD. Caixa recortado sem o rosto de quem atende.
MONT = pathlib.Path('/Volumes/hd caique becker/Mac Caique/Downloads/divina-terra/pinheiros/montagem-30-11')
CORTES = {'antes-caixa': (.22, .34, 1.0, .78), 'depois-caixa': (.0, .36, .78, .80)}  # deitadas, abaixo de quem está no caixa
if MONT.exists():
    for f in sorted(MONT.glob('pinheiros-30-11-*.jpg')):
        n = f.stem.replace('pinheiros-30-11-', '')
        im = ImageOps.exif_transpose(Image.open(f)).convert('RGB')
        if n in CORTES:
            x0, y0, x1, y1 = CORTES[n]; W, H = im.size; im = im.crop((int(W * x0), int(H * y0), int(W * x1), int(H * y1)))
        im = ImageOps.fit(im, (960, 720) if n in CORTES else (720, 960), Image.LANCZOS, centering=(.5, .5))
        im.save(OUT / f'm-{n}.jpg', quality=80, optimize=True, progressive=True)

if CAP:
    def conv(nome, larg, saida=None, corte=None):
        im = Image.open(CAP / f'{nome}.png').convert('RGB')
        if corte: im = im.crop(corte)
        if im.width > larg: im = im.resize((larg, round(im.height * larg / im.width)), Image.LANCZOS)
        im.save(OUT / (saida or f'{nome}.jpg'), quality=84, optimize=True, progressive=True)
    conv('planta', 2000)
    conv('cel-busca', 720)
    for n in ['montar', 'vitrines', 'ajustes', 'devolutiva']: conv(n, 1440)
    for n in ['e-diag', 'e-book', 'e-manual', 'e-exec', 'e-dir', 'e-guia']: conv(n, 800)
tot = sum(p.stat().st_size for p in OUT.iterdir())
print(len(list(OUT.iterdir())), 'imagens,', round(tot / 1e6, 1), 'MB')
