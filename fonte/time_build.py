#!/usr/bin/env python3
# Monta a apresentação para o time da Divina Terra (time.html): o que foi feito, a estratégia, o que já está
# pronto e o que vem agora, para uma hora de conversa. Telas em fonte/time/telas.html, estilo em fonte/time/time.css,
# interações em fonte/time/time.js; usa o motor da executiva (exec.css e exec.js) e o calendário da diretoria (dir.css e dir.js).
# Rodar da raiz, depois de exec_build.py e diretoria_build.py: python3 fonte/time_build.py
# Imagens: node fonte/time/capturas.mjs <pasta> e python3 fonte/time/imagens.py <pasta>.
import pathlib, re, sys, html, json, math
R = pathlib.Path(__file__).resolve().parent.parent
T = R / 'fonte/time'
sys.path.insert(0, str(R / 'fonte'))
import calendario as CAL
import segno

def br(n): return f'{n:,}'.replace(',', '.')

# ---------------------------------------------------------------- fio da história: as cinco partes da hora
CAPS = [('De onde partimos', 8, ['Como chegamos até aqui', 'O que a gente encontrou na loja', 'Metade do caixa vem de um motor só'],
         ['O caminho até aqui', 'O diagnóstico da loja', 'O peso do suplemento']),
        ('Para onde vamos', 9, ['A frase que guia a rede', 'Três motivos para entrar na loja', 'Por que esse caminho', 'Como a cliente sente isso na loja'],
         ['A frase que guia a rede', 'Os três motivos', 'Por que esse caminho']),
        ('Como a loja muda', 11, ['Todo produto ganhou um lugar', 'O que toda loja tem e o que cada uma escolhe', 'Como se monta uma prateleira',
                                  'Um planograma para cada tamanho de loja', '2027 mês a mês'],
         ['Os 16 setores', 'Núcleo, lista e local', 'Prateleira e planograma', 'O calendário de 2027']),
        ('O que já está pronto', 15, ['Tudo o que já foi entregue', 'A revisão de vocês virou trabalho', 'Pinheiros, a loja do piloto',
                                      'Antes de montar, o estoque', 'O planograma nos móveis da loja', 'O guia da loja, no celular',
                                      'O dia da montagem em Pinheiros', 'Antes e depois: cada produto num lugar só',
                                      'Antes e depois: a necessidade vem primeiro', 'Antes e depois: whey com whey, chá com chá',
                                      'Antes e depois: a ponta ganhou dono'],
         ['As entregas', 'A devolutiva de vocês', 'Pinheiros: estoque, guia e montagem', 'A prateleira, antes e depois']),
        ('O que vem agora', 7, ['O piloto: doze semanas em Pinheiros', 'Da loja piloto à rede inteira', 'O que cada time faz agora', 'Resumindo'],
         ['O piloto', 'A rede inteira', 'Quem faz o quê'])]

telas = (T / 'telas.html').read_text()
TIT = re.findall(r'<section class="tela [^"]*" data-titulo="([^"]*)"', telas)
assert len(TIT) == len(set(TIT)), 'título repetido'
faltam = [t for _, _, ts, _ in CAPS for t in ts if t not in TIT]
assert not faltam, faltam

def fio(titulo):
    "Fio da história no topo: em que parte da conversa estamos. Cada parte leva à primeira tela dela."
    if not any(titulo in ts for _, _, ts, _ in CAPS): return ''
    out = ''
    for k, (nome, _, ts, _) in enumerate(CAPS, 1):
        on = ' on' if titulo in ts else ''
        out += f'<a class="fp{on}" href="#{TIT.index(ts[0]) + 1}"><i>{k}</i>{nome}</a>'
    return f'<nav class="fio">{out}</nav>'

