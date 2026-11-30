# Planograma de Pinheiros por regras de exposição (versão de 29/11/2026), a partir da análise de gôndolas da Divina Terra
# (Analise_Gondolas.docx, recebida em 29/11). Cada produto ganha um grupo pelo que ele é (ativo, formato, uso), não pela
# prateleira do cadastro; cada módulo tem uma proposta só, com os grupos em níveis definidos, marca blocada e a ordem
# da curva da rede. Regras pedidas pela rede: ativo junto (toda vitamina D num lugar), marca blocada, curva no olho,
# Dux e baixo giro no rodapé, Essential e Vitafor fora do rodapé, monodoses num módulo só, barras da mais cara para
# a mais barata de cima para baixo, Essential e Vitafor com segundo ponto na loja (contrato de dupla exposição).
import re
import pandas as pd

# ---------- 1. grupo de cada produto: regras na ordem, a primeira que casa vale ----------
# (grupo, setor, prateleira, descrição, marca); None = qualquer. Regex sem acento, em maiúsculas.
REGRAS = [
    # saem da loja seca ou mudam de mundo
    ('congelado', None, None, r'^IRANI MAGGIORE', None),
    ('tcm', None, None, r'\bMCT\b|\bTCM\b', None),
    ('barra', None, None, r'CHOCO WHEYFER|COLLAGENBAR', None),
    ('prot_vegana', None, None, r'VEGGIE BANANA|ONE NUTRIT', None),
    ('peso', None, None, r'VINAGRE DE MACA \d+ GUMM', None),
    ('g_tempero', None, None, r'PAPRICA', None),
    ('g_snack', None, None, r'CANJICA|PALITOS LINHACA', None),
    ('sg_salgado', None, None, r'PIPOCA ARTESANAL VINAGRE', None),
    ('g_cafe_manha', None, None, r'GRANOLA', None),
    ('barra', None, None, r'^PINCBAR', None),
    ('g_doce', None, None, r'PASTA (DE )?AMEN|DR PEANUT|TOCCA PASTA', None),
    ('imun', None, None, r'\bNAC\b|ACETIL|CISTEINA', None),
    ('mulher', None, None, r'SIMFORT FEMME|LIBIFEM|^YOSEN VITAMINA E', None),
    ('calma', None, None, r'SERENZO', None),
    ('g_choc', None, None, r'^HAOMA', None),
    ('g_mel', None, None, r'MEL (ORG|FREE)|BALDONI MEL', None),
    ('sg_doce', None, None, r'PAO MEL', None),
    ('g_oleo', None, None, r'OLEO (SEMENTE|GIRASSOL|DE COCO|COCO)|MANTEIGA COCO|GHEE', None),
    ('g_choc', None, None, r'MONDZ|CHOCOLIFT|STEVIA CHOCO|MAJUCAU', None),
    ('g_cafe_manha', None, None, r'CHOCOLITO|GRANOLA NA GARRAFA', None),
    ('g_molho', None, None, r'MOLHO RANCH|SENHOR VICCINO|TAHINE', None),
    ('g_tempero', None, None, r'CURCUMA VEDICA|GENGIBRE EM PO|GENGIBRE VEDICO|CANELA DO CEILAO|FENO GREGO EM PO', None),
    ('g_basico', None, None, r'ACAI ORGAN LIOF|CACAU (EM )?PO|LEVE CROC CACAU|CACAU SELVAGEM', None),
    ('g_doce', None, None, r'GOLDKO DOCE DE LEITE', None),
    ('cha', None, None, r'BLESSY', None),
    # suplementos
    ('pre', None, None, r'PRE WORKOUT|EXQUENTA|PRE ACTION|BETA ACTION|PRE TREINO|BETA ALANINA|TAURINE|CAFEINA \d+CAPS', None),
    ('nitrato', None, None, r'\bBT\b|NITRO400|NITRATO', None),
    ('energia_foco', None, None, r'BRAIN ?UP|ENERGYZER|FOCUS|BRAIN FOCUS|GUARANA', None),
    ('cafe_func', None, None, r'BRAINSTORM COFFEE|SUPERCAFE|DESINCOFFE', None),
    ('aminos', None, None, r'LIVESTRONG|AMINOLIFT|AMINO GREENS|AMINNU|AMINOVITA|BCAA|MUSCLE SYNERGY|CHOCO ENERGY', None),
    ('gel', None, None, r'\bGEL\b|CARBO ACTION|25 CARB|ENERGY GEL|ENDUR', None),
    ('eletrolito', None, None, r'ELETROLITO|HYDROLIFT|\bHIDRA\b', None),
    ('carbo', None, None, r'PALATINOSE|CARBOLIFT|CARBS', None),
    ('acessorio', 'Performance', 'Acessórios', None, None),
    ('tcm', None, None, r'\bMCT\b|\bTCM\b', None),
    ('peso_shake', None, None, r'MAHTA|FEEL COMPLETE', None),
    ('peso', 'Peso', None, None, None),
    ('sublyme', None, None, r'MORNING SHOT', None),
    ('ultracoffee', None, None, r'ULTRACOFFEE', None),
    ('cafe_prot', None, None, r'SUPERCOFFEE PROTEIN', None),
    ('cafe_sache', None, None, r'SUPERCOFFEE.*(\b10G|\b31G)', None),
    ('cafe_220', None, None, r'SUPERCOFFEE.*220G', None),
    ('cafe_380', None, None, r'SUPERCOFFEE.*380G', None),
    ('int_outros', None, None, r'GUARDIAN', None),
    ('pre', None, None, r'V-FORT', None),
    ('v_multi', None, None, r'MULTIVIT|VITALIFT', None),
    ('v_min', 'Vitaminas', None, r'^(?!.*D3).*(FERRO|ZINCO|CALCIO|MAGNESIO)', None),
    ('v_d', 'Vitaminas', None, r'D3|D-3|VITA D|VIT D|\bD\b', None),
    ('v_c', 'Vitaminas', None, r'VITAMINA C|VIT(A|AMINA)? ?C\b|VITA C3|\bC\+|C PLUS|C LIPOSS', None),
    ('v_b', 'Vitaminas', None, r'\bB ?12|COMPLEX[O]? B|\bB9\b|METILFOLATO|FOLICO|VITAMINA B|METILCOBALAMINA', None),
    ('v_min', 'Vitaminas', 'Minerais', None, None),
    ('v_outras', 'Vitaminas', None, None, None),
    ('kids', 'Kids', None, None, None),
    ('omega', 'Ômegas', 'Ômega 3', None, None),
    ('coq10', 'Ômegas', None, r'COQ|COENZIMA|UBIQUINOL', None),
    ('colag_beleza', 'Colágeno', None, r'COLLAGEN (SKIN|DERM|BOOSTER|FLEX|LIMONADA)|BEAUTY|HAIR|HYALURONIC', None),
    ('colag_articular', 'Colágeno', None, None, None),
    ('creat_goma', 'Creatina', None, r'GUMM|DADO D|GUDAY CREATINA', None),
    ('creat_dose', 'Creatina', None, r'\b3G\b|30U|SACH', None),
    ('creat_peq', 'Creatina', None, r'\b(90|100)G\b', None),
    ('creat', 'Creatina', None, None, None),
    ('prot_beef', 'Proteínas', 'Beef', None, None),
    ('prot_colag', 'Proteínas', 'colágeno', None, None),
    ('prot_vegana', 'Proteínas', 'Veganas', None, None),
    ('prot_vegana', 'Proteínas', None, r'VEGAN|VEGETAL|VEGGIE', None),
    ('prot_rtd', 'Proteínas', None, r'BEBIDA|\d+ ?ML\b', None),
    ('prot_whey', 'Proteínas', None, None, None),
    ('mulher', 'Longevidade', 'mulher', None, None),
    ('homem', 'Longevidade', 'homem', None, None),
    ('mulher', None, None, r'SIMFORT FEMME|LIBIFEM|VITAMINA E\b', None),
    ('imun', None, None, r'\bNAC\b|ACETIL|CISTEINA|PROPOLIS|COLOSFORT|IMMUNE|MORINGA|CURCUMA \+ OMEGA', None),
    ('imun', 'Longevidade', None, None, None),
    ('imun', 'Imunidade', None, None, None),
    ('int_fibra', 'Intestinal', 'Prebióticos', None, None),
    ('int_probio', 'Intestinal', 'Probióticos', None, None),
    ('int_enzima', 'Intestinal', 'Enzimas', None, None),
    ('int_curcuma', 'Intestinal', None, r'CURCUMA|GOLDENLIFT', None),
    ('int_glutamina', 'Intestinal', None, r'GLUTAM', None),
    ('int_outros', 'Intestinal', None, None, None),
    ('sono', 'Equilíbrio', 'Sono', None, None),
    ('calma', 'Equilíbrio', None, None, None),
    # barras e snacks
    ('barra', None, None, r'CHOCO WHEYFER|COLLAGENBAR', None),
    ('barra', None, None, r'CRISP BAR|PROTEIN CRISP OVOMALTINE|BROWNIE CRISPIES', None),
    ('g_choc', None, None, r'MISSCROC CRISP', None),
    ('sg_salgado', None, None, r'CRISPIES DE ARROZ', None),
    ('snack_prot', None, None, r'ISOCRISP|WHEY PROTEIN CRISP|POPBITES|PIPOCA ARTESANAL PRO|ALFAJOR|PROTEIN CHIPS|VITTA PROTEIN|SNACK PROTEICO|ZAYTAS PROTEIN|SNACK DE PARMESAO|PROTEIN CRISPIES', None),
    ('prot_whey', None, None, r'WHEY PROTEIN (ISOLADO|CONCENTRADO) BUTTER|WHEY CONCENTRADO BUTTER|WHEY PROTEIN SMOOTHIE|MAIS MU WHEY PROTEIN COOKIES', None),
    ('barra', 'Barras e snacks', None, None, None),
    ('salgadinho', None, None, r'SALGADINHO|SALTY CHIPS|ROOTS TO GO|CHIPS', None),
    # sem glúten
    ('sg_polvilho', None, None, r'POLVILHO', None),
    ('sg_massa', 'Sem Glúten', 'Pães, massas', None, None),
    ('sg_culinaria', None, None, r'CONDENSADO|CREME DE AVEIA|COCO CREAM|CREME CULINARIO|^QUALICOCO LEITE COCO', None),
    ('sg_farinha', 'Sem Glúten', 'Farinhas', None, None),
    ('g_bebida_veg', None, None, r'A TAL DA CASTANHA (LEITE|BARISTA|AMENDOA|CHOCONUTS)|NUDE BEBIDA|NAVEIA|\b1L\b', None),
    ('sg_doce', 'Sem Glúten', None, r'BROWNIE|CACAU|COOKIES|DOCE DE LEITE|CARAMEL|CRISPY QUINOA|ZERO ACU|PAO MEL', None),
    ('sg_salgado', 'Sem Glúten', None, None, None),
    # chás e gourmet
    ('cha', 'Chás', None, None, None),
    ('g_choc', 'Gourmet', 'Doces e chocolates', r'CHOC|BOMBOM|NUAGE|BARRA|TRUFA|PACOCA|BISCOTTINO|MARSHMALLOW', None),
    ('g_doce', 'Gourmet', 'Doces e chocolates', None, None),
    ('g_molho', 'Gourmet', 'Azeites', r'KETCHUP|MOSTARDA|MAIONESE|BARBECUE|MOLHO|TAHINE|PASTA DE GERGILIM|VINAGRE', None),
    ('g_tempero', 'Gourmet', 'Azeites', None, None),
    ('g_snack', 'Gourmet', 'Biscoitos', None, None),
    ('g_cafe_manha', 'Gourmet', None, r'GRANOLA|CEREAL|CORNFLAKES|CHOCOPOPS|FLOCOS|AVEIA|QUINOA|CHIA|LINHACA', None),
    ('g_basico', 'Gourmet', 'básicos', None, None),
    ('g_massa', 'Gourmet', 'Massas', None, None),
    ('g_presente', 'Gourmet', 'Cafés, vinhos', None, None),
    ('outro', None, None, None, None),
]


