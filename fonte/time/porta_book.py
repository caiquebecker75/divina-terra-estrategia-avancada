#!/usr/bin/env python3
# Traz telas do book (book.html, motor deck.js e deck.css) para a apresentação do time (motor da executiva).
# Gera fonte/time/book.css: o estilo do book restrito às telas com a classe "bk", sem as regras do motor do book
# (palco, topo, rodapé, cursor, sumário), com as animações renomeadas para não colidir com as da executiva.
# Gera também fonte/time/book-telas.html com as telas pedidas já embrulhadas como o deck.js faz ao abrir
# (miolo e corpo com o zoom de cada tela), para copiar e editar em fonte/time/telas.html.
# Rodar da raiz: python3 fonte/time/porta_book.py
import pathlib, re
R = pathlib.Path(__file__).resolve().parent.parent.parent
T = R / 'fonte/time'

MOTOR = ('#wrap', '#stage', '#topo', '#capTxt', '#rodape', '#prog', '#cursor', '#anel', '#sumario', '#sumLista', '#caixa',
         '#fala', '#wipe', '#trilhaTopo', '#ant', '#prox', 'body', 'html', ':root', '.relogio-auto', '.pg-dica')

def blocos(css):
    "Divide o css em (cabeçalho, corpo) no primeiro nível."
    out, i, n = [], 0, len(css)
    while i < n:
        j = css.find('{', i)
        if j < 0: break
        cab = ' '.join(css[i:j].split()); prof = 1; k = j + 1
        while prof:
            if css[k] == '{': prof += 1
            elif css[k] == '}': prof -= 1
            k += 1
        out.append((cab, css[j + 1:k - 1])); i = k
    return out

def divide(sel):
    partes, prof, atual = [], 0, ''
    for ch in sel:
        if ch == '(': prof += 1
        elif ch == ')': prof -= 1
        if ch == ',' and not prof: partes.append(atual.strip()); atual = ''
        else: atual += ch
    partes.append(atual.strip()); return [p for p in partes if p]

def escopo(s):
    "Um seletor do book vira um seletor que só vale dentro das telas .bk; None se for do motor do book."
    if any(s.startswith(m) or (' ' + m) in s for m in MOTOR) or s in ('*', 'button', 'a', 'h1,h2,h3'): return None
    if s in ('.tela', '.tela.ativa', '.miolo', '.corpo') or s.startswith('.miolo') and s == '.miolo': return None
    pdf = ''
    if s.startswith('.pdf '): pdf, s = '.pdf ', s[5:]
    if s.startswith('#stage') or s.startswith('body'): return None
    m = re.match(r'^(\.tela|\.s-[\w-]+)((?:[.:\[][^\s>+~]*)?)(.*)$', s)
    if m:
        if m.group(1) == '.tela': return pdf + '.tela.bk' + m.group(2) + m.group(3)
        return pdf + '.bk' + m.group(1) + m.group(2) + m.group(3)
    return pdf + '.bk ' + s

def regra(cab, corpo, nomes):
    if cab.startswith('@font-face') or cab.startswith('@import'): return ''
    if cab.startswith('@keyframes'):
        return '@keyframes bk-' + cab.split()[1] + '{' + corpo + '}'
    if cab.startswith('@media') or cab.startswith('@supports'):
        dentro = ''.join(regra(c, b, nomes) for c, b in blocos(corpo))
        return cab + '{' + dentro + '}' if dentro else ''
    sels = [x for x in (escopo(s) for s in divide(cab)) if x]
    if not sels: return ''
    for n in nomes:   # animações renomeadas
        corpo = re.sub(r'(animation(?:-name)?\s*:[^;]*?)\b%s\b' % re.escape(n), r'\1bk-' + n, corpo)
    return ','.join(sels) + '{' + corpo + '}'

css = re.sub(r'/\*.*?\*/', '', (R / 'assets/deck.css').read_text(), flags=re.S)
nomes = sorted(set(re.findall(r'@keyframes\s+([\w-]+)', css)), key=len, reverse=True)
saida = '/* Estilo das telas trazidas do book, só dentro de .bk (gerado por porta_book.py; não editar à mão) */\n'
saida += '\n'.join(x for x in (regra(c, b, nomes) for c, b in blocos(css)) if x)
(T / 'book.css').write_text(saida + '\n')

# ---------------------------------------------------------------- as telas
b = (R / 'book.html').read_text()
secs = re.findall(r'<section[^>]*>.*?</section>', b, re.S)
PEDIDAS = [2, 6, 7, 8, 9, 10, 13, 14, 17, 19, 21, 24, 25, 26, 32]
out = ''
for i in PEDIDAS:
    s = secs[i - 1]
    ab = re.match(r'<section([^>]*)>', s).group(1); miolo = s[len(re.match(r'<section[^>]*>', s).group(0)):-len('</section>')]
    at = dict(re.findall(r'([\w-]+)="([^"]*)"', ab))
    z = float(at.get('data-z') or .86); y = float(at.get('data-y') or 0)
    fonte = ''.join(re.findall(r'<p class="fonte">.*?</p>', miolo, re.S))
    sangra = ''.join(re.findall(r'<div class="sangra">.*?</div>', miolo, re.S))
    corpo = miolo
    for x in (fonte, sangra):
        if x: corpo = corpo.replace(x, '')
    est = f'zoom:{z};width:{1280 / z:.1f}px;left:{160 / z:.1f}px;top:{(78 + y) / z:.1f}px'
    out += (f'\n<!-- book {i:02d} · {at["data-titulo"]} -->\n<section class="tela bk {at["class"].replace("tela ", "")}" data-titulo="{at["data-titulo"]}" '
            f'data-fala="{at.get("data-fala", "")}">{sangra}<div class="miolo"><div class="corpo" style="{est}">{corpo.strip()}</div>{fonte}</div></section>\n')
(T / 'book-telas.html').write_text(out)
print('book.css', len(saida), 'caracteres ·', len(PEDIDAS), 'telas em book-telas.html')
