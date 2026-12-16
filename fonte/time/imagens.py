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

# Antes e depois da prateleira: foto da visita de 14/10 (diagnóstico) e a mesma prateleira, ou a mesma categoria,
# depois da montagem (fotos do Caique, copiadas para o HD). Recorte (x0, y0, largura) em fração da foto; p = 3:4 em pé, l = 4:3 deitada.
DEP = pathlib.Path('/Volumes/hd caique becker/Mac Caique/Downloads/divina-terra/pinheiros/depois-montagem')
def wz(h): return DEP / f'WhatsApp Image 2026-12-16 at {h}.jpeg'
AD = [('foco-antes', FOTOS / 'foto-70.jpg', (0, 0, 1), 'p'), ('foco-depois', wz('09.12.32 (3)'), (.06, .07, .88), 'p'),
      ('polvilho-antes', FOTOS / 'foto-82.jpg', (0, 0, 1), 'p'), ('polvilho-depois', wz('09.12.31 (1)'), (.24, .12, .72), 'p'),
      ('essential-antes', FOTOS / 'foto-36.jpg', (0, 0, 1), 'p'), ('essential-depois', wz('09.12.30 (3)'), (0, .14, 1), 'l'),
      ('omega-depois', wz('09.12.31 (2)'), (.12, .2, .76), 'l'),
      ('puravida-antes', FOTOS / 'foto-72.jpg', (0, .2, 1), 'l'), ('puravida-depois', wz('09.12.35 (3)'), (0, .22, .9), 'l'),
      ('chas-antes', FOTOS / 'foto-54.jpg', (0, 0, 1), 'l'), ('chas-depois', wz('09.12.32 (1)'), (.04, .08, .92), 'l'),
      ('ponta-antes', FOTOS / 'foto-48.jpg', (.12, 0, .82), 'p'), ('ponta-depois', wz('09.12.30 (1)'), (.14, .03, .8), 'p')]
LUPAS = [('omega', .35, .365, .17), ('crealift', .64, .485, .15), ('mg', .365, .575, .13)]  # centro e lado, na foto da ponta da Essential
if DEP.exists():
    for n, f, (x0, y0, wf), fmt in AD:
        im = ImageOps.exif_transpose(Image.open(f)).convert('RGB'); W, H = im.size
        cw = int(W * wf); ch = int(cw * (4 / 3 if fmt == 'p' else 3 / 4)); X, Y = int(W * x0), int(H * y0)
        assert X + cw <= W + 2 and Y + ch <= H + 2, n
        im = im.crop((X, Y, min(W, X + cw), min(H, Y + ch))).resize((720, 960) if fmt == 'p' else (960, 720), Image.LANCZOS)
        im.save(OUT / f'ad-{n}.jpg', quality=80, optimize=True, progressive=True)
    im = ImageOps.exif_transpose(Image.open(wz('09.12.30 (1)'))).convert('RGB'); W, H = im.size
    for n, cx, cy, s in LUPAS:
        S = int(W * s); X, Y = int(W * cx - S / 2), int(H * cy - S / 2)
        im.crop((X, Y, X + S, Y + S)).resize((300, 300), Image.LANCZOS).save(OUT / f'ad-lupa-{n}.jpg', quality=82, optimize=True)
    # Selfie do fim: a câmera da frente espelha a foto (a camiseta da 75 LAB aparece ao contrário); desvira e recorta 4:3.
    im = ImageOps.mirror(ImageOps.exif_transpose(Image.open(wz('09.12.33 (1)'))).convert('RGB')); W, H = im.size
    cw = int(W * .92); ch = int(cw * 3 / 4); Y = int(H * .07)
    im.crop((0, Y, cw, Y + ch)).resize((960, 720), Image.LANCZOS).save(OUT / 'ad-time.jpg', quality=82, optimize=True, progressive=True)
    # Capa: o símbolo da Divina Terra na parede de tijolo de Pinheiros (recorte quadrado, vira disco) e o corredor da loja montada (fundo 16:9).
    im = ImageOps.exif_transpose(Image.open(wz('09.12.33 (3)'))).convert('RGB'); W, H = im.size
    S = int(W * .29); X, Y = int(W * .554 - S / 2), int(H * .214 - S / 2)
    im.crop((X, Y, X + S, Y + S)).resize((760, 760), Image.LANCZOS).save(OUT / 'capa-emblema.jpg', quality=84, optimize=True, progressive=True)
    im = ImageOps.exif_transpose(Image.open(wz('09.12.34 (4)'))).convert('RGB'); W, H = im.size
    ch = int(W * 9 / 16); Y = int(H * .12)
    im.crop((0, Y, W, Y + ch)).resize((1600, 900), Image.LANCZOS).save(OUT / 'capa-loja.jpg', quality=72, optimize=True, progressive=True)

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