def sem_acento(t):
    import unicodedata
    return unicodedata.normalize('NFKD', str(t)).encode('ascii', 'ignore').decode().upper()


def grupo(r):
    d = sem_acento(r['desc']); st = str(r['setor'] or ''); pr = str(r['prat'] or ''); mc = sem_acento(r['marca'])
    for g, s_, p_, d_, m_ in REGRAS:
        if s_ and s_ not in st: continue
        if p_ and p_ not in pr: continue
        if d_ and not re.search(d_, d): continue
        if m_ and not re.search(m_, mc): continue
        return g
    return 'outro'


# ---------- 2. móveis de Pinheiros e o que vai em cada um ----------
# Planta R00 de 02/01/2026 (folha 02/11). Metros: X da fachada para o fundo; Y da parede de suplementos para a do granel.
# Nível 1 é o de cima; 3 e 4 ficam na altura dos olhos; 6 é o rodapé. Na parede, o 7º nível é estoque aéreo.
PS = [(0.63, 1.43), (1.43, 2.23), (2.23, 3.33), (3.33, 4.43), (4.43, 5.53), (5.53, 6.63), (6.63, 7.73), (7.73, 8.71)]
PAREDE = [('Vitaminas', 76), ('Ômegas', 76), ('Colágeno', 106), ('Creatina', 106), ('Proteínas', 106), ('Proteínas', 106), ('Proteínas', 106), ('Monodoses', 94)]
GON = [('1', 1.58, 3.39, [('Peso e energia', 86), ('Cafés funcionais', 86)], [('Barras', 86), ('Barras', 86)]),
       ('2', 4.24, 5.54, [('Pré-treino', 126)], [('Snacks proteicos', 126)]),
       ('3', 5.54, 7.34, [('Performance', 86), ('Performance', 86)], [('Sem Glúten', 86), ('Sem Glúten', 86)]),
       ('4', 8.19, 9.49, [('Proteínas veganas', 126)], [('Chocolates', 126)])]
