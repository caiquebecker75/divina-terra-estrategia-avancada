# Guia de montagem de Pinheiros para o time da loja. A planta executiva da loja (R00 de 02/01/2026, folha 02/11) é o mapa:
# cada módulo real é clicável e abre o que vai nele (a vista em 3D saiu em 23/11, a pedido do Caique). Módulo a módulo com
# checklist, calendário de vitrines, o que tirar da gôndola, o pedido e a busca "onde vai este produto?".
# Lê analise/pinheiros_guia.json (gerado por fonte/pinheiros.py). Saída com estoque da loja, fora do Git: kit/pinheiros-guia.html
import base64, io, json, pathlib, sys
import fitz
from PIL import Image
R = pathlib.Path(__file__).resolve().parent.parent
G = json.loads((R / 'analise/pinheiros_guia.json').read_text())
PLANTA = pathlib.Path('/Volumes/hd caique becker/Mac Caique/Projetos/divina-terra-diagnostico/drive/planta-pinheiros-exec.pdf')
# planta: 56,64 pontos por metro; origem na fachada (X) e na parede de suplementos (Y), medida pelas cotas da folha 02/11
X0, Y0, ESC = 315.3, 108.3, 56.64
MX0, MX1, MY0, MY1 = -0.35, 14.5, -0.5, 6.85
pg = fitz.open(PLANTA)[20]
clip = fitz.Rect(X0 + MX0 * ESC, Y0 + MY0 * ESC, X0 + MX1 * ESC, Y0 + MY1 * ESC)
pix = pg.get_pixmap(dpi=165, clip=clip)
im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
b = io.BytesIO(); im.save(b, 'JPEG', quality=74); planta = 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
sk = {it['s'] for m in G['moveis'] for bay in m.get('bays', []) for sg in bay for n in sg['nv'] for it in n['it']}
VIT = R / 'analise/pinheiros_vitrines.json'  # calendário de vitrines (fonte/pinheiros_vitrines.py)
G['vit'] = json.loads(VIT.read_text()) if VIT.exists() else []
sk |= {it['s'] for m in G['vit'] for sp_ in m['sp'] for it in sp_['it'] if not it['gr']}
fotos = {}
for s in sk:
    f = R / f'assets/produtos/{s}.webp'
    if not f.exists(): continue
    ph = Image.open(f).convert('RGBA'); h = 120; w = max(1, round(ph.width * h / ph.height)); ph = ph.resize((w, h), Image.LANCZOS)
    bb = io.BytesIO(); ph.save(bb, 'WEBP', quality=62); fotos[s] = 'data:image/webp;base64,' + base64.b64encode(bb.getvalue()).decode()
for m in G['moveis']:  # foto do produto solto nos potes do granel
    for t in m.get('tubos', []):
        f = R / f'assets/produtos/granel/{t["s"]}.webp'
        if f.exists(): fotos['g' + str(t['s'])] = 'data:image/webp;base64,' + base64.b64encode(f.read_bytes()).decode()
fonte = 'data:font/ttf;base64,' + base64.b64encode((R / 'assets/fontes/GeneralSans-Variable.ttf').read_bytes()).decode()
G['planta'] = dict(x0=MX0, x1=MX1, y0=MY0, y1=MY1)
# Resposta ponto a ponto à análise de gôndolas da Divina Terra (Analise_Gondolas.docx, 29/11/2026). Cada bloco: módulo, título e pares (apontamento, o que fizemos).
AJUSTES = [
 (None, 0, 'Pontos gerais', [
  ('Onde ficam as blocagens de Essential, Vitafor, Caffeine e Pura Vida?', 'Cada marca virou um bloco dentro da categoria. Na proteína, Essential tem o módulo 5 da parede, True Source o 6, e Puravida, Equaliv e Vitafor dividem o 7 em faixas. A Caffeine Army ocupa sozinha o módulo 2 da gôndola 1, com a Sublyme no topo. Puravida fica junta em cada categoria (whey no topo do módulo 7, Blue Calm e magnésio no Bem-Estar). E, pelo contrato de dupla exposição, Essential e Vitafor ganharam um segundo ponto: a ponta da gôndola 2 é Essential e a da gôndola 4 é Vitafor, com os 14 mais vendidos de cada marca.'),
  ('Mesa do mês: não seria um diferencial? Por que ficou no fundo?', 'É um diferencial, e por isso fica onde o cliente para. A porta de Pinheiros fica do lado do granel, e a mesa está no vão central, no fim do corredor do granel, a uns 8 m da porta: é o caminho de quem entra e o único espaço com circulação livre em volta. Na visita, os clientes já paravam ali, perto do café. Perto da porta, a mesa fecharia a passagem entre a gôndola 1 e o kombucha. O tema do mês aparece logo na entrada, nas vitrines e na ponta da gôndola 1. Se a rede quiser testar a mesa mais à frente, o lugar é o canto entre a vitrine da direita e o kombucha, desde que fiquem pelo menos 0,90 m livres em volta.'),
 ]),
 ('S1', 0, 'Parede, módulo 1: vitaminas', [
  ('Vfort Ultra está no meio dos multivitamínicos (é pré-treino).', 'Foi para o pré-treino (gôndola 2, lado da parede, nível 4).'),
  ('Vitamina D espalhada pelo módulo (linhas 1, 4 e 6).', 'Toda vitamina D agora fica junta nos níveis 3 e 4, na altura dos olhos: gotas, cápsulas e D3 + K2, de todas as marcas.'),
  ('Guardian é para intestino, não é multivitamínico.', 'Foi para o Intestino (encapsulados, módulo 2, nível 5).'),
  ('Agrupar os ativos, independentemente de serem isolados.', 'O módulo ficou por ativo: níveis 1 e 2 vitamina B e vitamina C; 3 e 4 vitamina D; 5 multivitamínicos e minerais; 6 minerais e a linha infantil.'),
 ]),
 ('S2', 0, 'Parede, módulo 2: ômegas', [
  ('Ômega na linha 1 e na linha 3, separados.', 'Ômega 3 agora ocupa os níveis 1 a 4 seguidos, com Essential e Vitafor na altura dos olhos.'),
  ('Agrupar CoQ10.', 'Coenzima Q10 junta nos níveis 5 e 6.'),
  ('Linha 6: óleos vegetais são alimento.', 'O óleo de semente de abóbora saiu dos suplementos e foi para os óleos do Gourmet (módulo 2, nível 5).'),
  ('Categoria sem volume de itens: agrupar com vitaminas.', 'A prateleira de fontes vegetais tinha só esse óleo. Sem ele, o módulo ficou com ômega e coenzima, colado nas vitaminas: os módulos 1 e 2 formam um bloco só de vitaminas e ômegas.'),
 ]),
 ('S3', 0, 'Parede, módulo 3: colágeno, beleza e saúde da mulher', [
  ('Retirar o pão de mel da gôndola.', 'Saiu: foi para os doces sem glúten (gôndola 3, lado do balcão, módulo 2).'),
  ('Retirar o mel da gôndola.', 'Saiu: os méis foram para o Gourmet (módulo 1, nível 4).'),
  ('Sublyme: blocar com os itens da Caffeine.', 'Foi para o módulo da Caffeine Army (gôndola 1, lado da parede, módulo 2, nível 1).'),
  ('Temos produto para executar a gôndola de imunidade? Sugestão: juntar com intestino.', 'Temos 22 produtos (NAC, própolis, colostro, Immune+, moringa, spirulina, resveratrol, quercetina). A Imunidade saiu da parede e virou o módulo 1 dos encapsulados, colada no Intestino, como vocês sugeriram. Este módulo ficou com colágeno e beleza, colágeno articular e saúde da mulher e do homem.'),
 ]),
 ('S4', 0, 'Parede, módulo 4: creatina', [
  ('Creatinas sem fundamentação de preço e ticket, misturadas por valor e curva.', 'Agora seguem a curva que vocês passaram, da esquerda para a direita: nível 4 (olhos) Essential, Vitafor e Nutrify; nível 5 Puravida, Vivea e as demais.'),
  ('Dux, de pior margem, no meio da gôndola.', 'Dux foi para o rodapé (nível 6).'),
  ('Gomas: produto de indulgência, na altura dos olhos?', 'Sim: as gomas ficam nos níveis 2 e 3, no olhar e na mão.'),
  ('Agrupar sachês e monodoses.', 'Sachês e potes pequenos (3 g, 30 unidades, 90 e 100 g) juntos no nível 1.'),
 ]),
 ('S5', 0, 'Parede, módulos 5, 6 e 7: whey', [
  ('Whey Dux no rodapé.', 'Feito: todo pote Dux está no rodapé dos módulos 5, 6 e 7.'),
  ('Agrupar monodoses e levar o RTD para elas.', 'Todas as monodoses de proteína foram para um módulo só, o 8 da parede, inclusive a bebida pronta.'),
  ('Vitafor: tirar do rodapé e juntar os sabores.', 'Vitafor está nos níveis 3 a 5 do módulo 7, cada linha (WPC, Whey Fort 3W, Isofort) com os sabores juntos.'),
  ('True e Essential: agrupar cada marca.', 'Essential tem o módulo 5 inteiro e True Source o módulo 6 inteiro, com os potes menores em cima e os de 837 e 900 g embaixo.'),
  ('Beef misturado com whey: deixar na linha 1 ou 6.', 'Beef saiu dos módulos de whey e ficou no nível 1 da gôndola 4, lado da parede.'),
  ('Body Balance misturado com Dux e whey: agrupar todos os sabores.', 'Todos os potes Body Protein da Equaliv estão juntos no módulo 7 (níveis 2 e 3). Os sachês ficam nas monodoses.'),
  ('Pouch Bold no rodapé; Selvs, de baixo giro, no rodapé.', 'Feito: Bold no rodapé do módulo 7; Selvs no rodapé da gôndola 4, com a proteína do colágeno.'),
  ('Livestrong não é proteína: levar para aminoácidos.', 'Foi para pós-treino e aminoácidos (gôndola 3, lado da parede, módulo 2).'),
  ('Retirar Essential do rodapé (curva A).', 'Feito: nenhum produto Essential ou Vitafor ficou no rodapé, em toda a loja.'),
  ('Barra de proteína no meio do módulo 7.', 'Saiu: as barras ficam só na gôndola 1, lado do balcão.'),
 ]),
 ('S8', 0, 'Parede, módulo 8: monodoses', [
  ('Beef de novo, whey misturado com colágeno, True de novo.', 'O módulo 8 agora é só de monodoses: whey nos níveis 1 a 3, veganas, colágeno e beef no 4 e no 5, Dux e bebida pronta embaixo. Os potes de colágeno e de beef foram para a gôndola 4.'),
  ('Sachês em um único módulo.', 'Feito: todos os sachês de proteína estão aqui.'),
  ('Agrupar as opções veganas.', 'Potes veganos juntos na gôndola 4, lado da parede (níveis 2 e 3); sachês veganos juntos no nível 4 deste módulo.'),
 ]),
 ('E1', 0, 'Encapsulados, módulo 1: imunidade', [
  ('Pré-treino no módulo (Pre-Workout Dux e Exquenta).', 'Foram para o pré-treino (gôndola 2): Exquenta no nível 3, Dux no rodapé.'),
  ('Se é saúde da mulher, pode ter colágeno, Simfort Femme e vitamina E.', 'A saúde da mulher foi para a parede, no módulo 3, ao lado do colágeno, com o Simfort Femme (que estava no intestino) e a vitamina E da Yosen, que entra no pedido.'),
  ('Há praticamente só NAC, e NAC é imunidade. Se faltar produto, juntar com intestino.', 'Este módulo virou Imunidade: NAC nos níveis 1 e 2, própolis, colostro e defesa no 3 e no 4, antioxidantes no 5 e no 6. Fica colado no Intestino.'),
 ]),
 ('E2', 0, 'Encapsulados, módulo 2: intestino', [
  ('Cúrcuma + ômega pode ficar em imunidade.', 'Feito: a Cúrcuma + Ômega da True foi para a Imunidade. As outras cúrcumas ficam aqui com as enzimas.'),
 ]),
 ('E3', 0, 'Encapsulados, módulo 3: bem-estar', [
  ('Estimulantes que não combinam (Brain Up, Energyzer, Brainstorm, Focus).', 'Saíram: foram para Energia e foco, no topo da gôndola 1, lado da parede, módulo 1.'),
  ('Achocolatado infantil fora do setor.', 'O Chocolito foi para o Gourmet, com granolas e cereais.'),
  ('GABA (Pura Vida) pode entrar.', 'Já está: Blue Calm Gaba no nível 4, ao lado dos GABA da Now, da True e da Guday.'),
  ('Serenzo (Nutrify) pode entrar.', 'Não achamos Serenzo da Nutrify na base da rede, só o Calm Balance Serenzo da Fontivia, com R$ 80 de venda em 11 meses e sem setor no cadastro. Se compras confirmar, entra no nível 6.'),
  ('Pode-se adicionar complexo B.', 'O complexo B ficou nas vitaminas, para manter a regra de ativo junto. Se quiserem, colocamos uma frente extra aqui.'),
 ]),
 ('G1A', 0, 'Gôndola 1, lado da parede, módulo 1: peso e energia', [
  ('Carbo gel na finalidade errada.', 'O Carbo Action Gengibre foi para os géis (gôndola 3, lado da parede, nível 2).'),
  ('Subir os itens da Vivea.', 'O Slimfiber subiu para o nível 3, na altura dos olhos.'),
  ('Mahta no rodapé; Essential fora do rodapé.', 'Feito: Mahta no nível 6 e Feel Complete subiu para o nível 2.'),
  ('Linha 3: agrupar as marcas de TCM. Sugestão: agrupar os pré-treinos aqui.', 'TCM juntos no nível 2. Os pré-treinos ficaram todos juntos numa gôndola própria, a 2, lado da parede, com nitratos em cima, pré-treino nos olhos e Dux no rodapé: aqui não cabiam sem tirar produto. Este módulo ficou com peso, TCM e energia e foco.'),
 ]),
 ('G1A', 1, 'Gôndola 1, lado da parede, módulo 2: cafés funcionais', [
  ('Ultracoffee no rodapé.', 'Feito: toda a linha Ultracoffee no nível 6.'),
  ('Agrupar os sachês da Caffeine conforme instrução da marca.', 'Todos os sachês Supercoffee juntos no nível 2. Se a Caffeine Army mandar o guia de exposição, seguimos a ordem de sabores dela.'),
  ('Agrupar por tamanho conforme instrução da marca.', 'Latas separadas por tamanho: 220 g no nível 3 e 380 g no nível 4.'),
  ('Protein: levar pelo menos 1 frente ao setor de proteínas.', 'O Supercoffee Protein fica aqui (nível 5) e ganhou 1 frente na proteína (parede, módulo 7, nível 5).'),
 ]),
 ('G1B', 0, 'Gôndola 1, lado do balcão: barras', [
  ('Manter só barra de proteína: há pote de whey e Mondz.', 'Saíram: o whey foi para proteínas e o Mondz para os chocolates (gôndola 4, lado do balcão).'),
  ('Winstage e Pinc entregam a mesma função: deixar juntas.', 'Ficam juntas: Winstage no nível 4 e Pincbar logo abaixo, no nível 5.'),
  ('Mais Pura proteica para snacks proteicos.', 'Popbites e Pipoca Pro Cookies foram para os snacks proteicos (gôndola 2, lado do balcão).'),
  ('Tirar o whey e o chocolate do rodapé.', 'Feito.'),
  ('Manter a linha da Bold toda agrupada.', 'As barras Bold ficam juntas nos níveis 1 a 3 dos dois módulos.'),
  ('Winstage é curva A: fora do rodapé. Da mais cara para a mais barata, de cima para baixo.', 'As barras seguem o preço: das marcas mais caras (Essential, Protwins, Bold) em cima para as mais baratas embaixo. Winstage e Pincbar ficam nos níveis 4 e 5, nunca no rodapé; o rodapé ficou com as marcas de menor giro.'),
 ]),
 ('G2B', 0, 'Gôndola 2, lado do balcão: snacks proteicos', [
  ('Barras na gôndola 1 e aqui snacks com proteína, alfajor e salgadinhos.', 'Feito: snacks proteicos e alfajor nos níveis 1 a 4, salgadinhos e chips nos níveis 5 e 6.'),
  ('Retirar o whey Dux.', 'Saiu.'),
 ]),
 ('G3A', 0, 'Gôndola 3, lado da parede: performance', [
  ('Liquidz: agrupar todos, e os géis também.', 'Todos os géis juntos nos níveis 2 e 3; todos os eletrólitos, com a Liquidz inteira, nos níveis 4 a 6.'),
  ('Muscle Synergy não é pré-treino: é pós-treino.', 'Está no pós-treino e aminoácidos (módulo 2).'),
  ('Granola e chá perdidos na gôndola.', 'A Granola na Garrafa foi para o Gourmet e o Blessy para os chás.'),
 ]),
 ('G3B', 0, 'Gôndola 3, lado do balcão: sem glúten', [
  ('Módulo 1 sem proposta clara: chocolate, polvilho, creme de leite e molhos no rodapé, salgadinhos veganos.', 'O módulo 1 agora é só biscoitos e torradas sem glúten (níveis 1 a 4) e polvilho (níveis 5 e 6). Chocolates foram para a gôndola 4, molhos e tahine para o Gourmet, salgadinhos para a gôndola 2.'),
  ('Leite condensado perdido no rodapé: junto com o creme de leite?', 'Sim: condensado de aveia, creme de aveia, creme e leite de coco juntos no nível 6 do módulo 2.'),
  ('Barra de proteína perdida.', 'Saiu para as barras.'),
 ]),
 ('G4A', 0, 'Gôndola 4, lado da parede: proteínas especiais', [
  ('Seria proteína vegana? Há whey e colágeno: a proposta não ficou clara.', 'Agora é o módulo das proteínas que não são whey: beef no nível 1, veganas nos níveis 2 e 3, colágeno nos 4 e 5 e Selvs no rodapé. Whey fica só na parede.'),
 ]),
 ('G4B', 0, 'Gôndola 4, lado do balcão: chocolates e doces', [
  ('Irani é congelado: gôndola errada.', 'Os 9 produtos Irani saíram da gôndola: vão para o freezer ou saem do mix, se não houver espaço de frio.'),
  ('Barra de proteína de novo; Chef Di em dois lugares.', 'Saíram. Os polvilhos Chef Di Serio estão todos juntos na gôndola 3, lado do balcão. Este lado da gôndola 4 virou o módulo de chocolates e doces.'),
 ]),
 (None, 0, 'Também corrigimos', [
  ('Posição da porta no mapa.', 'A porta de Pinheiros fica do lado do granel, como na planta; o mapa e o calendário de vitrines foram corrigidos.'),
  ('Medidas das vitrines.', 'Vitrine da esquerda com 1,80 m e da direita com 2,30 m, ao lado da porta.'),
  ('Nenhum espaço vazio.', 'Toda prateleira sai cheia. Onde faltava produto, entraram 50 itens que vendem em outras lojas da rede, só de marcas que Pinheiros já trabalha (marcados como novos, no pedido). O resto do espaço virou frente extra para os que mais vendem.'),
 ]),
]
G['ajustes'] = [dict(mod=m, bay=b, t=t, it=[list(x) for x in its]) for m, b, t, its in AJUSTES]
def svg_uri(f, de=None, para=None):
    t = f.read_text()
    if de: t = t.replace(de, para)
    return 'data:image/svg+xml;base64,' + base64.b64encode(t.encode()).decode()