def metro():
    "O roteiro da hora como linha de metrô: cada parada leva à primeira tela da parte."
    out = ''
    for k, (nome, mins, ts, itens) in enumerate(CAPS, 1):
        li = ''.join(f'<li>{html.escape(x)}</li>' for x in itens)
        out += (f'<a class="est" href="#{TIT.index(ts[0]) + 1}"><i>{k}</i><b>{nome}</b><small>{mins} minutos</small><ul>{li}</ul></a>')
    out += ('<a class="est pg" href="#' + str(TIT.index('Resumindo') + 1) + '"><i>?</i><b>Perguntas</b><small>10 minutos</small>'
            '<ul><li>O que ficou em dúvida</li><li>O que vocês veem na loja</li></ul></a>')
    assert sum(m for _, m, _, _ in CAPS) + 10 == 60
    return out

# ---------------------------------------------------------------- os 16 setores da rede em roda
def radial():
    import classificar as C
    nomes = list(C.SETORES) + sorted(C.PROPOSTA)
    cx, cy, rx, ry = 560, 522, 250, 262
    n = len(nomes); linhas = ''; pills = ''
    for i, s in enumerate(nomes):
        a = -math.pi / 2 + i * 2 * math.pi / n
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        x0, y0 = cx + 112 * math.cos(a), cy + 112 * math.sin(a)
        x1, y1 = cx + (rx - 34) * math.cos(a), cy + (ry - 30) * math.sin(a)
        prop = s in C.PROPOSTA
        linhas += f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}"{" class=tr" if prop else ""}/>'
        lado = 'c' if abs(math.cos(a)) < .3 else ('e' if math.cos(a) < 0 else 'd')
        pills += f'<span class="sp {lado}{" pr" if prop else ""}" style="left:{x:.0f}px;top:{y:.0f}px;--i:{i}">{html.escape(s)}</span>'
    return (f'<div class="roda"><svg viewBox="0 0 1600 900">{linhas}</svg>{pills}'
            f'<div class="cen" style="left:{cx}px;top:{cy}px"><b>22 mil</b><span>produtos classificados</span></div></div>')