FUNDO = [(0.0, 0.95, 'Imunidade'), (0.95, 1.90, 'Intestino'), (1.90, 2.85, 'Bem-Estar')]
NOTA = {'parede': 'Módulo de parede de 7 níveis: o 7º, no alto, fica só para estoque aéreo e placa do setor.',
        'A': 'Lado virado para a parede de suplementos. Na gôndola, o nível 1 é o topo.',
        'B': 'Lado virado para o balcão da balança e o granel. Na gôndola, o nível 1 é o topo.',
        'fundo': 'Parede do fundo, ao lado do caixa: cápsulas e frascos de uso diário.',
        'ponta': 'Segundo ponto da marca na loja (contrato de dupla exposição): os mais vendidos dela, além do lugar de cada um na categoria.'}


def mv(id_, nome, grupo, x0, x1, y0, y1, bays, alt=1.6, niv=6, olha='', nota=''):
    return dict(id=id_, nome=nome, grupo=grupo, x0=x0, x1=x1, y0=y0, y1=y1, bays=bays, alt=alt, niv=niv, olha=olha, nota=nota)


def moveis():
    M = [mv(f'S{k + 1}', f'Parede de suplementos · módulo {k + 1}', 'parede', a, b, 0.0, 0.32, [[PAREDE[k]]], alt=2.2, niv=7, olha='y+', nota=NOTA['parede'])
         for k, (a, b) in enumerate(PS)]
    for g, a, b, A, B in GON:
        M.append(mv(f'G{g}A', f'Gôndola {g} · lado da parede', 'gondola', a, b, 1.56, 1.955, [[s] for s in A], olha='y-', nota=NOTA['A']))
        M.append(mv(f'G{g}B', f'Gôndola {g} · lado do balcão', 'gondola', a, b, 1.955, 2.35, [[s] for s in B], olha='y+', nota=NOTA['B']))
    M.append(mv('PE', 'Ponta Essential · gôndola 2', 'ponta', 4.06, 4.24, 1.56, 2.35, [[('Essential', 72)]], olha='x-', nota=NOTA['ponta']))
    M.append(mv('PV', 'Ponta Vitafor · gôndola 4', 'ponta', 8.01, 8.19, 1.56, 2.35, [[('Vitafor', 72)]], olha='x-', nota=NOTA['ponta']))
    for k, (a, b, c) in enumerate(FUNDO):
        M.append(mv(f'E{k + 1}', f'Parede de encapsulados · módulo {k + 1}', 'fundo', 13.87, 14.17, a, b, [[(c, 91)]], alt=2.0, olha='x-', nota=NOTA['fundo']))
    M.append(mv('C1', 'Chás', 'direita', 5.81, 7.04, 6.09, 6.39, [[('Chás', 119)]], alt=2.0, olha='y-', nota='Painel do lado direito: caixinhas nas prateleiras e sachês na gancheira.'))
    for k, (a, b) in enumerate([(7.04, 7.99), (7.99, 8.94), (8.94, 9.89)]):
        M.append(mv(f'R{k + 1}', f'Gourmet · módulo {k + 1}', 'direita', a, b, 6.09, 6.39, [[('Gourmet', 91)]], alt=2.0, olha='y-',
                    nota='Onde ficavam as farinhas, perto das mesas: a despensa gourmet de quem senta para o café.'))
    return M