LOGO = svg_uri(R / 'assets/logos/dt-horizontal-claro.svg')
LAB = svg_uri(R / 'assets/logos/75lab-logo-lime.svg', '#C0EE4E', '#F6F4F1')
SPRITE = (R / 'fonte/icones.svg').read_text()
hf = Image.open(R / 'assets/img/f53.jpg').convert('RGB'); hf.thumbnail((900, 1200)); bh = io.BytesIO(); hf.save(bh, 'WEBP', quality=68)
HEROI = 'data:image/webp;base64,' + base64.b64encode(bh.getvalue()).decode()
# --publico: versão para o site (repositório público), sem estoque e sem venda em R$ por produto. Grava pinheiros.html na raiz.
PUBLICO = '--publico' in sys.argv
if PUBLICO:
    for m in G['moveis']:
        for bay in m.get('bays', []):
            for sg in bay:
                for nv in sg['nv']:
                    for it in nv['it']: it.pop('e', None)
        for t in m.get('tubos', []): t['e'] = 1 if t['e'] > 0 else 0
    for x in G['tirar'] + G['guardar']: x.pop('e', None)
    for mv in G['vit']:
        for sp_ in mv['sp']:
            for it in sp_['it']:
                for k in ('vm', 'v11', 'vr'): it.pop(k, None)