# ---------------------------------------------------------------- um módulo desenhado, com as quatro zonas da prateleira
def gondola():
    # (zona, prateleiras, altura do produto em px, cores das marcas em bloco por coluna)
    marcas = ['#7C381F', '#596D49', '#AC834C', '#CA942A', '#A9C094', '#6F5F55']
    zonas = [('z1', 2, 30), ('z2', 2, 46), ('z3', 1, 58), ('z4', 1, 72)]
    blocos = [0, 0, 1, 1, 1, 2, 2, 3, 3, 4]    # colunas da prateleira: cada marca em bloco, de cima a baixo
    out = ''
    for z, nprat, h in zonas:
        prats = ''
        for p in range(nprat):
            larg = 34 if h < 40 else 38 if h < 50 else 46 if h < 64 else 56
            cols = int(380 // (larg + 4))
            prods = ''
            for c in range(cols):
                cor = marcas[blocos[min(len(blocos) - 1, c * len(blocos) // cols)]]
                viv = ' viv' if z == 'z2' and c in (cols // 2 - 1, cols // 2) else ''
                prods += f'<i class="pd{viv}" style="width:{larg}px;height:{h}px;background:{cor}"></i>'
            prats += f'<div class="pr">{prods}</div>'
        out += f'<div class="zona {z}" data-no="{z}">{prats}</div>'
    return f'<div class="mod"><div class="test">Proteínas</div>{out}<div class="pe2">0,90 m</div></div>'

# ---------------------------------------------------------------- rosca dos 32 pontos da devolutiva
def donut():
    n, a, b = 32, 25, 7
    cx = cy = 170; r = 140; gap = 1.6
    seg = ''
    for i in range(n):
        a0 = -90 + i * 360 / n + gap / 2; a1 = -90 + (i + 1) * 360 / n - gap / 2
        p0 = (cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0)))
        p1 = (cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1)))
        cls = 'v2' if i < a else 'v4'
        seg += f'<path class="{cls}" style="--i:{i}" d="M{p0[0]:.1f} {p0[1]:.1f}A{r} {r} 0 0 1 {p1[0]:.1f} {p1[1]:.1f}"/>'
    return f'<svg viewBox="0 0 340 340">{seg}</svg>'

def semanas():
    return ''.join(f'<span class="{"m6" if k == 6 else "m12" if k == 12 else ""}"><b>{k}</b></span>' for k in range(1, 13))

def qr(url):
    q = segno.make(url, error='m')
    return q.svg_inline(scale=4, border=0, dark='#461D17', light=None, omitsize=True)

# ---------------------------------------------------------------- calendário de 2027 (mesmo da diretoria)
def cal1p():
    cls = {'Campanha': 'c', 'Apoio ao trade': 'a', 'Conteúdo': 't', 'Em aberto': 'e'}
    grade = ''; det = ''
    for i in CAL.CAL:
        dts = ''.join(f'<span class="{cls[nv]}"><b>{html.escape(n)}</b>{html.escape(a) if "/" in a else ""} <small>{nv}</small></span>'
                      for a, n, p, nv in sorted(i['dt'], key=lambda x: (x[3] != 'Campanha', x[0])))
        pk = 'pk' if i['m'] in (3, 5, 9, 11) else ''
        grade += (f'<button class="mes {pk}" data-m="{i["m"]}"><h4>{CAL.MESES[i["m"] - 1][:3]}</h4><div class="dt">{dts or "<span class=sem>Sem campanha da rede: mês de execução</span>"}</div>'
                  f'<div class="fo"><b>Ponta</b>{html.escape(i["ponta"])}</div></button>')
        pz = CAL.prazos(i)
        prz = (f'<div><b>Prazos</b>Plano e pedido até {pz[0]}; material na loja até {pz[1]}; desmontar em {pz[2]}.</div>' if pz else '<div><b>Prazos</b>Tema do mês inteiro: material na loja até o dia 1º.</div>')
        det += (f'<div class="dm" data-m="{i["m"]}"><h5>{CAL.MESES[i["m"] - 1]} · {html.escape(i["foco"])}</h5>'
                f'<div><b class="cu">Cuidar</b>{html.escape(i["C"])}</div><div><b class="ab">Abastecer</b>{html.escape(i["A"])}</div><div><b class="ce">Celebrar</b>{html.escape(i["E"])}</div>'
                f'<div><b>Ponta e mesa</b>{html.escape(i["ponta"])} · {html.escape(i["mesa"])}</div><div><b>Encarte</b>{html.escape(i["enc"])}</div>{prz}</div>')
    camp = ('<div class="dm on" data-m="0"><h5>Campanhas com plano próprio · clique em um mês para ver o plano dele</h5>'
            '<div><b class="ce">15/03 Dia do Consumidor</b>Combos de rotina e progressivo no granel</div><div><b class="ce">06/05 16 anos</b>Vivea e 16 líderes com 16%, emendando com Mães</div>'
            '<div><b class="ce">15/09 Dia do Cliente</b>Preço de cliente e oferta de granel</div><div><b class="ce">26/11 Black Friday</b>Esquenta, combos e verba negociada com as marcas</div></div>')
    return f'<div class="cal">{grade}</div><div class="detcal">{camp}{det}</div>'

# ---------------------------------------------------------------- números de Pinheiros (contagens; sem estoque nem venda em R$)
G = json.load(open(R / 'analise/pinheiros_guia.json'))
rs = G['resumo']; pri = {}
for x in G['pedido']: pri[x['pri']] = pri.get(x['pri'], 0) + 1
assert rs['pedir'] == sum(pri.values())
partes = [('Repor já', 'para repor já'), ('Núcleo a incorporar', 'essenciais'), ('Novo da rede', 'novos'), ('Completar o planograma', 'para completar a prateleira')]
def conta(t): return len(re.findall(r'class="tela ', (R / t).read_text()))
VAL = {
    'metro': metro(), 'radial': radial(), 'gondola': gondola(), 'donut': donut(), 'semanas': semanas(), 'cal1p': cal1p(),
    'qr_guia': qr('https://projetos.75lab.com.br/divina-terra-estrategia-avancada/pinheiros.html'),
    'qr_versoes': qr('https://projetos.75lab.com.br/divina-terra-estrategia-avancada/versoes/'),
    'n_P': '616', 'n_M': '1.274', 'n_G': '1.852',    # planogramas da versão 4, mesmos números da apresentação executiva
    'n_exec': str(conta('index.html')), 'n_book': str(conta('book.html')), 'n_dir': str(conta('diretoria.html')),
    'n_estoque': br(rs['estoque']), 'n_plano': br(rs['plano']), 'n_tirar': br(rs['tirar']), 'n_guardar': br(rs['guardar']),
    'n_novo': br(rs['novo']), 'n_pedido': br(rs['pedir']),
    'n_nucleo': br(pri['Núcleo a incorporar']), 'n_novos_rede': br(pri['Novo da rede']),
    'pedido_partes': ' · '.join(f'<b>{br(pri[k])}</b> {t}' for k, t in partes),
}
assert pri['Núcleo a incorporar'] + pri['Novo da rede'] == rs['novo'], (pri, rs)
for k, v in VAL.items():
    assert '{{%s}}' % k in telas, k
    telas = telas.replace('{{%s}}' % k, v)
assert '{{' not in telas, re.findall(r'\{\{\w+\}\}', telas)
telas = re.sub(r'(<section class="tela [^"]*" data-titulo="([^"]*)"(?:[^>"]|"[^"]*")*>)', lambda m: m.group(1) + fio(m.group(2)), telas)

# ---------------------------------------------------------------- casca: a mesma da executiva, com título, PDF e scripts próprios
v = (R / 'versao.txt').read_text().strip()
sh = (R / 'fonte/exec/shell.html').read_text()
sh = re.sub(r'<title>.*?</title>', '<title>Divina Terra × 75 LAB · O que construímos e o que vem agora</title>', sh)
sh = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="Apresentação para o time da Divina Terra: de onde partimos, para onde a rede vai, como a loja muda, o que já está pronto e o que cada um faz a partir de agora.">', sh)
for a, b in [('<link rel="stylesheet" href="assets/exec.css?v=__VERSAO__">',
              '<link rel="stylesheet" href="assets/exec.css?v=__VERSAO__"><link rel="stylesheet" href="assets/dir.css?v=__VERSAO__"><link rel="stylesheet" href="assets/time.css?v=__VERSAO__">'),
             ('href="divina-terra-apresentacao.pdf"', 'href="divina-terra-time.pdf"'),
             ('<script src="assets/exec.js?v=__VERSAO__"></script>',
              '<script src="assets/exec.js?v=__VERSAO__"></script><script src="assets/dir.js?v=__VERSAO__"></script><script src="assets/time.js?v=__VERSAO__"></script>'),
             ('<a href="manual.html" target="_blank">Manual da estratégia <small>regras e planogramas</small></a>',
              '<a href="manual.html" target="_blank">Manual da estratégia <small>regras e planogramas</small></a><a href="pinheiros.html" target="_blank">Guia de Pinheiros <small>montar, pedido e busca</small></a>'),
             ('</symbol></svg>', '</symbol>' + (R / 'fonte/icones.svg').read_text() + '</svg>')]:
    assert sh.count(a) == 1, a
    sh = sh.replace(a, b)
s = sh.replace('__TELAS__', telas).replace('__VERSAO__', v)
(R / 'time.html').write_text(s)
css = (T / 'time.css').read_text(); js = (T / 'time.js').read_text()
(R / 'assets/time.css').write_text(css); (R / 'assets/time.js').write_text(js)
bad = [x for x in ('\u2014', '\u2013') if x in s + css + js]
print('telas', s.count('class="tela '), 'TRAVESSAO!' if bad else 'sem travessao', '| pedido', pri)