# ---------- 3. blocos: grupos, níveis e ordem ----------
# Cada bloco ocupa só as suas prateleiras (módulo, nível). "equilibra" espalha os produtos por todas as prateleiras do bloco;
# senão enche na ordem dada. "dup" deixa o produto aparecer de novo (pontas e a frente extra do café proteico).
def B(rot, slots, grupos=None, marcas=None, sem_marcas=None, filtro=None, ordem='curva', equilibra=True, dup=False, limite=None, frentes=3, ordem_marcas=None):
    return dict(rot=rot, slots=slots, grupos=list(grupos or []), marcas=marcas, sem_marcas=sem_marcas, filtro=filtro, ordem=ordem,
                equilibra=equilibra, dup=dup, limite=limite, frentes=frentes, ordem_marcas=ordem_marcas)


DOSE = lambda r: r['banda'] == 'dose'
POTE = lambda r: r['banda'] != 'dose'
PASTA = r'PASTA (DE )?AMEN|DR PEANUT|TOCCA|BRIGADEIRO DE COLHER|DOCE DE LEITE ZERO'
ESS, VIT = r'^ESSENTIAL', r'^VITAFOR'
CURVA_A = ['ESSENTIAL NUTRITION', 'VITAFOR', 'TRUE SOURCE', 'PURAVIDA', 'NUTRIFY', 'VIVEA']
BLOCOS = [
    # parede de suplementos
    B('Vitamina B e vitamina C', [('S1', 1), ('S1', 2)], ['v_b', 'v_c']),
    B('Vitamina D', [('S1', 3), ('S1', 4)], ['v_d', 'v_outras']),
    B('Multivitamínicos, minerais e kids', [('S1', 5), ('S1', 6)], ['v_multi', 'v_min', 'kids'], ordem_marcas=['ESSENTIAL', 'VITAFOR', 'PURAVIDA']),
    B('Ômega 3', [('S2', 3), ('S2', 4), ('S2', 2), ('S2', 1)], ['omega']),
    B('Coenzima Q10', [('S2', 5), ('S2', 6)], ['coq10']),
    B('Saúde do homem', [('S3', 1)], ['homem']),
    B('Colágeno e beleza', [('S3', 3), ('S3', 2)], ['colag_beleza']),
    B('Colágeno articular', [('S3', 4)], ['colag_articular']),
    B('Saúde da mulher', [('S3', 5), ('S3', 6)], ['mulher'], ordem_marcas=['ESSENTIAL', 'VITAFOR']),
    B('Creatina em dose e pote pequeno', [('S4', 1)], ['creat_dose', 'creat_peq']),
    B('Creatina em goma', [('S4', 3), ('S4', 2)], ['creat_goma']),
    B('Creatina · curva A', [('S4', 4)], ['creat'], marcas=r'^(ESSENTIAL|VITAFOR|NUTRIFY)', ordem_marcas=['ESSENTIAL', 'VITAFOR', 'NUTRIFY']),
    B('Creatina', [('S4', 5)], ['creat'], sem_marcas=r'^DUX', ordem_marcas=['PURAVIDA', 'VIVEA']),
    B('Creatina · rodapé', [('S4', 6)], ['creat']),
    B('Whey Essential', [('S5', k) for k in (1, 2, 3, 4, 5)], ['prot_whey'], marcas=ESS, filtro=POTE),
    B('Whey True Source', [('S6', k) for k in (1, 2, 3, 4, 5)], ['prot_whey'], marcas=r'^TRUE', filtro=POTE),
    B('Whey Puravida, Equaliv e Vitafor', [('S7', k) for k in (1, 2, 3, 4, 5)], ['prot_whey'], sem_marcas=r'^(DUX|BOLD|EVOLVE|MAIS MU)', filtro=POTE,
      ordem_marcas=['PURAVIDA', 'EQUALIV', 'DOBRO', 'VITAFOR']),
    B('Café proteico (1 frente)', [('S7', 5)], ['cafe_prot'], dup=True, limite=1, frentes=1, equilibra=False),
    B('Rodapé: Dux, Bold e baixo giro', [('S5', 6), ('S6', 6), ('S7', 6)], ['prot_whey'], filtro=POTE, ordem='giro_desc', equilibra=False),
    B('Monodoses de whey', [('S8', k) for k in (1, 2, 3, 4)], ['prot_whey'], sem_marcas=r'^DUX', filtro=DOSE, equilibra=False),
    B('Monodoses veganas, de colágeno e beef', [('S8', 4), ('S8', 5)], ['prot_vegana', 'prot_colag', 'prot_beef'], filtro=DOSE, equilibra=False),
    B('Monodoses Dux e prontas para beber', [('S8', 5), ('S8', 6)], ['prot_whey', 'prot_vegana', 'prot_rtd'], filtro=lambda r: r['banda'] == 'dose' or r['grp'] == 'prot_rtd', equilibra=False),
    # gôndola 1
    B('Energia e foco', [('G1A', 1, 0)], ['energia_foco', 'cafe_func']),
    B('TCM e shakes', [('G1A', 2, 0)], ['tcm', 'peso_shake'], sem_marcas=r'^MAHTA'),
    B('Peso e metabolismo', [('G1A', 3, 0), ('G1A', 4, 0), ('G1A', 5, 0)], ['peso'], ordem_marcas=['VIVEA', 'VITAFOR']),
    B('Shakes Mahta', [('G1A', 6, 0)], ['peso_shake']),
    B('Sublyme (linha da Caffeine Army)', [('G1A', 1, 1)], ['sublyme']),
    B('Supercoffee em sachê', [('G1A', 2, 1)], ['cafe_sache']),
    B('Supercoffee lata 220 g', [('G1A', 3, 1)], ['cafe_220']),
    B('Supercoffee lata 380 g', [('G1A', 4, 1)], ['cafe_380']),
    B('Supercoffee Protein', [('G1A', 5, 1)], ['cafe_prot']),
    B('Ultracoffee', [('G1A', 6, 1)], ['ultracoffee']),
    B('Barras: da mais cara para a mais barata', [('G1B', n, m) for n in (1, 2, 3, 4, 5) for m in ((0, 1) if n % 2 else (1, 0))], ['barra'], ordem='preco', frentes=2,
      sem_marcas=r'^(DUX|EQUALIV|HARTS|ALPACAS|GOLDKO|KICOFFEE|EAT CLEAN)'),
    B('Barras · rodapé, menor giro', [('G1B', 6, 0), ('G1B', 6, 1)], ['barra'], ordem='preco', frentes=2),
    # gôndola 2
    B('Nitratos', [('G2A', 1), ('G2A', 2)], ['nitrato']),
    B('Pré-treino', [('G2A', 3), ('G2A', 4), ('G2A', 5)], ['pre'], sem_marcas=r'^DUX'),
    B('Pré-treino Dux', [('G2A', 6)], ['pre']),
    B('Snacks proteicos e alfajor', [('G2B', k) for k in (1, 2, 3, 4)], ['snack_prot']),
    B('Salgadinhos e chips', [('G2B', 5), ('G2B', 6)], ['salgadinho']),
    # gôndola 3
    B('Carboidratos', [('G3A', 1, 0)], ['carbo']),
    B('Géis', [('G3A', 2, 0), ('G3A', 3, 0)], ['gel']),
    B('Eletrólitos e hidratação', [('G3A', 4, 0), ('G3A', 5, 0), ('G3A', 6, 0)], ['eletrolito'], ordem_marcas=['ESSENTIAL', 'LIQUIDIZ']),
    B('Pós-treino, aminoácidos e acessórios', [('G3A', k, 1) for k in (1, 2, 3, 4, 5, 6)], ['aminos', 'acessorio']),
    B('Biscoitos e torradas', [('G3B', k, 0) for k in (1, 2, 3, 4)], ['sg_salgado']),
    B('Polvilho (Chef Di Serio e Alere juntos)', [('G3B', 5, 0), ('G3B', 6, 0)], ['sg_polvilho']),
    B('Doces sem glúten', [('G3B', 1, 1), ('G3B', 2, 1)], ['sg_doce']),
    B('Pães e massas sem glúten', [('G3B', 3, 1), ('G3B', 4, 1)], ['sg_massa']),
    B('Farinhas e aveias', [('G3B', 5, 1)], ['sg_farinha']),
    B('Creme e condensado vegetais', [('G3B', 6, 1)], ['sg_culinaria']),
    # gôndola 4
    B('Beef protein', [('G4A', 1)], ['prot_beef'], filtro=POTE),
    B('Proteínas veganas', [('G4A', 2), ('G4A', 3)], ['prot_vegana'], filtro=POTE),
    B('Proteína do colágeno', [('G4A', 4), ('G4A', 5)], ['prot_colag'], filtro=lambda r: r['banda'] != 'dose' and 'SELVS' not in sem_acento(r['desc'])),
    B('Rodapé: Selvs e baixo giro', [('G4A', 6)], ['prot_colag', 'prot_vegana'], filtro=POTE),
    B('Doces e balas', [('G4B', 1)], ['g_doce'], filtro=lambda r: not re.search(PASTA, sem_acento(r['desc']))),
    B('Chocolates', [('G4B', k) for k in (2, 3, 4, 5)], ['g_choc']),
    B('Pastas e cremes', [('G4B', 6)], ['g_doce'], filtro=lambda r: bool(re.search(PASTA, sem_acento(r['desc'])))),
    # pontas: segundo ponto de Essential e Vitafor
    B('Essential · mais vendidos', [('PE', k) for k in (1, 2, 3, 4, 5, 6)], None, marcas=ESS, filtro=POTE, ordem='giro_tam', dup=True, frentes=2),
    B('Vitafor · mais vendidos', [('PV', k) for k in (1, 2, 3, 4, 5, 6)], None, marcas=VIT, filtro=POTE, ordem='giro_tam', dup=True, frentes=2),
    # encapsulados
    B('NAC', [('E1', 1), ('E1', 2)], ['imun'], filtro=lambda r: bool(re.search(r'NAC|ACETIL|CISTEINA', sem_acento(r['desc'])))),
    B('Própolis, colostro e defesa', [('E1', 3), ('E1', 4)], ['imun'], filtro=lambda r: bool(re.search(r'PROPOLIS|COLOSFORT|IMMUNE|MORINGA|CURCUMA', sem_acento(r['desc'])))),
    B('Antioxidantes e spirulina', [('E1', 5), ('E1', 6)], ['imun']),
    B('Probióticos', [('E2', 1)], ['int_probio']),
    B('Enzimas e cúrcuma', [('E2', 2)], ['int_enzima', 'int_curcuma']),
    B('Fibras', [('E2', 3), ('E2', 6)], ['int_fibra'], ordem_marcas=['ESSENTIAL']),
    B('Glutamina', [('E2', 4)], ['int_glutamina'], ordem_marcas=['VITAFOR', 'ESSENTIAL']),
    B('Colágeno para o intestino e Guardian', [('E2', 5)], ['int_outros']),
    B('Sono', [('E3', 1), ('E3', 2)], ['sono']),
    B('Magnésio, GABA e calma', [('E3', 3), ('E3', 4), ('E3', 5), ('E3', 6)], ['calma']),
    # chás e gourmet
    B('Chás', [('C1', k) for k in (1, 2, 3, 4, 5, 6)], ['cha'], ordem='marca'),
    B('Granolas e cereais', [('R1', 1), ('R1', 2), ('R1', 3)], ['g_cafe_manha']),
    B('Mel', [('R1', 4)], ['g_mel']),
    B('Bebidas vegetais', [('R1', 5), ('R1', 6)], ['g_bebida_veg']),
    B('Temperos', [('R2', 1), ('R2', 2)], ['g_tempero']),
    B('Molhos e pastas', [('R2', 3), ('R2', 4)], ['g_molho']),
    B('Óleos e ghee', [('R2', 5), ('R2', 6)], ['g_oleo']),
    B('Adoçantes e básicos', [('R3', 1), ('R3', 2)], ['g_basico']),
    B('Snacks gourmet', [('R3', 3)], ['g_snack']),
    B('Massas e caldos', [('R3', 4)], ['g_massa']),
    B('Presentes e bebidas', [('R3', 5), ('R3', 6)], ['g_presente']),
]