PAGINA = r'''<title>Pinheiros · planograma da loja</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&display=swap" rel="stylesheet">
<style>
@font-face{font-family:'General Sans';src:url('__FONTE__') format('truetype');font-weight:200 700;font-display:swap}
/* Layout: a planta da loja é a tela principal; cada módulo abre o planograma dele. Cores da Divina Terra; cor de ação separada da cor do setor. */
:root{
  --bg:#F7F5F1;--card:#FFFFFF;--fg:#2B1A14;--muted:#6F5F55;--line:#E4DACD;--aveia:#E5DDD1;--linho:#BCAD99;
  --band:#461D17;--band-fg:#F7F5F1;--accent:#7C381F;--gold:#CA942A;
  --tem:#596D49;--pedir:#C98A1B;--novo:#7C381F;--tirar:#C2452D;--olho:#FBF1DE;--shelf:#8C6A55;--cap:#AC834C;
  --serif:'Source Serif 4',Georgia,'Times New Roman',serif;--sans:'General Sans',system-ui,-apple-system,'Segoe UI',sans-serif;
}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --bg:#1B1310;--card:#271C17;--fg:#F2EBE3;--muted:#BBAA9B;--line:#3D2F27;--aveia:#33261F;--linho:#5E4C40;
  --band:#2E1E18;--band-fg:#F2EBE3;--accent:#D8875F;--gold:#E3B14E;
  --tem:#8DAA76;--pedir:#E3A93A;--novo:#D8875F;--tirar:#E26A52;--olho:#3A2D1E;--shelf:#A88972;--cap:#D2AE7C;color-scheme:dark}}
:root[data-theme="dark"]{
  --bg:#1B1310;--card:#271C17;--fg:#F2EBE3;--muted:#BBAA9B;--line:#3D2F27;--aveia:#33261F;--linho:#5E4C40;
  --band:#2E1E18;--band-fg:#F2EBE3;--accent:#D8875F;--gold:#E3B14E;
  --tem:#8DAA76;--pedir:#E3A93A;--novo:#D8875F;--tirar:#E26A52;--olho:#3A2D1E;--shelf:#A88972;--cap:#D2AE7C;color-scheme:dark}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--fg);font:15px/1.45 var(--sans);margin:0}
body::before{content:"";position:fixed;inset:0 0 auto;height:env(safe-area-inset-top,0px);z-index:30;background:var(--band)}
.w{max-width:1180px;margin:0 auto;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
h1,h2,h3{font-family:var(--sans);font-weight:500;letter-spacing:-.022em;margin:0;text-wrap:balance}
h1 em,h2 em,h3 em{font-family:var(--serif);font-style:italic;font-weight:300;letter-spacing:-.01em;color:var(--accent)}
.ic{width:18px;height:18px;flex:none}
.eb2{display:flex;align-items:center;gap:8px;font-size:12.5px;font-weight:600;letter-spacing:.09em;text-transform:uppercase;color:var(--cap)}
.eb2 .ic{width:16px;height:16px}
.sec{display:grid;gap:8px;padding-top:10px}
button{font:inherit;color:inherit;cursor:pointer}
:focus-visible{outline:3px solid var(--gold);outline-offset:2px}
.topo{background:var(--band);color:var(--band-fg)}
.topo .w{padding-block:18px 26px;display:grid;gap:22px}
.marca{display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.marca .lg{height:30px;width:auto;display:block}
.marca .sep{width:1px;height:24px;background:rgba(247,245,241,.28)}
.marca .loja{font-weight:600;font-size:15px;letter-spacing:.02em}
.marca .por{margin-left:auto;display:flex;align-items:center;gap:8px;font-size:12.5px;opacity:.75}
.marca .por img{height:15px;width:auto;display:block}
.heroi{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,.75fr);gap:28px;align-items:end}
.heroi .ht{display:grid;gap:14px;align-content:end}
.topo .eb2{color:var(--gold)}
.topo h1{font-size:clamp(34px,6vw,60px);line-height:1.02;letter-spacing:-.03em}.topo h1 em{color:var(--gold)}
.topo p{margin:0;max-width:58ch;opacity:.88;font-size:15.5px}
.hf{margin:0;position:relative;border-radius:14px;overflow:hidden;aspect-ratio:4/3;max-width:100%}
.hf img{width:100%;height:100%;object-fit:cover;display:block}
.hf figcaption{position:absolute;left:0;right:0;bottom:0;padding:22px 12px 9px;font-size:12px;background:linear-gradient(transparent,rgba(27,14,10,.75));color:#F2EBE3}
@media(max-width:760px){.heroi{grid-template-columns:1fr;gap:18px}.hf{order:-1;aspect-ratio:16/8}.marca .por{display:none}}
.prog{display:grid;grid-template-columns:auto 1fr;align-items:center;gap:6px 14px;max-width:560px;margin-top:4px}
.prog b{font-size:13.5px;font-weight:600}.prog .bar{grid-column:1/-1;height:8px;border-radius:99px;background:rgba(247,245,241,.16);overflow:hidden}
.prog .bar i{display:block;height:100%;width:0;background:var(--gold);border-radius:99px;transition:width .4s}
.rod{background:var(--band);color:var(--band-fg);margin-top:20px}
.rod .w{padding-block:28px calc(28px + env(safe-area-inset-bottom,0px));display:grid;gap:14px}
.rod .lg{height:26px;width:auto}
.rod p{margin:0;max-width:62ch;font-size:13.5px;opacity:.82;line-height:1.55}
.rod .lab{height:12px;width:auto;vertical-align:-1px;margin:0 2px}
nav.tabs{position:sticky;top:env(safe-area-inset-top,0px);z-index:20;background:var(--bg);border-bottom:1px solid var(--line)}
nav.tabs .w{display:flex;gap:22px;overflow-x:auto;scrollbar-width:none}
nav.tabs a{flex:none;display:flex;align-items:center;gap:8px;text-decoration:none;color:var(--muted);font-weight:600;font-size:14.5px;padding:15px 0 12px;border-bottom:3px solid transparent}
nav.tabs a:hover{color:var(--fg)}
nav.tabs a.on{color:var(--fg);border-bottom-color:var(--gold)}
nav.tabs a.on .ic{color:var(--accent)}
@media(max-width:760px){nav.tabs .w{gap:4px}nav.tabs a{flex-direction:column;gap:4px;font-size:11.5px;padding:10px 8px 8px;min-width:66px;text-align:center}nav.tabs a .ic{width:21px;height:21px}}
main .w{padding-block:20px 80px}
section.v{display:grid;gap:18px}
.sec+.passos,.sec+.leg,.sec+.regras{margin-top:-2px}
/* fora da aba Loja o topo encolhe: sobra tela para trabalhar */
body.compacto .hf,body.compacto .topo p{display:none}body.compacto .heroi{grid-template-columns:1fr}body.compacto .topo .w{gap:14px;padding-block:14px 18px}body.compacto .topo h1{font-size:clamp(24px,3.4vw,34px)}body.compacto .heroi .ht{gap:10px}section.v[hidden]{display:none}
.h2{font-size:clamp(23px,4.4vw,31px)}
.sub{color:var(--muted);margin:0;max-width:70ch}
.leg{display:flex;flex-wrap:wrap;gap:8px 18px}.leg span{display:inline-flex;align-items:center;gap:8px;font-size:13.5px;font-weight:500}
.dot{width:14px;height:14px;border-radius:50%;flex:none;display:inline-block}
.d-tem{background:var(--tem)}.d-pedir{background:var(--pedir)}.d-novo{background:var(--novo)}.d-livre{background:repeating-linear-gradient(135deg,var(--linho) 0 3px,transparent 3px 6px);border:1px solid var(--linho)}.d-tirar{background:var(--tirar)}
.passos{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px}
.passos div{padding:4px 0;display:grid;gap:8px;align-content:start}
.passos .pn{display:flex;align-items:center;gap:10px;color:var(--accent)}
.passos .pn i{font-style:normal;width:30px;height:30px;border-radius:50%;background:var(--band);color:var(--band-fg);display:grid;place-items:center;font-weight:600;font-size:14px}
.passos .pn .ic{width:24px;height:24px}
.passos b{font-size:16.5px;font-weight:600}.passos p{margin:0;color:var(--muted);font-size:14.5px;line-height:1.5}
.regras{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px}
.regras div{border-radius:12px;padding:16px;background:var(--aveia);display:grid;gap:6px;align-content:start}
.regras .ic{width:22px;height:22px;color:var(--accent)}
.regras b{font-size:17px;font-weight:600;letter-spacing:-.01em}.regras span{font-size:14px;color:var(--muted)}
.bigcards{display:flex;flex-wrap:wrap;border-block:1px solid var(--line)}
.bigcards div{flex:1 1 160px;padding:14px 18px 15px;border-left:1px solid var(--line);display:grid;gap:3px;font-size:13.5px;color:var(--muted);line-height:1.3}
.bigcards div:first-child{border-left:none;padding-left:0}
.bigcards b{font-family:var(--sans);font-size:clamp(30px,4.4vw,42px);font-weight:500;letter-spacing:-.03em;line-height:1;color:var(--k,var(--fg));font-variant-numeric:tabular-nums}
.h3s{font-size:19px;font-weight:600;letter-spacing:-.01em;margin-top:6px}
.nota{font-size:13px;color:var(--muted);margin:0}
/* loja: planta e 3D */
.planta{background:var(--card);border-radius:14px;padding:10px;overflow-x:auto;box-shadow:0 1px 0 var(--line),0 12px 30px -18px rgba(70,29,23,.35)}
.planta svg{display:block;width:100%;min-width:900px;height:auto}
.planta .bay{cursor:pointer}.planta .bay rect.f{transition:fill-opacity .15s}
.planta .bay:hover rect.f,.planta .bay:focus rect.f{fill-opacity:.9}
.planta .bay.sel rect.f{stroke:var(--gold);stroke-width:.06}
.planta text{font-family:var(--sans);pointer-events:none}
.legset{display:flex;flex-wrap:wrap;gap:6px 16px}.legset span{display:inline-flex;align-items:center;gap:7px;font-size:12.5px;color:var(--muted)}
/* montar */
.grupos{display:flex;gap:8px;overflow-x:auto;padding-bottom:4px;scrollbar-width:thin}
.grupos button{flex:none;border:none;border-bottom:3px solid var(--line);background:none;border-radius:0;padding:8px 4px 9px;margin-right:14px;text-align:left;display:grid;gap:2px;min-width:118px}
.grupos button b{font-size:14px}.grupos button small{color:var(--muted);font-size:12px}
.grupos button.on{border-bottom-color:var(--gold)}.grupos button.on b{color:var(--accent)}
.grupos button.ok small::after{content:" · pronto";color:var(--tem);font-weight:600}
.mod{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:18px;align-items:start}
@media(max-width:860px){.mod{grid-template-columns:1fr}}
.cab{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
.cab h3{font-size:clamp(24px,4vw,32px)}.cab .zn{font-size:12.5px;font-weight:600;letter-spacing:.09em;text-transform:uppercase;color:var(--cap)}
.seta{display:flex;gap:8px}.seta button{width:52px;height:52px;border-radius:50%;border:none;background:var(--band);color:var(--band-fg);font-size:22px;display:grid;place-items:center}
.seta button:disabled{opacity:.3;cursor:default}
.minimapa{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:6px;overflow:hidden}
.minimapa svg{display:block;width:100%;height:auto}
.setores{display:flex;gap:6px;flex-wrap:wrap}.setores span{font-size:13px;font-weight:600;padding:4px 10px;border-radius:99px;background:var(--aveia)}
.movel{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:12px 12px 10px;display:grid;gap:8px}
.movel .med{display:flex;justify-content:space-between;font-size:12px;color:var(--muted)}
.estante{display:grid;grid-template-columns:52px minmax(0,1fr)}
.nl{display:grid;align-content:center;justify-items:center;font-size:11px;color:var(--muted);line-height:1.1;text-align:center;border-bottom:4px solid var(--shelf);padding:2px}
.nl b{font-size:18px;color:var(--fg);font-family:var(--serif)}
.nl.olho{background:var(--olho)}.nl.olho span{color:var(--accent);font-weight:600}
.pr{display:flex;border-bottom:4px solid var(--shelf);min-height:84px}
.pr.olho{background:var(--olho)}
.pr.ae{min-height:40px;background:repeating-linear-gradient(135deg,var(--aveia) 0 6px,transparent 6px 12px)}
.pr.ae em{margin:auto;font-size:12px;color:var(--muted);font-style:normal}
.seg{display:flex;flex-direction:column;min-width:0;border-left:2px dashed var(--linho)}.seg:first-child{border-left:none}
.seg .rot{font-size:10.5px;color:var(--muted);padding:2px 4px 0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.seg .its{flex:1;display:flex;align-items:flex-end;padding:0 2px;gap:1px}
.it{border:none;background:none;padding:0;display:flex;flex-direction:column;align-items:stretch;justify-content:flex-end;height:100%;min-width:0;position:relative}
.it .fr{display:flex;align-items:flex-end;justify-content:center;gap:1px;height:62px}
.it .fr img{flex:1;min-width:0;max-height:62px;object-fit:contain;object-position:bottom}
.it .fr .pk{flex:1;min-width:0;height:52px;border-radius:3px 3px 1px 1px;display:flex;align-items:center;justify-content:center;overflow:hidden;font-size:8.5px;font-weight:600;line-height:1;color:#fff;text-align:center;writing-mode:vertical-rl;transform:rotate(180deg);padding:2px 0}
.it .ac{height:6px;border-radius:2px;margin-top:2px}
.it .nu{position:absolute;top:-2px;left:50%;transform:translateX(-50%);min-width:18px;height:18px;border-radius:99px;font-size:10.5px;font-weight:700;color:#fff;display:grid;place-items:center;padding:0 4px;box-shadow:0 0 0 2px var(--card)}
.livre{flex:1;align-self:stretch;margin:16px 2px 2px;border-radius:4px;background:repeating-linear-gradient(135deg,var(--aveia) 0 5px,transparent 5px 10px);display:grid;place-items:center;font-size:10px;color:var(--muted);min-width:0;text-align:center;padding:2px}
.a-tem{background:var(--tem)}.a-pedir{background:var(--pedir)}.a-novo{background:var(--novo)}
.lista{display:grid;gap:12px}
.ln{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden}
.ln h4{margin:0;padding:9px 12px;font-size:13.5px;background:var(--aveia);display:flex;gap:8px;align-items:baseline;flex-wrap:wrap}.ln h4 small{color:var(--muted);font-weight:500}
.ln.olho h4{background:var(--olho)}
.ln ol{list-style:none;margin:0;padding:0}
.ln li{display:grid;grid-template-columns:26px minmax(0,1fr) auto;gap:10px;align-items:center;padding:8px 12px;border-top:1px solid var(--line);cursor:pointer}
.ln li:first-child{border-top:none}.ln li:hover{background:var(--olho)}
.ln li .nu{width:24px;height:24px;border-radius:99px;color:#fff;font-size:12px;font-weight:700;display:grid;place-items:center}
.ln li b{font-weight:600;display:block;line-height:1.25}.ln li small{color:var(--muted);font-size:12.5px}
.ln li .q{font-size:12.5px;text-align:right;color:var(--muted);white-space:nowrap}.ln li .q b{font-size:15px;color:var(--fg)}
.chk{display:grid;gap:8px;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px}
.chk label{display:flex;gap:12px;align-items:center;font-size:15.5px;font-weight:500;cursor:pointer;padding:4px 0}
.chk input{width:26px;height:26px;accent-color:var(--tem);flex:none}
.feito{background:var(--tem);color:#fff;border-radius:12px;padding:10px 14px;font-weight:600;text-align:center}
.prox{display:grid;grid-template-columns:1fr 1fr;gap:10px}.prox button{border:none;border-radius:14px;padding:16px;font-weight:600;font-size:16px;background:var(--aveia)}
.prox button.go{background:var(--band);color:var(--band-fg)}.prox button:disabled{opacity:.35;cursor:default}
.tubos{display:grid;grid-template-columns:repeat(auto-fill,minmax(98px,1fr));gap:8px}
.tubos div{border-radius:12px 12px 4px 4px;min-height:96px;padding:8px;display:flex;flex-direction:column;gap:6px;justify-content:space-between;font-size:12.5px;font-weight:600;line-height:1.2;color:#fff}
.tubos img{width:72px;height:72px;border-radius:50%;object-fit:cover;align-self:center;border:3px solid rgba(255,255,255,.85);background:#fff}
.tubos div small{font-weight:500;opacity:.9;font-size:11px}
details.grp{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden}
details.grp summary{cursor:pointer;padding:12px 14px;font-weight:600;display:flex;justify-content:space-between;gap:10px;list-style:none}
details.grp summary::-webkit-details-marker{display:none}
details.grp summary::after{content:"+";font-size:20px;line-height:1;color:var(--accent)}details.grp[open] summary::after{content:"−"}
details.grp summary small{color:var(--muted);font-weight:500;margin-left:auto}
.tl{list-style:none;margin:0;padding:0}.tl li{display:grid;grid-template-columns:28px minmax(0,1fr) auto;gap:10px;align-items:center;padding:8px 14px;border-top:1px solid var(--line)}
.tl input{width:22px;height:22px;accent-color:var(--tirar)}.tl li.x b{text-decoration:line-through;opacity:.55}
.tl b{font-weight:500;display:block}.tl small{color:var(--muted);font-size:12.5px}.tl .q{font-weight:700;font-size:15px;white-space:nowrap}
.busca input{width:100%;font:inherit;font-size:17px;padding:14px 16px;border-radius:14px;border:2px solid var(--line);background:var(--card);color:var(--fg)}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.topo-busca{position:relative}.topo-busca .ic{position:absolute;left:16px;top:50%;transform:translateY(-50%);width:20px;height:20px;color:var(--accent);pointer-events:none}
.topo-busca input{padding-left:46px;border-color:var(--linho);box-shadow:0 6px 18px -12px rgba(70,29,23,.4)}
.topo-busca input:focus{outline:none;border-color:var(--gold)}
.achados{display:grid;gap:12px}
.achado{background:var(--card);border-radius:14px;padding:12px 14px;display:grid;gap:10px;box-shadow:0 1px 0 var(--line)}
.ah{display:grid;grid-template-columns:56px minmax(0,1fr);gap:12px;align-items:center}
.ah img,.ah .ph0{width:56px;height:64px;object-fit:contain;border-radius:8px;background:var(--aveia)}
.ah small{display:block;color:var(--muted);font-size:12.5px}.ah b{display:block;font-size:16px;font-weight:600;line-height:1.25}
.ah .tg{display:inline-block;margin-top:4px;font-size:11.5px;font-weight:600;color:#fff;border-radius:99px;padding:2px 8px}
.lugar{display:grid;grid-template-columns:minmax(0,1fr) 150px 120px;gap:12px;align-items:center;border-top:1px solid var(--line);padding-top:10px}
@media(max-width:700px){.lugar{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.lugar .onde{grid-column:1/-1}}
.onde{display:grid;gap:2px}.onde b{font-size:15px;font-weight:600}.onde span{color:var(--muted);font-size:13.5px}
.onde .nvl{color:var(--fg);font-weight:600}
.lugar .minimapa{padding:3px;border-radius:8px}
.mest{display:grid;gap:3px;background:var(--aveia);border-radius:8px;padding:6px}
.mest div{position:relative;height:12px;border-bottom:3px solid var(--shelf);display:flex;align-items:center}
.mest div em{font-style:normal;font-size:9px;color:var(--muted);position:absolute;left:-1px;top:-1px}
.mest div.alvo{background:var(--olho)}
.mest i{position:absolute;bottom:0;height:12px;border-radius:2px;background:var(--gold);box-shadow:0 0 0 2px #461D17}
.achado .ver2{grid-column:1/-1;display:flex;align-items:center;justify-content:center;gap:8px;border:none;border-radius:12px;padding:12px;font-weight:600;background:var(--band);color:var(--band-fg)}
.fora-pl{background:var(--aveia);border-radius:12px;padding:10px 14px;font-size:14px}
.it.achado-pisca .fr,.tubos div.achado-pisca{animation:pisca 1s ease-in-out 4;outline:4px solid var(--gold);outline-offset:2px;border-radius:6px}
@keyframes pisca{50%{outline-color:transparent;transform:translateY(-4px)}}
@media (prefers-reduced-motion:reduce){.it.achado-pisca .fr,.tubos div.achado-pisca{animation:none}}
.res{display:grid;gap:8px}.res button{border:1px solid var(--line);background:var(--card);border-radius:12px;padding:10px 12px;text-align:left;display:grid;grid-template-columns:46px minmax(0,1fr);gap:10px;align-items:center}
.res img,.res .ph0{width:46px;height:46px;object-fit:contain;border-radius:6px;background:var(--aveia)}
.res b{display:block;font-weight:600}.res small{color:var(--muted)}
.folha::before{content:"";justify-self:center;width:44px;height:5px;border-radius:99px;background:var(--line);margin-top:-6px}
.folha{position:fixed;inset:auto 0 0 0;z-index:40;background:var(--card);border-radius:20px 20px 0 0;box-shadow:0 -10px 40px rgba(0,0,0,.25);padding:16px max(16px,env(safe-area-inset-right,0px)) calc(18px + env(safe-area-inset-bottom,0px)) max(16px,env(safe-area-inset-left,0px));max-width:620px;margin:0 auto;display:grid;gap:12px}
.folha .tp{display:grid;grid-template-columns:96px minmax(0,1fr);gap:14px;align-items:center}
.folha img,.folha .ph0{width:96px;height:110px;object-fit:contain;border-radius:10px;background:var(--aveia)}
.folha h3{font-size:22px}.folha .mk{color:var(--muted);font-size:14px}
.folha .acao{border-radius:12px;padding:12px 14px;color:#fff;font-weight:600;font-size:15.5px}
.folha dl{display:grid;grid-template-columns:auto 1fr;gap:6px 14px;margin:0;font-size:14.5px}.folha dt{color:var(--muted)}.folha dd{margin:0;font-weight:500}
.folha .fx{border:none;background:var(--aveia);border-radius:12px;padding:12px;font-weight:600}
.veu{position:fixed;inset:0;z-index:35;background:rgba(20,12,9,.45)}
/* ajustes */
.aj{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,520px),1fr));gap:14px;align-items:start}
.ajc{background:var(--card);border-radius:14px;padding:14px 16px;display:grid;gap:10px;box-shadow:0 1px 0 var(--line)}
.ajc header{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}
.ajc h3{font-size:17px;font-weight:600;letter-spacing:-.01em}
.ajc .ver{display:inline-flex;align-items:center;gap:6px;border:none;border-radius:99px;padding:7px 12px;background:var(--aveia);font-weight:600;font-size:13px}
.ajc ol{list-style:none;margin:0;padding:0;display:grid;gap:10px}
.ajc li{display:grid;gap:4px;padding-top:10px;border-top:1px solid var(--line)}
.ajc li:first-child{border-top:none;padding-top:0}
.ajc .q{margin:0;color:var(--muted);font-size:13.5px}
.ajc .r{margin:0;display:flex;gap:8px;align-items:flex-start;font-size:14.5px;line-height:1.45}
.ajc .r .ic{width:17px;height:17px;color:var(--tem);flex:none;margin-top:2px}
/* vitrines */
.ano{display:grid;grid-template-columns:repeat(13,minmax(84px,1fr));gap:6px;overflow-x:auto;padding:2px 2px 6px;scrollbar-width:thin}
.ano button{border:1px solid var(--line);border-top:6px solid var(--c);background:var(--card);border-radius:12px;padding:7px 9px 9px;text-align:left;display:grid;gap:2px;align-content:start}
.ano button b{font-size:14.5px}.ano button small{font-size:11.5px;color:var(--muted);line-height:1.2}
.ano button.on{background:var(--c);border-color:var(--c);color:#fff}.ano button.on small{color:#fff;opacity:.88}
.ano .ag{font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.07em;color:var(--gold)}.ano button.on .ag{color:#fff}
.vt-cab{border-radius:18px;padding:18px 18px 16px;color:#fff;background:var(--c);display:grid;gap:12px}
.vt-cab h3{font-size:clamp(26px,5vw,40px);line-height:1.05}
.vt-dts{display:flex;flex-wrap:wrap;gap:6px}.vt-dts span{background:rgba(255,255,255,.17);border-radius:99px;padding:5px 12px;font-size:13.5px}
.vt-dts em{font-style:normal;opacity:.8;margin-left:6px;font-size:11.5px;text-transform:uppercase;letter-spacing:.05em}
.cron{display:grid;grid-template-columns:repeat(4,1fr)}
.cron div{display:grid;gap:1px;justify-items:center;text-align:center;font-size:12.5px;line-height:1.2;position:relative;padding:22px 4px 0}
.cron div::before{content:"";position:absolute;top:7px;left:0;right:0;height:3px;background:rgba(255,255,255,.35)}
.cron div:first-child::before{left:50%}.cron div:last-child::before{right:50%}
.cron div::after{content:"";position:absolute;top:1px;left:50%;width:15px;height:15px;margin-left:-7.5px;border-radius:50%;background:#fff;box-shadow:0 0 0 3px var(--c)}
.cron b{font:400 19px var(--serif)}
.fach{border-radius:18px;overflow:hidden;border:1px solid var(--line);background:#3d2c25}
.letreiro{background:#461D17;color:#F7F5F1;text-align:center;padding:11px;font-weight:600;font-size:15px;letter-spacing:.34em}
.vidros{display:flex;gap:10px;padding:12px 12px 0}
.vid{position:relative;border-radius:6px 6px 0 0;background:var(--vbg);box-shadow:inset 0 0 0 4px #2B1A14;min-height:320px;display:flex;flex-direction:column;justify-content:space-between;overflow:hidden}
.vid::after{content:"";position:absolute;inset:0;background:linear-gradient(115deg,rgba(255,255,255,.38) 0 18%,transparent 18% 40%,rgba(255,255,255,.16) 40% 46%,transparent 46%);pointer-events:none}
.adesivo{margin:16px 14px 0;text-align:center;font:italic 400 clamp(19px,2.6vw,27px)/1.12 var(--serif);color:var(--c);text-wrap:balance}
.vid.preta .adesivo{color:#F2EBE3}
.degraus{display:grid;gap:0;padding:12px 12px 0;margin-top:auto}
.dg{display:flex;justify-content:center;align-items:flex-end;gap:6px;padding:0 6px;border-bottom:9px solid #9C7A5E;margin:0 auto;width:100%}
.dg:nth-child(1){width:70%}.dg:nth-child(2){width:86%}
.vp{border:none;background:none;padding:0;position:relative;display:flex;align-items:flex-end;justify-content:center;flex:0 1 auto;min-width:0}
.vp img{height:78px;max-width:96px;object-fit:contain;object-position:bottom;filter:drop-shadow(0 3px 4px rgba(0,0,0,.18))}
.dg:nth-child(1) .vp img{height:64px}.dg:last-child .vp img{height:88px}
.vp.gr img{width:74px;height:74px;max-width:none;border-radius:50%;object-fit:cover;border:5px solid #E5DDD1;box-shadow:0 4px 0 #9C7A5E,0 6px 10px rgba(0,0,0,.18);filter:none}
.dg:nth-child(1) .vp.gr img{width:62px;height:62px}.mesa-il .vp.gr img,.ponta-il .vp.gr img{width:56px;height:56px;border-width:4px}
.vp .pk{width:52px;height:70px;border-radius:4px;color:#fff;font-size:9px;display:grid;place-items:center;text-align:center;padding:2px}
.vp .nu{position:absolute;top:-6px;left:-4px;min-width:20px;height:20px;border-radius:99px;font:700 11px/20px var(--sans);font-style:normal;color:#fff;background:#461D17;box-shadow:0 0 0 2px #fff;text-align:center;padding:0 4px}
.vp em{position:absolute;bottom:2px;left:50%;transform:translateX(-50%);font:700 9.5px var(--sans);font-style:normal;text-transform:uppercase;letter-spacing:.04em;background:var(--pedir);color:#fff;border-radius:99px;padding:1px 6px;white-space:nowrap}
.vrot{position:relative;z-index:1;background:#2B1A14;color:#F2EBE3;font-size:12.5px;padding:7px 10px;display:flex;gap:8px;align-items:center}
.vrot i,.tt i{font-style:normal;width:22px;height:22px;border-radius:50%;background:var(--gold);color:#2B1A14;font-weight:700;display:grid;place-items:center;flex:none}
.porta{flex:.75;border-radius:6px 6px 0 0;background:linear-gradient(90deg,#2B1A14,#4a382f 50%,#2B1A14);box-shadow:inset 0 0 0 4px #2B1A14;position:relative;display:grid;place-items:end center;padding-bottom:16px;color:#F2EBE3;font-size:12px;letter-spacing:.2em;text-transform:uppercase}
.porta::before{content:"";position:absolute;right:16%;top:46%;width:5px;height:42px;border-radius:3px;background:#CA942A}
.calcada{height:16px;background:repeating-linear-gradient(90deg,#BCAD99 0 46px,#a8977f 46px 48px)}
@media(max-width:720px){.vidros{flex-direction:column;padding:10px}.porta{display:none}.vid{min-height:250px;border-radius:6px}.vp img{height:66px;max-width:78px}.dg:last-child .vp img{height:74px}.dg:nth-child(1) .vp img{height:56px}}
.vt-g{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px}
@media(max-width:980px){.vt-g{grid-template-columns:1fr 1fr}}@media(max-width:640px){.vt-g{grid-template-columns:1fr}}
.cartao2{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px;display:grid;gap:10px;align-content:start}
.tt{display:flex;gap:9px;align-items:center}.tt b{font-size:15px}.tt small{display:block;color:var(--muted);font-size:12.5px;font-weight:400}
.cartao2 h4{margin:0;font:400 22px/1.1 var(--serif)}
.mesa-il{display:grid;justify-items:center;padding-top:6px}
.mesa-il .prods{display:flex;flex-wrap:wrap;justify-content:center;align-items:flex-end;gap:4px 6px;padding:0 8px;width:100%}
.mesa-il .vp img{height:58px;max-width:70px}
.tampo{width:100%;height:16px;border-radius:8px;background:linear-gradient(#d6c1a6,#b39577);box-shadow:0 4px 0 #8C6A55}
.pes{display:flex;justify-content:space-between;width:78%}.pes i{width:9px;height:46px;background:#8C6A55;border-radius:0 0 3px 3px}
.ponta-il{border:5px solid #8C6A55;border-top:none;border-radius:0 0 6px 6px;background:var(--olho);display:grid}
.testeira{background:var(--c);color:#fff;text-align:center;font-weight:600;font-size:14px;padding:7px;border-radius:6px 6px 0 0}
.ponta-il .prat{display:flex;justify-content:center;align-items:flex-end;gap:5px;min-height:74px;padding:6px 6px 0;border-bottom:7px solid #8C6A55}
.ponta-il .vp img{height:58px;max-width:64px}
.mini2 svg{display:block;width:100%;height:auto;border-radius:10px}
.vt-g2{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:14px;align-items:start}
@media(max-width:860px){.vt-g2{grid-template-columns:1fr}}
.ln li .tag{font-size:11.5px;font-weight:600;border-radius:99px;padding:2px 8px;color:#fff;background:var(--tem)}.ln li .tag.pd{background:var(--pedir)}
.ln li img.th{width:34px;height:34px;object-fit:contain}
.est3{display:grid;gap:8px}.est3 div{border-left:5px solid var(--k);background:var(--card);border-radius:8px;padding:8px 12px;font-size:14px}.est3 b{display:block;color:var(--k);font-size:12.5px}
.peso{display:flex;height:22px;border-radius:6px;overflow:hidden;font-size:11.5px;font-weight:700;color:#fff}.peso span{display:grid;place-items:center}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
</style>

<header class="topo"><svg width="0" height="0" style="position:absolute" aria-hidden="true">__SPRITE__</svg><div class="w">
  <div class="marca"><img class="lg" src="__LOGO__" alt="Divina Terra"><span class="sep"></span><span class="loja">Pinheiros</span><span class="por">Guia da loja por <img src="__LAB__" alt="75 LAB"></span></div>
  <div class="heroi">
    <div class="ht">
      <span class="eb2"><svg class="ic"><use href="#i-gondola"/></svg>Piloto do planograma · dezembro de 2026</span>
      <h1>A loja nova, <em>módulo a módulo</em></h1>
      <p>Toque num móvel da planta para ver o que vai nele. Monte um módulo por vez e marque quando terminar. Cada foto é uma frente, e a cor embaixo do produto diz o que fazer.</p>
      <div class="prog"><b id="pgTxt">0 módulos montados</b><div class="bar"><i id="pgBar"></i></div></div>
    </div>
    <figure class="hf"><img src="__HEROI__" alt="Corredor da loja de Pinheiros, com as gôndolas e a parede de suplementos"><figcaption>Pinheiros, na visita de 14/10/2026</figcaption></figure>
  </div>
</div></header>
<nav class="tabs" aria-label="Partes do guia"><div class="w">
  <a href="#loja" data-v="loja"><svg class="ic"><use href="#i-mapa"/></svg><span>Loja</span></a><a href="#montar" data-v="montar"><svg class="ic"><use href="#i-gondola"/></svg><span>Montar</span></a><a href="#ajustes" data-v="ajustes"><svg class="ic"><use href="#i-check"/></svg><span>Ajustes</span></a><a href="#vitrines" data-v="vitrines"><svg class="ic"><use href="#i-loja"/></svg><span>Vitrines</span></a><a href="#inicio" data-v="inicio"><svg class="ic"><use href="#i-livro"/></svg><span>Como montar</span></a>
  <a href="#tirar" data-v="tirar"><svg class="ic"><use href="#i-pacote"/></svg><span>Tirar</span></a><a href="#pedido" data-v="pedido"><svg class="ic"><use href="#i-caminhao"/></svg><span>Pedido</span></a><a href="#buscar" data-v="buscar"><svg class="ic"><use href="#i-busca"/></svg><span>Achar produto</span></a>
</div></nav>
<main><div class="w">

<section class="v" id="v-loja">
  <div class="cab"><div class="sec"><span class="eb2"><svg class="ic"><use href="#i-mapa"/></svg>Planta da loja · 93,53 m²</span><h2 class="h2">Pinheiros, <em>como ela é</em></h2><p class="sub">Cada móvel está pintado com o setor que vai nele. Toque num módulo para abrir o planograma.</p></div></div>
  <div class="busca topo-busca"><svg class="ic"><use href="#i-busca"/></svg><label for="q0" class="vh">Achar produto</label><input id="q0" type="search" placeholder="Achar produto: nome, marca ou código" autocomplete="off"></div>
  <div class="res" id="res0"></div>
  <div id="boxPlanta" class="planta"><svg id="svgPlanta" role="img" aria-label="Planta da loja de Pinheiros com os módulos clicáveis"></svg></div>
  <div class="legset" id="legSet"></div>
  <p class="nota">Planta do projeto executivo (Arquitetura de Consumo, R00 de 02/01/2026, folha 02/11), conferida com as fotos da visita de 14/10. A entrada fica à esquerda. Arraste para o lado no celular. Confira as medidas com trena antes de montar.</p>
</section>

<section class="v" id="v-montar" hidden>
  <div class="grupos" id="grupos" role="tablist" aria-label="Móveis da loja"></div>
  <div id="palco"></div>
</section>

<section class="v" id="v-ajustes" hidden>
  <div class="sec"><span class="eb2"><svg class="ic"><use href="#i-check"/></svg>Versão de 29/11/2026 · análise de gôndolas da Divina Terra</span><h2 class="h2">O que mudou <em>em cada módulo</em></h2>
  <p class="sub">Cada apontamento da análise, com o que fizemos no planograma. Toque em "Ver o módulo" para abrir o desenho.</p></div>
  <div class="bigcards" id="ajNum"></div>
  <div id="ajLista" class="aj"></div>
</section>

<section class="v" id="v-vitrines" hidden>
  <div class="sec"><span class="eb2"><svg class="ic"><use href="#i-calendario"/></svg>Dezembro de 2026 a dezembro de 2027</span><h2 class="h2">Uma vitrine <em>por mês</em></h2><p class="sub">Um tema por mês, ligado às datas da rede. Para cada mês: o que vai nas duas vitrines, na mesa do mês e na ponta da entrada, com a data de montar e de desmontar. Toque num mês e num produto.</p></div>
  <div class="ano" id="ano" role="tablist" aria-label="Meses"></div>
  <div id="mesv" style="display:grid;gap:16px"></div>
</section>

<section class="v" id="v-inicio" hidden>
  <div class="sec"><span class="eb2"><svg class="ic"><use href="#i-livro"/></svg>Antes de começar</span><h2 class="h2">Como <em>montar</em></h2></div>
  <div class="passos">
    <div><span class="pn"><i>1</i><svg class="ic"><use href="#i-regua"/></svg></span><b>Meça com trena</b><p>Cada módulo tem a medida da planta: 0,80 ou 1,10 m na parede, 0,90 ou 1,30 m na gôndola. Se for diferente, avise.</p></div>
    <div><span class="pn"><i>2</i><svg class="ic"><use href="#i-pacote"/></svg></span><b>Tire o que sai</b><p>Na aba "Tirar da gôndola" está o que não volta para a prateleira. Separe antes de montar.</p></div>
    <div><span class="pn"><i>3</i><svg class="ic"><use href="#i-camadas"/></svg></span><b>Monte de cima para baixo</b><p>Um módulo por vez, nível 1 primeiro. Esvazie, limpe e arrume pela foto.</p></div>
    <div><span class="pn"><i>4</i><svg class="ic"><use href="#i-tag"/></svg></span><b>Etiqueta e foto</b><p>Etiqueta de preço em cada produto e uma foto do módulo pronto para o grupo.</p></div>
  </div>
  <div class="sec"><span class="eb2"><svg class="ic"><use href="#i-olho"/></svg>Legenda</span><h2 class="h2">O que cada <em>cor</em> quer dizer</h2></div>
  <div class="leg"><span><i class="dot d-tem"></i>Já tem na loja: pegue e arrume aqui</span><span><i class="dot d-pedir"></i>Chega no pedido: deixe o espaço e a etiqueta</span><span><i class="dot d-novo"></i>Novo na loja: chega no pedido</span></div>
  <div class="sec"><span class="eb2"><svg class="ic"><use href="#i-regras"/></svg>Exposição</span><h2 class="h2">Quatro regras <em>de ouro</em></h2></div>
  <div class="regras">
    <div><svg class="ic"><use href="#i-olho"/></svg><b>Nos olhos, o que mais vende</b><span>Níveis 3 e 4, marcados em amarelo no desenho.</span></div>
    <div><svg class="ic"><use href="#i-balanca"/></svg><b>Pesado embaixo</b><span>Pote acima de 500 g só nos níveis 5 e 6.</span></div>
    <div><svg class="ic"><use href="#i-selo"/></svg><b>Marca junta, líder no meio</b><span>Os produtos da mesma marca ficam lado a lado.</span></div>
    <div><svg class="ic"><use href="#i-grade"/></svg><b>Uma prateleira, um tipo</b><span>Cada prateleira tem um tipo de produto e um tamanho.</span></div>
  </div>
  <div class="bigcards" id="numeros"></div>
</section>

<section class="v" id="v-tirar" hidden>
  <div class="sec"><span class="eb2"><svg class="ic"><use href="#i-pacote"/></svg>Antes de montar</span><h2 class="h2">O que <em>sai</em> da gôndola</h2><p class="sub">Faça isto antes de montar. Marque cada produto quando tirar.</p></div>
  <div class="bigcards"><div style="--k:var(--tirar)"><b id="nTirar">0</b>parados: não vendem desde julho</div><div style="--k:var(--muted)"><b id="nGuardar">0</b>ainda vendem, mas ficaram sem lugar</div></div>
  <h3 class="h3s">Parados: levar para a mesa de oferta ou para transferência</h3>
  <p class="sub">Não repor. Não precisa queimar preço: a rede decide se vão para outra loja.</p>
  <div class="lista" id="lTirar"></div>
  <h3 class="h3s">Ainda vendem: guardar no estoque</h3>
  <p class="sub">Volta para a prateleira quando abrir espaço livre no setor. Quando acabar, não repor.</p>
  <div class="lista" id="lGuardar"></div>
</section>

<section class="v" id="v-pedido" hidden>
  <div class="sec"><span class="eb2"><svg class="ic"><use href="#i-caminhao"/></svg>Pedido para a rede</span><h2 class="h2">O que <em>chega</em> no pedido</h2></div>
  <p class="sub">Produtos do planograma sem estoque ou com pouco. Na prateleira, deixe o espaço e a etiqueta: quando chegar, é só colocar.</p>
  <div class="bigcards" id="pedNum"></div>
  <div class="lista" id="lPedido"></div>
</section>

<section class="v" id="v-buscar" hidden>
  <div class="sec"><span class="eb2"><svg class="ic"><use href="#i-busca"/></svg>Achar produto</span><h2 class="h2">Onde fica <em>este produto?</em></h2><p class="sub">Digite o nome, a marca ou o código. Aparece o móvel, a prateleira e a posição, com o desenho marcando o lugar.</p></div>
  <div class="busca topo-busca"><svg class="ic"><use href="#i-busca"/></svg><label for="q" class="vh">Achar produto</label><input id="q" type="search" placeholder="Ex.: creatina Essential, ômega, 886" autocomplete="off"></div>
  <div class="res" id="res"></div>
</section>
</div></main>
<footer class="rod"><div class="w">
  <img class="lg" src="__LOGO__" alt="Divina Terra">
  <p>Guia de montagem da Divina Terra Pinheiros, feito pela <img class="lab" src="__LAB__" alt="75 LAB"> com a planta executiva da loja (R00, folha 02/11), o estoque de 12/11 e a venda de julho a setembro de 2026. O que você marca fica salvo só neste aparelho.</p>
</div></footer>
<div id="folha" hidden></div>

<script type="application/json" id="dados">__DADOS__</script>
<script type="application/json" id="fotos">__FOTOS__</script>
<script type="application/json" id="planta">"__PLANTA__"</script>
<script>
(function(){
'use strict';
const G=JSON.parse(document.getElementById('dados').textContent);
const F=JSON.parse(document.getElementById('fotos').textContent);
const PLANTA=JSON.parse(document.getElementById('planta').textContent);
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=t=>String(t==null?'':t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const num=(v,c=0)=>Number(v).toLocaleString('pt-BR',{minimumFractionDigits:c,maximumFractionDigits:c});
const NIV={1:'Alto',2:'Alto',3:'Olhos',4:'Olhos',5:'Mão',6:'Baixo'};
const ACAO={tem:['Já tem na loja','Pegue no estoque e arrume aqui.'],pedir:['Chega no pedido','Deixe o espaço e a etiqueta. Quando chegar, coloque aqui.'],novo:['Novo na loja','Produto essencial da rede que a loja ainda não tinha. Chega no pedido.']};
const COR={'Vitaminas':'#C0673C','Ômegas':'#D08752','Colágeno':'#C98F78','Creatina':'#A0482A','Proteínas':'#7C381F','Monodoses':'#9A4A2A','Proteínas veganas':'#6E3B2A',
  'Peso e energia':'#95A97D','Cafés funcionais':'#7E8F5C','Pré-treino':'#4F6340','Performance':'#596D49','Barras':'#CA942A','Snacks proteicos':'#B07F22','Sem Glúten':'#AC834C','Chocolates':'#5A2A1E',
  'Essential':'#3A3530','Vitafor':'#A8362B','Imunidade':'#A86E50','Intestino':'#B07355','Bem-Estar':'#8C4F3A','Chás':'#6B7E4E','Gourmet':'#461D17','Granel':'#8C6A55'};
const FAM={'Castanhas e frutas secas':'#7C381F','Grãos, cereais e farinhas':'#9C8770','Sementes e temperos':'#596D49','Chás e snacks':'#B07F22'};
const PAL=['#7C381F','#596D49','#AC834C','#461D17','#8C6A55','#6B7E4E','#9A4A2A','#B07F22'];
const corMarca=m=>{let h=0;for(const c of String(m))h=(h*31+c.charCodeAt(0))>>>0;return PAL[h%PAL.length]};
const MV=G.moveis;
// paradas na ordem do percurso: parede, gôndolas, encapsulados, lado direito
const ST=[];MV.forEach((m,mi)=>{if(m.grupo==='granel')ST.push({mi,bi:0,gr:true});else m.bays.forEach((_,bi)=>ST.push({mi,bi}))});
const GRUPOS=[['Parede de suplementos',m=>m.grupo==='parede'],['Gôndola 1',m=>m.id.startsWith('G1')],['Gôndola 2',m=>m.id.startsWith('G2')],['Gôndola 3',m=>m.id.startsWith('G3')],['Gôndola 4',m=>m.id.startsWith('G4')],
  ['Pontas de marca',m=>m.grupo==='ponta'],['Encapsulados',m=>m.grupo==='fundo'],['Chás e Gourmet',m=>m.grupo==='direita'],['Granel',m=>m.grupo==='granel']];
const grupoDe=si=>GRUPOS.findIndex(([_,f])=>f(MV[ST[si].mi]));
const setoresDe=st=>st.gr?['Granel']:[...new Set(MV[st.mi].bays[st.bi].map(s=>s.c))];
const nomeSt=st=>{const m=MV[st.mi];return m.bays&&m.bays.length>1?`${m.nome}, módulo ${st.bi+1}`:m.nome};
const larguraSt=st=>{const m=MV[st.mi];if(st.gr)return m.x1-m.x0;return MV[st.mi].bays[st.bi].reduce((a,s)=>a+s.w,0)/100+0.04};
// índice para busca
const IDX=[];ST.forEach((st,si)=>{if(st.gr){MV[st.mi].tubos.forEach((t,k)=>IDX.push({si,it:{s:t.s,n:t.n,m:'A granel',f:1,a:t.e>0?'tem':'pedir',e:t.e,p:0},n:0,rot:t.fam,setor:'Granel',tubo:MV[st.mi].k0+k+1}));return}
  MV[st.mi].bays[st.bi].forEach(sg=>sg.nv.forEach(n=>n.it.forEach(it=>IDX.push({si,it,n:n.n,rot:n.r,setor:sg.c}))))});
// progresso guardado só neste aparelho
let EST={};try{EST=JSON.parse(localStorage.getItem('pin-plano-v2')||'{}')}catch(e){EST={}}
const salva=()=>{try{localStorage.setItem('pin-plano-v2',JSON.stringify(EST))}catch(e){}};
const chave=si=>MV[ST[si].mi].id+'-'+ST[si].bi;
const pronto=si=>!!(EST[chave(si)]&&EST[chave(si)].montado);
function progresso(){
  const ok=ST.filter((_,si)=>pronto(si)).length;
  $('#pgTxt').textContent=`${ok} de ${ST.length} módulos montados`;$('#pgBar').style.width=(ok/ST.length*100)+'%';
  $$('#grupos button').forEach((b,gi)=>{const sis=ST.map((_,si)=>si).filter(si=>grupoDe(si)===gi);const n=sis.filter(pronto).length;b.querySelector('small').textContent=`${n} de ${sis.length} prontos`;b.classList.toggle('ok',n===sis.length&&n>0)});
  desenhaPlanta();
}
const VIS=['loja','montar','ajustes','vitrines','inicio','tirar','pedido','buscar'];
function mostra(v){if(!VIS.includes(v))v='loja';document.body.classList.toggle('compacto',v!=='loja');VIS.forEach(x=>{$('#v-'+x).hidden=x!==v});$$('nav.tabs a').forEach(a=>a.classList.toggle('on',a.dataset.v===v));if(v==='montar')desenha();if(v==='vitrines')desenhaV();if(v==='ajustes')desenhaAj();}
window.addEventListener('hashchange',()=>{mostra(location.hash.slice(1));if(!ACHAR)window.scrollTo(0,0)});
// ---------- legenda de setores ----------
$('#legSet').innerHTML=Object.entries(COR).map(([k,v])=>`<span><i class="dot" style="background:${v}"></i>${esc(k)}</span>`).join('');
// ---------- planta ----------
const P=G.planta;
function retangulos(m,bi){ // retângulo de cada módulo dentro do móvel, na planta
  if(m.grupo==='granel'||!m.bays)return[{x:m.x0,y:m.y0,w:m.x1-m.x0,h:m.y1-m.y0}];
  const tot=m.bays.reduce((a,b)=>a+b.reduce((s,x)=>s+x.w,0),0);let acc=0;const out=[];
  m.bays.forEach(b=>{const wb=b.reduce((s,x)=>s+x.w,0)/tot;if(m.grupo==='fundo'||m.grupo==='ponta')out.push({x:m.x0,y:m.y0+acc*(m.y1-m.y0),w:m.x1-m.x0,h:wb*(m.y1-m.y0)});else out.push({x:m.x0+acc*(m.x1-m.x0),y:m.y0,w:wb*(m.x1-m.x0),h:m.y1-m.y0});acc+=wb});
  return bi==null?out:[out[bi]];
}
let selSt=null;
function desenhaPlanta(){
  const svg=$('#svgPlanta');const W=P.x1-P.x0,H=P.y1-P.y0;
  svg.setAttribute('viewBox',`${P.x0} ${P.y0} ${W} ${H}`);
  let s=`<image href="${PLANTA}" x="${P.x0}" y="${P.y0}" width="${W}" height="${H}" preserveAspectRatio="none"/>`;
  ST.forEach((st,si)=>{const m=MV[st.mi];const r=retangulos(m,st.gr?null:st.bi)[0];const sets=setoresDe(st);
    const partes=st.gr?[{c:'Granel',w:1}]:m.bays[st.bi];const tw=partes.reduce((a,p)=>a+p.w,0);let acc=0;
    let fill='';partes.forEach(p=>{const fw=p.w/tw;const rr=(m.grupo==='fundo'||m.grupo==='ponta')?{x:r.x,y:r.y+acc*r.h,w:r.w,h:fw*r.h}:{x:r.x+acc*r.w,y:r.y,w:fw*r.w,h:r.h};acc+=fw;
      const vt=m.grupo==='fundo'||m.grupo==='ponta',tx=st.gr?m.nome:p.c,lx=rr.x+rr.w/2,ly=rr.y+rr.h/2,fz=Math.min(.19,(vt?rr.h:rr.w)/Math.max(4,tx.length)*1.45,(vt?rr.w:rr.h)*.62);
      fill+=`<rect class="f" x="${rr.x}" y="${rr.y}" width="${rr.w}" height="${rr.h}" fill="${COR[p.c]||'#8C6A55'}" fill-opacity=".74" stroke="#fff" stroke-width=".025"/>
        <text x="${lx}" y="${ly+fz*.36}" text-anchor="middle" font-size="${fz}" font-weight="700" fill="#fff" ${vt?`transform="rotate(-90 ${lx} ${ly})"`:''}>${esc(tx)}</text>`});
    const ok=pronto(si);const rot=st.gr?m.nome:sets.join(' + ');
    s+=`<g class="bay${selSt===si?' sel':''}" tabindex="0" role="button" data-si="${si}" aria-label="${esc(nomeSt(st))}: ${esc(rot)}">${fill}
      ${ok?`<circle cx="${r.x+r.w-.12}" cy="${r.y+.12}" r=".11" fill="var(--tem)" stroke="#fff" stroke-width=".02"/><path d="M${r.x+r.w-.17} ${r.y+.12}l.04 .04l.08-.08" stroke="#fff" stroke-width=".03" fill="none"/>`:''}</g>`;
  });
  // pontas e mesa do mês, para orientar
  G.obj.filter(o=>o.t==='ponta'||o.t==='mesames').forEach(o=>{s+=`<rect x="${o.x0}" y="${o.y0}" width="${o.x1-o.x0}" height="${o.y1-o.y0}" fill="${o.t==='ponta'?'#CA942A':'#FBF1DE'}" fill-opacity="${o.t==='ponta'?.85:.9}" stroke="#CA942A" stroke-width=".03" ${o.t==='mesames'?'stroke-dasharray=".08 .06" rx=".2"':''}/>`;
    if(o.t==='mesames')s+=`<text x="${(o.x0+o.x1)/2}" y="${(o.y0+o.y1)/2+.06}" text-anchor="middle" font-size=".17" font-weight="700" fill="#461D17">Mesa do mês</text>`});
  s+=`<rect x="${P.x0+.02}" y="4.5" width=".28" height="1.08" rx=".06" fill="#461D17"/><text x="${P.x0+.21}" y="5.04" text-anchor="middle" font-size=".17" font-weight="700" fill="#F7F5F1" transform="rotate(-90 ${P.x0+.21} 5.04)">ENTRADA</text>`;
  svg.innerHTML=s;
  $$('.bay',svg).forEach(g=>{const go=()=>abreSt(+g.dataset.si);g.addEventListener('click',go);g.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();go()}})});
}
function abreSt(si){cur=si;selSt=si;location.hash='montar';mostra('montar');if(!ACHAR)window.scrollTo(0,0)}
// ---------- montar ----------
let cur=0;
try{const u=+localStorage.getItem('pin-plano-pos');if(u>=0&&u<ST.length)cur=u}catch(e){}
$('#grupos').innerHTML=GRUPOS.map(([n],gi)=>`<button role="tab" data-g="${gi}"><b>${esc(n)}</b><small></small></button>`).join('');
$$('#grupos button').forEach(b=>b.addEventListener('click',()=>{const gi=+b.dataset.g;cur=ST.findIndex((_,si)=>grupoDe(si)===gi);desenha();b.scrollIntoView({inline:'center',block:'nearest'})}));
function tile(it,k,larg){const f=Math.max(1,it.f);const ph=F[it.s];
  const fr=Array.from({length:f},()=>ph?`<img src="${ph}" alt="">`:`<span class="pk" style="background:${corMarca(it.m)}">${esc(it.m)}</span>`).join('');
  return `<button class="it" style="flex:0 0 ${larg}%" data-k="${k}" data-s="${it.s}" aria-label="${k}. ${esc(it.n)}"><span class="fr">${fr}</span><span class="ac a-${it.a}"></span><span class="nu a-${it.a}">${k}</span></button>`}
function miniMapa(si){const st=ST[si];const m=MV[st.mi];const r=retangulos(m,st.gr?null:st.bi)[0];
  return `<div class="minimapa"><svg viewBox="${P.x0} ${P.y0} ${P.x1-P.x0} ${P.y1-P.y0}" aria-label="Onde fica este módulo"><image href="${PLANTA}" x="${P.x0}" y="${P.y0}" width="${P.x1-P.x0}" height="${P.y1-P.y0}" preserveAspectRatio="none" opacity=".55"/>
    <rect x="${r.x-.12}" y="${r.y-.12}" width="${r.w+.24}" height="${r.h+.24}" fill="#CA942A" fill-opacity=".85" stroke="#461D17" stroke-width=".06" rx=".06"/><circle cx="${r.x+r.w/2}" cy="${r.y+r.h/2}" r=".45" fill="none" stroke="#CA942A" stroke-width=".08"/></svg></div>`}
function desenha(){
  try{localStorage.setItem('pin-plano-pos',String(cur))}catch(e){}
  const gi=grupoDe(cur);$$('#grupos button').forEach((b,i)=>{b.classList.toggle('on',i===gi);b.setAttribute('aria-selected',i===gi)});
  const st=ST[cur],m=MV[st.mi],p=$('#palco'),key=chave(cur),stt=EST[key]||{};
  const anda=d=>{cur=Math.max(0,Math.min(ST.length-1,cur+d));selSt=cur;desenha();$('#v-montar').scrollIntoView({block:'start'})};
  const cab=`<div class="cab"><div><div class="zn">Parada ${cur+1} de ${ST.length} · ${esc(GRUPOS[gi][0])}</div><h3>${esc(nomeSt(st))}</h3></div>
    <div class="seta"><button id="ant" aria-label="Módulo anterior" ${cur===0?'disabled':''}>‹</button><button id="seg" aria-label="Próximo módulo" ${cur===ST.length-1?'disabled':''}>›</button></div></div>`;
  const checks=(a,b,c)=>`<div class="chk"><b>Checklist deste módulo</b>
      <label><input type="checkbox" id="c1" ${stt.limpo?'checked':''}> ${a}</label><label><input type="checkbox" id="c2" ${stt.montado?'checked':''}> ${b}</label><label><input type="checkbox" id="c3" ${stt.foto?'checked':''}> ${c}</label>
      ${stt.montado?'<div class="feito">Módulo pronto. Muito bem!</div>':''}</div>`;
  const prox=`<div class="prox"><button id="ant2" ${cur===0?'disabled':''}>‹ Anterior</button><button class="go" id="seg2" ${cur===ST.length-1?'disabled':''}>${cur<ST.length-1?'Próximo módulo ›':'Fim da montagem'}</button></div>`;
  if(st.gr){
    const t=m.tubos.map((x,k)=>`<div data-s="${x.s}" style="background:${FAM[x.fam]||'#8C6A55'}">${F['g'+x.s]?`<img src="${F['g'+x.s]}" alt="">`:''}<span>${m.k0+k+1}. ${esc(x.n)}</span><small>${esc(x.fam)}${x.e>0?'':' · pedido'}</small></div>`).join('');
    p.innerHTML=`<div class="mod"><div style="display:grid;gap:12px;min-width:0">${cab}${miniMapa(cur)}<p class="sub">${esc(m.nota)} Na ordem, por família: castanhas e frutas secas na altura dos olhos.</p>
      <div class="leg">${Object.entries(FAM).map(([k,v])=>`<span><i class="dot" style="background:${v}"></i>${esc(k)}</span>`).join('')}</div><div class="tubos">${t}</div></div>
      <div style="display:grid;gap:12px;min-width:0">${checks('Limpei os potes e os dispensers','Coloquei na ordem, com etiqueta de preço','Placa de granel visível da porta e potinho de prova')}${prox}</div></div>`;
  }else{
    const b=m.bays[st.bi];const itens=[];let k=0;
    const niveis=[1,2,3,4,5,6].map(n=>{const linha=b.map(sg=>{const nv=sg.nv.find(x=>x.n===n)||{it:[],r:''};return{sg,nv,its:nv.it.map(it=>({it,k:++k}))}});linha.forEach(l=>l.its.forEach(x=>itens.push(Object.assign({n,rot:l.nv.r,setor:l.sg.c},x))));return{n,linha}});
    let est='<div class="estante">';
    if(m.niv===7)est+=`<div class="nl"><b>7</b>topo</div><div class="pr ae"><em>Nível 7: só estoque aéreo e placa do setor</em></div>`;
    niveis.forEach(({n,linha})=>{const ol=(n===3||n===4)?' olho':'';est+=`<div class="nl${ol}"><b>${n}</b><span>${NIV[n]}</span></div><div class="pr${ol}">`;
      linha.forEach(l=>{const W=l.sg.w;let usado=0;const its=l.its.map(x=>{const lw=x.it.w*Math.max(1,x.it.f);usado+=lw;return tile(x.it,x.k,Math.min(100,lw/W*100))}).join('');
        const sobra=W-usado;est+=`<div class="seg" style="flex:${l.sg.w}"><span class="rot">${esc(l.nv.r||l.sg.c)}</span><div class="its">${its}</div></div>`});
      est+='</div>'});
    est+='</div>';
    const lista=niveis.map(({n,linha})=>{const xs=itens.filter(x=>x.n===n);if(!xs.length)return'';const ol=(n===3||n===4)?' olho':'';const rots=[...new Set(linha.map(l=>l.nv.r).filter(Boolean))].join(' · ');
      return `<div class="ln${ol}"><h4>Nível ${n} · ${NIV[n]} <small>${esc(rots)}</small></h4><ol>${xs.map(x=>`<li data-k="${x.k}"><span class="nu a-${x.it.a}">${x.k}</span><span><b>${esc(x.it.n)}</b><small>${esc(x.it.m)} · ${ACAO[x.it.a][0]}${x.it.l?' · extra desta loja':''}</small></span><span class="q"><b>${x.it.f}</b> frente${x.it.f>1?'s':''}</span></li>`).join('')}</ol></div>`}).join('');
    const ped=itens.filter(x=>x.it.a!=='tem').length;
    p.innerHTML=`<div class="mod"><div style="display:grid;gap:12px;min-width:0">${cab}${miniMapa(cur)}<p class="sub">${esc(m.nota)}</p>
      <div class="setores">${b.map(sg=>`<span style="background:${COR[sg.c]};color:#fff">${esc(sg.c)}</span>`).join('')}<span>${itens.length} produtos</span>${ped?`<span style="background:var(--pedir);color:#fff">${ped} chegam no pedido</span>`:''}</div>
      <div class="movel"><div class="med"><span>← ${num(larguraSt(st),2)} m →</span><span>toque num produto para ver o nome</span></div>${est}</div>
      <div class="leg"><span><i class="dot d-tem"></i>Já tem</span><span><i class="dot d-pedir"></i>Pedido</span><span><i class="dot d-novo"></i>Novo</span></div></div>
      <div style="display:grid;gap:12px;min-width:0">${checks('Esvaziei e limpei as prateleiras','Arrumei igual ao desenho','Pus as etiquetas e tirei a foto')}<div class="lista">${lista}</div>${prox}</div></div>`;
    $$('.it,.ln li',p).forEach(el=>el.addEventListener('click',()=>{const x=itens.find(i=>i.k===+el.dataset.k);if(x)abre({it:x.it,n:x.n,rot:x.rot,setor:x.setor,si:cur})}));
  }
  $('#ant').onclick=()=>anda(-1);$('#seg').onclick=()=>anda(1);$('#ant2').onclick=()=>anda(-1);$('#seg2').onclick=()=>anda(1);
  if(ACHAR){const el=p.querySelector(`[data-s="${ACHAR}"]`);if(el){el.classList.add('achado-pisca');setTimeout(()=>el.scrollIntoView({block:'center',behavior:'smooth'}),180)}}
  [['c1','limpo'],['c2','montado'],['c3','foto']].forEach(([id,campo])=>$('#'+id).addEventListener('change',e=>{EST[key]=Object.assign({},EST[key],{[campo]:e.target.checked});salva();progresso();if(campo==='montado')desenha()}));
  progresso();
}
// ---------- folha de detalhe ----------
function abre(x){
  const it=x.it,a=ACAO[it.a]||ACAO.tem,ph=F[it.s]||F['g'+it.s],st=ST[x.si];
  const onde=x.setor==='Granel'?`${MV[st.mi].nome} · pote ${x.tubo}`:`${nomeSt(st)} · nível ${x.n} (${NIV[x.n]})`;
  const pr=it.pr&&it.pr[0]?`R$ ${num(it.pr[0],2)} a R$ ${num(it.pr[1],2)}`:'';
  $('#folha').hidden=false;
  $('#folha').innerHTML=`<div class="veu" id="veu"></div><div class="folha" role="dialog" aria-modal="true" aria-label="${esc(it.n)}">
    <div class="tp">${ph?`<img src="${ph}" alt="">`:`<span class="ph0" style="background:${corMarca(it.m)}"></span>`}<div><div class="mk">${esc(it.m)} · código ${it.s}</div><h3>${esc(it.n)}</h3></div></div>
    <div class="acao a-${it.a}">${a[0]}. ${a[1]}</div>
    <dl><dt>Onde</dt><dd>${esc(onde)}</dd><dt>Prateleira</dt><dd>${esc(x.rot||x.setor)}</dd><dt>Frentes</dt><dd>${it.f}</dd>
    ${it.e!=null?`<dt>Estoque 12/11</dt><dd>${num(it.e,it.e%1?2:0)}</dd>`:''}${it.p?`<dt>Pedido</dt><dd>${it.p}</dd>`:''}${pr?`<dt>Faixa de preço</dt><dd>${pr}</dd>`:''}</dl>
    <button class="fx" id="fx">Fechar</button></div>`;
  const fecha=()=>{$('#folha').hidden=true;$('#folha').innerHTML=''};$('#fx').onclick=fecha;$('#veu').onclick=fecha;
  document.addEventListener('keydown',function k(e){if(e.key==='Escape'){fecha();document.removeEventListener('keydown',k)}});$('#fx').focus();
}
// ---------- ajustes da análise de gôndolas ----------
function desenhaAj(){
  const A=G.ajustes||[];if($('#ajLista').dataset.ok)return;$('#ajLista').dataset.ok=1;
  const n=A.reduce((a,b)=>a+b.it.length,0),mods=A.filter(b=>b.mod).length;
  $('#ajNum').innerHTML=[[n,'apontamentos respondidos','#596D49'],[mods,'módulos revistos','#7C381F'],[2,'pontas novas: Essential e Vitafor','#CA942A']].map(([v,t,c])=>`<div style="--k:${c}"><b>${v}</b>${t}</div>`).join('');
  $('#ajLista').innerHTML=A.map((b,i)=>{const si=b.mod?ST.findIndex(st=>MV[st.mi].id===b.mod&&st.bi===b.bay):-1;
    return `<article class="ajc"><header><h3>${esc(b.t)}</h3>${si>=0?`<button class="ver" data-si="${si}"><svg class="ic"><use href="#i-olho"/></svg>Ver o módulo</button>`:''}</header>
      <ol>${b.it.map(([q,r])=>`<li><p class="q">${esc(q)}</p><p class="r"><svg class="ic"><use href="#i-check"/></svg><span>${esc(r)}</span></p></li>`).join('')}</ol></article>`}).join('');
  $$('#ajLista .ver').forEach(bt=>bt.addEventListener('click',()=>abreSt(+bt.dataset.si)));
}
// ---------- vitrines ----------
const V=G.vit||[];const ABR=['Jan','Fev','Mar','Abr','Mai','Jun','Jul','Ago','Set','Out','Nov','Dez'];
let vSel=0;try{const u=localStorage.getItem('pin-vit-mes');const i=V.findIndex(m=>m.k===u);vSel=i>=0?i:Math.max(0,V.findIndex(m=>m.agora))}catch(e){vSel=Math.max(0,V.findIndex(m=>m.agora))}
const baseAno=mm=>mm>=11?`${MESN[mm-1]} de 2025`:mm===10?'setembro e novembro (média)':`${MESN[mm-1]} de 2026`;
const MESN=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
const fotoV=it=>it.gr?F['g'+it.s]:F[it.s];
function tileV(it,k){const ph=fotoV(it);return `<button class="vp${it.gr?' gr':''}" data-k="${k}" aria-label="${k}. ${esc(it.n)}">${ph?`<img src="${ph}" alt="">`:`<span class="pk" style="background:${corMarca(it.m)}">${esc(it.m)}</span>`}<i class="nu">${k}</i>${it.pin?'':'<em>pedir</em>'}</button>`}
function degraus(s){const its=s.it.map((it,i)=>[it,s.k0+i+1]);const n=its.length;const t=n<=3?[[],[],its]:n<=5?[[],its.slice(0,2),its.slice(2)]:[its.slice(0,Math.round(n/3)),its.slice(Math.round(n/3),Math.round(2*n/3)),its.slice(Math.round(2*n/3))];
  return '<div class="degraus">'+t.filter(x=>x.length).map(x=>`<div class="dg">${x.map(([it,k])=>tileV(it,k)).join('')}</div>`).join('')+'</div>'}
function vidro(s,w,m){return `<div class="vid${m.mm===11?' preta':''}" style="flex:${w}"><div class="adesivo">${esc(s.promessa)}</div>${degraus(s)}<div class="vrot"><i>${s.n}</i><span><b>${esc(s.nome)}</b> · ${esc(s.onde)}</span></div></div>`}
function mapaV(){const P=G.planta,vs=G.obj.filter(o=>o.t==='vitrine').sort((a,b)=>a.y0-b.y0),ms=G.obj.find(o=>o.t==='mesames'),pt=G.obj.filter(o=>o.t==='ponta').sort((a,b)=>a.x0-b.x0)[0];
  const mk=[[vs[0],1],[vs[1],2],[ms,3],[pt,4]].filter(x=>x[0]);
  return `<svg viewBox="${P.x0} ${P.y0} ${P.x1-P.x0} ${P.y1-P.y0}" role="img" aria-label="Onde ficam os quatro espaços"><image href="${PLANTA}" x="${P.x0}" y="${P.y0}" width="${P.x1-P.x0}" height="${P.y1-P.y0}" preserveAspectRatio="none" opacity=".6"/>`+
    mk.map(([o,n])=>{const cx=(o.x0+o.x1)/2+(n<=2?.45:0),cy=(o.y0+o.y1)/2;return `<rect x="${o.x0}" y="${o.y0}" width="${o.x1-o.x0}" height="${o.y1-o.y0}" fill="#CA942A" fill-opacity=".55"/><circle cx="${cx}" cy="${cy}" r=".42" fill="#CA942A" stroke="#461D17" stroke-width=".06"/><text x="${cx}" y="${cy+.14}" text-anchor="middle" font-size=".42" font-weight="700" fill="#461D17">${n}</text>`}).join('')+'</svg>'}
function desenhaV(){
  if(!V.length){$('#mesv').innerHTML='<p class="sub">O calendário ainda não foi gerado.</p>';return}
  try{localStorage.setItem('pin-vit-mes',V[vSel].k)}catch(e){}
  $('#ano').innerHTML=V.map((m,i)=>`<button role="tab" aria-selected="${i===vSel}" style="--c:${m.cor}" class="${i===vSel?'on':''}" data-i="${i}">${m.agora?'<span class="ag">Próximo</span>':''}<b>${ABR[m.mm-1]} ${String(m.ano).slice(2)}</b><small>${esc(m.curto)}</small></button>`).join('');
  $$('#ano button').forEach(b=>b.addEventListener('click',()=>{vSel=+b.dataset.i;desenhaV()}));
  const m=V[vSel];let k=0;const S={};m.sp.forEach((s,i)=>{S[s.id]=Object.assign({},s,{k0:k,n:i+1});k+=s.it.length});
  const est=EST['v:'+m.k]||{};const tot=k,ped=m.sp.reduce((a,s)=>a+s.it.filter(x=>!x.pin).length,0);
  const lista=Object.values(S).map(s=>`<div class="ln"><h4><span class="nu" style="background:var(--gold);color:#2B1A14;width:22px;height:22px;border-radius:50%;display:inline-grid;place-items:center">${s.n}</span>${esc(s.nome)} <small>${esc(s.tema)}</small></h4><ol>${s.it.map((it,i)=>{const ph=fotoV(it);return `<li data-k="${s.k0+i+1}"><span class="nu" style="background:#461D17">${s.k0+i+1}</span><span><b>${esc(it.n)}</b><small>${esc(it.m)}${it.pin&&it.onde?' · '+esc(it.onde):''}</small></span><span class="q"><span class="tag${it.pin?'':' pd'}">${it.pin?'Tem na loja':'Pedir à rede'}</span></span></li>`}).join('')}</ol></div>`).join('');
  const prat=its=>{const n=its.length,a=Math.ceil(n/3),b=Math.ceil((n-a)/2);return [its.slice(0,a),its.slice(a,a+b),its.slice(a+b)].filter(x=>x.length).map(x=>`<div class="prat">${x.map(([it,kk])=>tileV(it,kk)).join('')}</div>`).join('')};
  const p=m.peso;
  $('#mesv').innerHTML=`
  <div class="vt-cab" style="--c:${m.cor}"><span class="eb">${m.mes} de ${m.ano}${m.agora?' · o próximo mês':''}</span><h3>${esc(m.tema)}</h3>
    <div class="vt-dts">${m.dt.map(x=>`<span><b>${x.d}</b> ${esc(x.n)}<em>${esc(x.nv)}</em></span>`).join('')||'<span>Sem data da rede no mês</span>'}</div>
    <div class="cron">${m.cron.map(([t,d])=>`<div><b>${d}</b><span>${esc(t)}</span></div>`).join('')}</div></div>
  <div class="fach" style="--c:${m.cor};--vbg:${m.mm===11?'#211A17':`color-mix(in srgb, ${m.cor} 12%, #FBF8F3)`}"><div class="letreiro">DIVINA TERRA</div>
    <div class="vidros">${vidro(S.ve,1.8,m)}${vidro(S.vd,2.3,m)}<div class="porta">Entrada</div></div><div class="calcada"></div></div>
  <div class="vt-g">
    <div class="cartao2" style="--c:${m.cor}"><div class="tt"><i>3</i><span><b>${esc(S.mesa.nome)}</b><small>${esc(S.mesa.onde)}</small></span></div><h4>${esc(S.mesa.tema)}</h4>
      <div class="mesa-il"><div class="prods">${S.mesa.it.map((it,i)=>tileV(it,S.mesa.k0+i+1)).join('')}</div><div class="tampo"></div><div class="pes"><i></i><i></i></div></div><p class="sub" style="font-size:14px">Placa da mesa: ${esc(S.mesa.promessa)}</p></div>
    <div class="cartao2" style="--c:${m.cor}"><div class="tt"><i>4</i><span><b>${esc(S.ponta.nome)}</b><small>${esc(S.ponta.onde)}</small></span></div><h4>${esc(S.ponta.tema)}</h4>
      <div class="ponta-il"><div class="testeira">${esc(S.ponta.promessa)}</div>${prat(S.ponta.it.map((it,i)=>[it,S.ponta.k0+i+1]))}</div></div>
    <div class="cartao2"><div class="tt"><span><b>Onde fica cada espaço</b><small>1 e 2 vitrines, 3 mesa do mês, 4 ponta da entrada</small></span></div><div class="mini2">${mapaV()}</div>
      <div class="setores"><span>${tot} produtos no mês</span>${ped?`<span style="background:var(--pedir);color:#fff">${ped} pedir à rede até ${m.cron[0][1]}</span>`:''}</div>
      ${m.nota?`<p class="nota" style="font-size:13.5px">${esc(m.nota)}</p>`:''}</div>
  </div>
  <div class="vt-g2"><div class="lista">${lista}</div>
    <div style="display:grid;gap:12px">
      <div class="chk"><b>Checklist do mês</b>${[['mat','Material e produtos chegaram'],['vit','Vitrines montadas, com foto no grupo'],['mes','Mesa e ponta montadas'],['des','Desmontado no dia certo']].map(([id,t])=>`<label><input type="checkbox" data-c="${id}" ${est[id]?'checked':''}> ${t}</label>`).join('')}</div>
      <div class="cartao2"><b>Na estratégia deste mês</b><div class="peso" title="Peso do trade no mês, proposta">${[['Cuidar',p[0],'#7C381F'],['Abastecer',p[1],'#596D49'],['Celebrar',p[2],'#CA942A']].map(([n,v,c])=>`<span style="flex:${v};background:${c}">${v>=30?n+' ':''}${v>=12?v+'%':''}</span>`).join('')}</div>
        <div class="est3"><div style="--k:#7C381F"><b>Cuidar</b>${esc(m.C)}</div><div style="--k:#596D49"><b>Abastecer</b>${esc(m.A)}</div><div style="--k:#AC834C"><b>Celebrar</b>${esc(m.E)}</div></div>
        <p class="nota">Produtos escolhidos pela venda de Pinheiros no mesmo mês do ano passado e pela média da loja; o que a loja não tem vem da venda por loja da rede. Suplemento sem promessa de saúde; datas de conscientização são conteúdo, sem produto.</p></div>
    </div></div>`;
  const todos=[];m.sp.forEach(s=>s.it.forEach(it=>todos.push([it,S[s.id]])));
  $$('#mesv .vp,#mesv .ln li').forEach(el=>el.addEventListener('click',()=>{const x=todos[+el.dataset.k-1];if(x)abreV(x[0],x[1],m)}));
  $$('#mesv .chk input').forEach(c=>c.addEventListener('change',e=>{EST['v:'+m.k]=Object.assign({},EST['v:'+m.k],{[c.dataset.c]:e.target.checked});salva()}));
  const on=$('#ano button.on');if(on)on.scrollIntoView({inline:'center',block:'nearest'});
}
function abreV(it,s,m){
  const ph=fotoV(it);
  $('#folha').hidden=false;
  $('#folha').innerHTML=`<div class="veu" id="veu"></div><div class="folha" role="dialog" aria-modal="true" aria-label="${esc(it.n)}">
    <div class="tp">${ph?`<img src="${ph}" alt="">`:`<span class="ph0" style="background:${corMarca(it.m)}"></span>`}<div><div class="mk">${esc(it.m)} · código ${it.s}</div><h3>${esc(it.n)}</h3></div></div>
    <div class="acao ${it.pin?'a-tem':'a-pedir'}">${it.pin?`Tem na loja. Pegue ${it.gr?'no granel':'na gôndola'}${it.onde&&!it.gr?': '+esc(it.onde):''}.`:`Pinheiros não tem. Pedir à rede até ${m.cron[0][1]}.`}</div>
    <dl><dt>Onde vai</dt><dd>${esc(s.nome)} · ${esc(s.tema)}</dd><dt>Mês</dt><dd>${m.mes} de ${m.ano}</dd>
    ${it.vm?`<dt>Em Pinheiros</dt><dd>R$ ${num(it.vm)} vendidos em ${baseAno(m.mm)}</dd>`:''}${it.v11?`<dt>Em 11 meses</dt><dd>R$ ${num(it.v11)} em Pinheiros</dd>`:''}${!it.pin&&it.vr?`<dt>Na rede</dt><dd>R$ ${num(it.vr)} por loja no mês</dd>`:''}</dl>
    <button class="fx" id="fx">Fechar</button></div>`;
  const fecha=()=>{$('#folha').hidden=true;$('#folha').innerHTML=''};$('#fx').onclick=fecha;$('#veu').onclick=fecha;$('#fx').focus();
}
// ---------- tirar ----------
function grupos(lista,alvo,tipo){
  const por={};lista.forEach((x,i)=>{(por[x.st]=por[x.st]||[]).push(Object.assign({i},x))});
  $(alvo).innerHTML=Object.keys(por).sort().map(st=>{const xs=por[st];const feitos=xs.filter(x=>EST['t:'+tipo+':'+x.i]).length;
    return `<details class="grp"><summary>${esc(st)}<small>${feitos} de ${xs.length}</small></summary><ul class="tl">${xs.map(x=>`<li class="${EST['t:'+tipo+':'+x.i]?'x':''}"><input type="checkbox" data-t="${tipo}" data-i="${x.i}" ${EST['t:'+tipo+':'+x.i]?'checked':''} aria-label="Tirei ${esc(x.n)}"><span><b>${esc(x.n)}</b><small>${esc(x.m)}</small></span><span class="q">${x.e!=null?num(x.e,x.e%1?2:0)+' un.':''}</span></li>`).join('')}</ul></details>`}).join('');
  $$('input',$(alvo)).forEach(c=>c.addEventListener('change',e=>{const k='t:'+c.dataset.t+':'+c.dataset.i;EST[k]=e.target.checked;salva();c.closest('li').classList.toggle('x',e.target.checked);
    const d=c.closest('details'),cb=$$('input',d);d.querySelector('small').textContent=`${cb.filter(i=>i.checked).length} de ${cb.length}`}));
}
$('#nTirar').textContent=num(G.tirar.length);$('#nGuardar').textContent=num(G.guardar.length);
grupos(G.tirar,'#lTirar','p');grupos(G.guardar,'#lGuardar','g');
// ---------- pedido ----------
(function(){const por={};G.pedido.forEach(x=>{(por[x.m||'Sem marca']=por[x.m||'Sem marca']||[]).push(x)});
  const ord=Object.keys(por).sort((a,b)=>por[b].length-por[a].length);const pri=t=>G.pedido.filter(x=>x.pri===t).length;
  $('#pedNum').innerHTML=[[pri('Repor já'),'repor já: vende bem e acabou','#461D17'],[pri('Núcleo a incorporar'),'núcleo da rede','#7C381F'],[pri('Novo da rede'),'novos da rede para completar a prateleira','#9A4A2A'],[pri('Completar o planograma'),'para completar o planograma','#CA942A']].map(([v,t,c])=>`<div style="--k:${c}"><b>${v}</b>${t}</div>`).join('');
  $('#lPedido').innerHTML=ord.map(m=>`<details class="grp"><summary>${esc(m)}<small>${por[m].length} produtos</small></summary><ul class="tl">${por[m].map(x=>`<li><span class="dot ${x.pri==='Repor já'?'d-tirar':x.pri==='Núcleo a incorporar'?'d-novo':'d-pedir'}"></span><span><b>${esc(x.n)}</b><small>${esc(x.pri)} · ${esc(x.lg)}</small></span><span class="q">${x.q} ${esc(x.un)}</span></li>`).join('')}</ul></details>`).join('');
})();
// ---------- números ----------
const R_=G.resumo;
$('#numeros').innerHTML=[[ST.length,'módulos para montar','#7C381F'],[R_.plano,'produtos no planograma','#596D49'],[R_.pedir,'chegam no pedido','#CA942A'],[R_.tirar,'saem da gôndola','#461D17']].map(([v,t,c])=>`<div style="--k:${c}"><b>${num(v)}</b>${t}</div>`).join('');
// ---------- achar produto: móvel, nível, posição e o desenho marcando o lugar ----------
let ACHAR=null;
const norm=t=>String(t).normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
const LOC=[];ST.forEach((st,si)=>{const m=MV[st.mi];
  if(st.gr){m.tubos.forEach((t,k)=>LOC.push({si,gr:true,tubo:m.k0+k+1,pos:k+1,ntubos:m.tubos.length,it:{s:t.s,n:t.n,m:'A granel',a:t.e>0?'tem':'pedir',f:1}}));return}
  const b=m.bays[st.bi];const W=b.reduce((a,sg)=>a+sg.w,0);
  [1,2,3,4,5,6].forEach(n=>{let x0=0,ordem=0;b.forEach(sg=>{const nv=sg.nv.find(v=>v.n===n);let xx=x0;
    (nv?nv.it:[]).forEach(it=>{const lw=it.w*Math.max(1,it.f);ordem++;LOC.push({si,n,it,setor:sg.c,rot:nv.r,x:xx/W,wx:lw/W,ordem,niv:m.niv});xx+=lw});x0+=sg.w})})});
const TXT=LOC.map(l=>norm(`${l.it.n} ${l.it.m} ${l.it.s} ${l.setor||'granel'} ${l.rot||''}`));
const TIRAR=[...(G.tirar||[]).map(x=>Object.assign({tipo:'p'},x)),...(G.guardar||[]).map(x=>Object.assign({tipo:'g'},x))];
const ordinal=k=>`${k}º`;
function mest(l){ // estante em miniatura: a prateleira do produto em amarelo e o lugar dele marcado
  const rows=[];if(l.niv===7)rows.push('<div><em>7</em></div>');
  for(let n=1;n<=6;n++)rows.push(`<div class="${n===l.n?'alvo':''}"><em>${n}</em>${n===l.n?`<i style="left:${(l.x*100).toFixed(1)}%;width:${Math.max(5,l.wx*100).toFixed(1)}%"></i>`:''}</div>`);
  return `<div class="mest" aria-hidden="true">${rows.join('')}</div>`}
function cartaoAchado(s,ls){
  const it=ls[0].it,ph=F[it.s]||F['g'+it.s],a=ACAO[it.a]||ACAO.tem,cor=it.a==='tem'?'var(--tem)':it.a==='novo'?'var(--novo)':'var(--pedir)';
  const lugares=ls.map(l=>{const st=ST[l.si];
    if(l.gr)return `<div class="lugar"><div class="onde"><b>${esc(MV[st.mi].nome)}</b><span class="nvl">Pote ${l.tubo} · ${ordinal(l.pos)} da esquerda</span><span>Granel, na parede do lado direito de quem entra</span></div>${miniMapa(l.si)}<div></div>
      <button class="ver2" data-si="${l.si}" data-s="${s}"><svg class="ic"><use href="#i-olho"/></svg>Ver no granel</button></div>`;
    const ponta=MV[st.mi].grupo==='ponta';
    return `<div class="lugar"><div class="onde"><b>${esc(nomeSt(st))}</b><span class="nvl">Nível ${l.n} (${NIV[l.n].toLowerCase()}) · ${ordinal(l.ordem)} produto da esquerda</span>
      <span>${esc(l.rot||l.setor)}${l.it.f>1?` · ${l.it.f} frentes`:' · 1 frente'}${ponta?' · segundo ponto da marca':''}</span></div>${miniMapa(l.si)}${mest(l)}
      <button class="ver2" data-si="${l.si}" data-s="${s}"><svg class="ic"><use href="#i-olho"/></svg>Ver na gôndola</button></div>`}).join('');
  return `<article class="achado"><div class="ah">${ph?`<img src="${ph}" alt="">`:`<span class="ph0" style="background:${corMarca(it.m)}"></span>`}
    <div><small>${esc(it.m)} · código ${it.s}</small><b>${esc(it.n)}</b><span class="tg" style="background:${cor}">${a[0]}</span></div></div>${lugares}</article>`}
function busca(qbruto,alvo,limite){
  const el=$(alvo);const q=norm(qbruto.trim());if(q.length<2){el.innerHTML='';return}
  const pal=q.split(/\s+/).filter(Boolean);const por=new Map();
  LOC.forEach((l,i)=>{if(pal.every(w=>TXT[i].includes(w))){const k=String(l.it.s);if(!por.has(k))por.set(k,[]);por.get(k).push(l)}});
  let grupos=[...por.entries()].sort((a,b)=>{const na=norm(a[1][0].it.n),nb=norm(b[1][0].it.n);return (na.startsWith(pal[0])?0:1)-(nb.startsWith(pal[0])?0:1)||na.localeCompare(nb)});
  const tot=grupos.length;grupos=grupos.slice(0,limite);
  const fora=TIRAR.filter(x=>pal.every(w=>norm(`${x.n} ${x.m} ${x.s||''}`).includes(w))).slice(0,6);
  let h=grupos.map(([s,ls])=>cartaoAchado(s,ls)).join('');
  if(tot>limite)h+=`<p class="sub">Mais ${tot-limite} produtos. Digite mais uma palavra para achar.</p>`;
  if(fora.length)h+=`<div class="fora-pl"><b>${grupos.length?'Também na loja, fora do desenho:':'Não está no planograma.'}</b> ${fora.map(x=>`${esc(x.n)} (${x.tipo==='p'?'parado: vai para a mesa de oferta ou transferência':'guardar no estoque'})`).join('; ')}.</div>`;
  if(!h)h='<p class="sub">Nenhum produto com esse nome. Tente só a marca ou uma palavra do nome.</p>';
  el.innerHTML=`<div class="achados">${h}</div>`;
  $$('.ver2',el).forEach(b=>b.addEventListener('click',()=>{ACHAR=b.dataset.s;abreSt(+b.dataset.si);setTimeout(()=>{ACHAR=null},4000)}));
}
$('#q').addEventListener('input',e=>busca(e.target.value,'#res',30));
$('#q0').addEventListener('input',e=>busca(e.target.value,'#res0',6));
desenhaPlanta();mostra(location.hash.slice(1)||'loja');progresso();
})();
</script>'''

doc = (PAGINA.replace('__FONTE__', fonte).replace('__PLANTA__', planta).replace('__LOGO__', LOGO).replace('__LAB__', LAB).replace('__SPRITE__', SPRITE).replace('__HEROI__', HEROI)
       .replace('__DADOS__', json.dumps(G, ensure_ascii=False).replace('</', '<\\/')).replace('__FOTOS__', json.dumps({str(k): v for k, v in fotos.items()})))
if PUBLICO:
    out = R / 'pinheiros.html'
    out.write_text('<!doctype html>\n<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="robots" content="noindex">\n'
                   + doc.replace('</style>', 'body{min-height:100vh}</style>', 1).replace('<header class="topo">', '</head><body>\n<header class="topo">', 1) + '\n</body></html>\n')
else:
    out = R / 'kit/pinheiros-guia.html'; out.write_text(doc)
bad = [t for t in ('—', '–') if t in PAGINA]
print(out, round(len(doc.encode()) / 1e6, 2), 'MB;', len(fotos), 'fotos; planta', im.size, ';', 'TRAVESSAO' if bad else 'sem travessão')