# ---------- 4. montagem ----------
PINC = {'PINCBAR': 'PINCBAR+WINSTAGE', 'WINSTAGE': 'PINCBAR+WINSTAGE'}  # mesma função: ficam juntas


def prepara(pool, rede_marca, PL):
    t = pool.copy(); t.index.name = 'sku'; t = t.reset_index()
    t['grp'] = [grupo(r) for r in t.to_dict('records')]
    t['banda'] = t.desc.map(PL.banda); t['w'] = t.desc.map(PL.largura).astype(float)
    t['giro'] = t.q3 / 13
    t['nome'] = [PL.curto(d, m) for d, m in zip(t.desc, t.marca)]; t['mc'] = t.marca.map(PL.nome_marca)
    t['linha'] = [' '.join(sem_acento(n).split()[:2]) for n in t.nome]
    t['marca_r'] = t.marca.map(lambda m: str(m).strip().upper())
    rm = rede_marca.reset_index(); rm['marca_r'] = rm.marca.map(lambda m: str(m).strip().upper())
    return t, rm


def _ordena(c, how, rm, blk=None):
    c = c.copy()
    if how == 'giro_desc': return c.sort_values(['v3', 'v11'], ascending=False)
    if how == 'giro_tam':  # pontas: os mais vendidos da marca, arrumados do menor (em cima) para o maior (embaixo)
        c['tb'] = c.banda.map({'dose': 0, 'peq': 1, 'gde': 2})
        return c.sort_values(['tb', 'w', 'v3'], ascending=[True, True, False])
    if how == 'preco':
        c['mk'] = c.marca_r.map(lambda m: PINC.get(m, m))
        pm = c.groupby('mk').preco.mean().to_dict()
        c['pmk'] = c.mk.map(pm)
        return c.sort_values(['pmk', 'mk', 'linha', 'preco'], ascending=[False, True, True, False])
    setores = set(c.setor)
    curva = rm[rm.setor.isin(setores)].groupby('marca_r').valor.sum()
    c['rk'] = [(-1e12 if m == 'VIVEA' and False else -curva.get(m, 0)) for m in c.marca_r]
    c.loc[c.marca_r.str.startswith('DUX'), 'rk'] = 1e12  # Dux por último: pior margem, vai para baixo
    if (c.marca_r == 'VIVEA').any() and c.marca_r.nunique() > 2:  # marca própria logo depois da líder: altura dos olhos (devolutiva 2.7)
        rks = sorted(set(c.loc[c.marca_r != 'VIVEA', 'rk']))
        c.loc[c.marca_r == 'VIVEA', 'rk'] = rks[0] + 0.5 if rks else 0
    lin_v = c.groupby(['marca_r', 'linha']).v3.sum().to_dict()
    c['lv'] = [-lin_v.get((m, l), 0) for m, l in zip(c.marca_r, c.linha)]
    c['tb'] = c.banda.map({'dose': 0, 'peq': 1, 'gde': 2})
    gl = blk['grupos'] if blk else []
    c['gi'] = [gl.index(g) if g in gl else 0 for g in c.grp]
    om = (blk or {}).get('ordem_marcas')
    if om:  # marca primeiro: cada marca vira um bloco, do pote menor para o maior
        c['rk'] = [next((i for i, p in enumerate(om) if m.startswith(p)), len(om)) * 1e13 + r_ for m, r_ in zip(c.marca_r, c.rk)]
        return c.sort_values(['gi', 'rk', 'marca_r', 'lv', 'linha', 'tb', 'w', 'v3'], ascending=[True, True, True, True, True, True, True, False])
    return c.sort_values(['gi', 'tb', 'rk', 'marca_r', 'lv', 'linha', 'w', 'v3'], ascending=[True, True, True, True, True, True, True, False])


def monta(pool, rede_marca, PL):
    t, rm = prepara(pool, rede_marca, PL)
    MOV = moveis()
    cap, lab, cat_de = {}, {}, {}
    for m in MOV:
        for bi, bay in enumerate(m['bays']):
            cat, wcm = bay[0]
            for n in range(1, 7):
                cap[(m['id'], bi, n)] = wcm; cat_de[(m['id'], bi)] = (cat, wcm)
    usado = {k: [] for k in cap}; ocup = {k: 0.0 for k in cap}; colocado = set(); log = []
    reg = {r['sku']: r for r in t.to_dict('records')}
    def filtra(src, blk):
        c = src if not blk['grupos'] else src[src.grp.isin(blk['grupos'])]
        if blk['marcas']: c = c[c.marca.map(sem_acento).str.contains(blk['marcas'], regex=True)]
        if blk['sem_marcas']: c = c[~c.marca.map(sem_acento).str.contains(blk['sem_marcas'], regex=True)]
        if blk['filtro'] and len(c): c = c[[bool(blk['filtro'](r)) for r in c.to_dict('records')]]
        if not blk['dup']: c = c[~c.sku.isin(colocado)]
        return c
    base_t, ext_t = t[~t.extra], t[t.extra]
    f0 = lambda r: min(3, 1 + (r['giro'] >= 0.3) + (r['giro'] >= 1))
    for blk in BLOCOS:
        slots = [(s[0], s[2] if len(s) > 2 else 0, s[1]) for s in blk['slots']]
        livre0 = sum(cap[s] - ocup[s] for s in slots)
        c = filtra(base_t, blk)
        if blk['ordem'] == 'giro_tam':  # ponta: os mais vendidos da marca até encher, com as frentes do bloco
            keep, acc = [], 0.0
            for r in c.sort_values(['v3', 'v11'], ascending=False).to_dict('records'):
                if acc + r['w'] * blk['frentes'] <= livre0: keep.append(r['sku']); acc += r['w'] * blk['frentes']
            c = c[c.sku.isin(keep)]
        elif not blk['dup']:  # prateleira que sobraria: completa com o que vende na rede, da mesma categoria
            need = sum(r['w'] * f0(r) for r in c.to_dict('records'))
            if need < 0.9 * livre0:
                e = filtra(ext_t, blk).sort_values('v3', ascending=False); add = []
                for r in e.to_dict('records'):
                    if need >= 0.9 * livre0: break
                    add.append(r['sku']); need += r['w'] * 2
                c = pd.concat([c, e[e.sku.isin(add)]])
        c = _ordena(c, blk['ordem'], rm, blk)
        if blk['limite']: c = c.head(blk['limite'])
        itens = c.to_dict('records'); tot = sum(r['w'] for r in itens); livre = sum(cap[s] - ocup[s] for s in slots)
        alvo = tot / len(slots) if blk['equilibra'] and tot <= livre else None
        k = 0; fora = []
        for r in itens:
            while k < len(slots) and (ocup[slots[k]] + r['w'] > cap[slots[k]] or (alvo and ocup[slots[k]] > 0 and ocup[slots[k]] + r['w'] / 2 > alvo * (1 + 0.0) and k < len(slots) - 1)):
                k += 1
            if k >= len(slots): fora.append(r['sku']); continue
            s = slots[k]; usado[s].append(dict(sku=r['sku'], f=1, rot=blk['rot'], fmax=blk['frentes'], dup=blk['dup'])); ocup[s] += r['w']
            if not blk['dup']: colocado.add(r['sku'])
        log.append((blk['rot'], len(itens), len(itens) - len(fora), round(tot), round(sum(cap[s] for s in slots))))
    # frentes: pelo giro (1 a cada 3 semanas: 2; 1 por semana: 3; 2 por semana: 4), Vivea com 2; depois completa até 2 onde sobra espaço
    for s, its in usado.items():
        def larg(): return sum(reg[q['sku']]['w'] * q['f'] for q in its)
        for q in its:
            r = reg[q['sku']]; g = r['giro']
            alvo = 1 + (g >= 0.3) + (g >= 1) + (g >= 2)
            if r['marca_r'] == 'VIVEA': alvo = max(alvo, 2)
            if q['dup']: alvo = q['fmax']
            q['alvo'] = min(alvo, max(q['fmax'], 2) if not q['dup'] else q['fmax'])
        for rodada in range(4):
            for q in sorted(its, key=lambda q: -reg[q['sku']]['v3']):
                if q['f'] < q['alvo'] and larg() + reg[q['sku']]['w'] <= cap[s]: q['f'] += 1
        for q in sorted(its, key=lambda q: -reg[q['sku']]['v3']):
            if q['f'] < 2 and not q['dup'] and larg() + reg[q['sku']]['w'] <= cap[s]: q['f'] += 1
        # sem espaço vazio: a sobra vira frente para quem mais vende por frente, até um produto ocupar no máximo ~metade da prateleira
        for teto in (48, 70, 200):
            while True:
                resto = cap[s] - larg()
                cand = [q for q in its if reg[q['sku']]['w'] <= resto and reg[q['sku']]['w'] * (q['f'] + 1) <= max(teto, reg[q['sku']]['w'])]
                if not cand: break
                q = max(cand, key=lambda q: (reg[q['sku']]['v3'] + 1) / q['f']); q['f'] += 1
    # saída no formato do motor (cats): uma categoria por rótulo, com a posição de cada módulo
    cats = {}
    for m in MOV:
        for bi, bay in enumerate(m['bays']):
            cat, wcm = bay[0]
            cc = cats.setdefault(cat, dict(cat=cat, onde=[], larg=[], niveis=[dict(n=n, rots=[], mods=[]) for n in range(1, 7)], skus=0, frentes=0))
            cc['onde'].append((m['id'], bi, 0, wcm)); cc['larg'].append(wcm)
            for nv in cc['niveis']:
                its = usado[(m['id'], bi, nv['n'])]
                rots = []
                for q in its:
                    if q['rot'] not in rots: rots.append(q['rot'])
                nv['rots'].append(' · '.join(rots) if rots else 'Espaço livre')
                lst = []
                for q in its:
                    r = reg[q['sku']]; lo, hi = PL.preco(int(r['sku']))
                    lst.append(dict(sku=int(r['sku']), desc=r['desc'], marca=r['marca'], prat=q['rot'], nome=r['nome'], mc=r['mc'], w=r['w'], f=q['f'],
                                    v=float(r['v3']), q=float(r['q3']), pm=float(r['preco'] or 0), mp=r['marca_r'] == 'VIVEA', b=r['banda'], s=q['rot'],
                                    pmin=lo, pmax=hi, band=PL.NOME_B[r['banda']], loc=False, dup=q['dup'], grp=r['grp']))
                    if not q['dup']: cc['skus'] += 1; cc['frentes'] += q['f']
                nv['mods'].append(lst)
    fora = t[~t.sku.isin(colocado)]
    return MOV, cats, fora, log, t
