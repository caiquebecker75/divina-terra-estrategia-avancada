# Divina Terra · Estratégia de trade marketing

Material da 75 LAB, em dois níveis:

- Apresentação executiva, 19 telas, para conduzir a reunião: https://projetos.75lab.com.br/divina-terra-estrategia-avancada/
- Book de 50 telas, com estudos, métodos e planogramas, para consulta: https://projetos.75lab.com.br/divina-terra-estrategia-avancada/book.html
- Manual da estratégia: https://projetos.75lab.com.br/divina-terra-estrategia-avancada/manual.html

Apresentação: editar `fonte/exec/` e rodar `python3 fonte/exec_build.py`, sempre depois do book.
Book: editar `src/` e rodar `python3 fonte/build.py`. `book.html` e `assets/deck.*` são gerados. `fonte/book_cortes.py` lista as telas que ficam fora do book. `fonte/ajustar.mjs` recalcula o tamanho de cada tela; `fonte/revisar.mjs` procura texto cortado.
PDF: `PAGINA=book.html CAPA=pdf-capa-book.html LINK=<link> node fonte/gerar-pdf.mjs <base> divina-terra-book.pdf`, e `PAGINA=index.html node fonte/gerar-pdf.mjs <base> divina-terra-apresentacao.pdf`.
Bases do cliente, análise e kit em planilha ficam fora do Git. Tecla N mostra o roteiro de fala; tecla M abre o sumário.

## Versões

Cada entrega fica congelada em `versoes/vN/`, com selo de versão nas páginas, e a lista fica em
https://projetos.75lab.com.br/divina-terra-estrategia-avancada/versoes/ . A raiz do site é sempre a versão atual.

Ao entregar uma versão nova:

1. Publicar a versão nova na raiz, como de costume.
2. Antes de começar a seguinte, congelar a que foi entregue: `python3 fonte/congelar.py N DD/MM/AAAA [commit]`.
3. Atualizar `fonte/versoes.json` (data, pasta e o que mudou) e rodar `python3 fonte/versoes.py`.

Uma versão congelada não se altera. Os arquivos repetidos entre versões não aumentam o repositório, porque o git guarda uma cópia só.

## v2 (16/11/2026): ordem para gerar a partir da devolutiva

1. `python3 fonte/classificar.py`: setor e prateleira de cada SKU pela árvore de 16 setores da rede (`drive/setores-categorias-dt.html`), com `analise/ajustes_manuais.csv` (revisão item a item) por cima.
2. `python3 fonte/base_v2.py`: grava `analise/vendas5.pkl`, a base que todos os geradores leem.
3. `python3 fonte/cat_base.py` e `python3 fonte/abrangencia.py`: base por setor e papel de cada produto (essencial, complementar, regional, cauda).
4. `python3 fonte/planogramas.py` e, em Python, `planogramas.tudo12()`: planogramas P, M, G e os 12 tipos.
5. `python3 fonte/build.py`, `python3 fonte/exec_build.py`, `python3 fonte/manual.py` e os PDFs.
6. Planilhas para a rede, fora do Git (têm venda): `fonte/planilha_classificacao.py` e `fonte/execucao.py`, em `kit/`.

## Versão 3 (19/11/2026): 74 lojas
Belém Plaza, Holambra e São José dos Campos vendem pelo sistema Sysmo e chegaram em 19/11/2026 (jan a dez de 2025, arquivo no HD em `Downloads/divina-terra/sysmo`). `python3 fonte/sysmo.py` classifica os produtos delas (88% do valor pelo código do cadastro da rede, o resto pelas regras da classificação v2) e grava `analise/sysmo3.pkl`.
Elas entram só nos números da rede (faturamento, motor, regiões, simulação, prova do Gourmet): R$ 87,5 mi por ano em 74 lojas. Produtos, núcleo e planogramas seguem as 71 lojas do relatório principal, porque o período é outro (2025) e lançamentos de 2026 sairiam do núcleo só por isso. Os números da rede estão escritos nos textos de `src/`, `fonte/exec/telas.html` e `fonte/diretoria/novas.html` e nas constantes do simulador (`src/deck.js` e `fonte/diretoria/dir.js`).

## Versão 4 (23/11/2026): resposta completa à devolutiva
`python3 fonte/devolutiva.py` gera `devolutiva.html`: os 32 pontos e as 29 páginas citadas na devolutiva (documento de 13/11/2026), com o que foi feito, em que versão, onde ver e o que depende da Divina Terra. Rodar depois de `build.py` (os links apontam para as telas do book pelo título).
Nesta versão: regra de higiene e cosmético em `fonte/classificar.py` (Alva, Musa, Guday e outros fora dos setores de alimento), ação "reduz" e lojas do Sysmo com metragem (Belém Plaza e Holambra) em `fonte/execucao.py`, e no manual os critérios para manter, reduzir, tirar e incluir, a profundidade do sortimento (`prof_tab`) e as lojas de referência.

## Pinheiros: revisão do mix e planograma da loja (23/11/2026)
`python3 fonte/pinheiros.py` cruza o estoque de 12/11/2026 (HD, `Downloads/divina-terra/pinheiros`) com a venda da loja e a classificação v2, e monta o planograma de Pinheiros com o motor do book: módulos pela venda da própria loja no tamanho G, rebalanceados pela ocupação, e prateleira que sobra preenchida com o que a loja vende. Saídas fora do Git (têm estoque e venda): `kit/pinheiros-revisao-mix.xlsx`, `kit/pinheiros-planograma.html` e o PDF.

## Visão estratégica para a diretoria (16/11/2026)

`diretoria.html` e `divina-terra-diretoria.pdf`: 21 slides interativos para a diretoria, na ordem da reunião de alinhamento de 16/11/2026 (abre pelo motor e pelas regiões; Pinheiros é o piloto assistido do planograma e o Gourmet tem piloto em Alphaville; tela nova "Quanto vale cada espaço" para negociar com as marcas; saíram Vila Madalena, o comparativo do piloto e o quem faz o quê) (fio da história no topo, abas, filtros, simulador; `fonte/diretoria/dir.js`), a partir do deck que o time da rede montou com telas do book. Slides próprios em `fonte/diretoria/novas.html` e `fonte/diretoria/dir.css` (ponto em que estamos, curva de valor, cinco razões, experiência na loja, mini trade book, calendário promocional); os demais vêm de `fonte/exec/telas.html`. Gerar com `python3 fonte/diretoria_build.py`, depois de `exec_build.py`.

`time.html` e `divina-terra-time.pdf`: 29 telas para o encontro com todos os colaboradores da Divina Terra (1 hora: 5 partes de 7 a 15 minutos e 10 de perguntas). Compila o caminho, a estratégia, a mudança na loja, o que já foi entregue (com o antes e o depois da montagem de Pinheiros em 30/11, fotos do Google Fotos salvas no HD em Downloads/divina-terra/pinheiros/montagem-30-11 e recortadas por `fonte/time/imagens.py`, e 4 telas de antes e depois da prateleira: a visita de 14/10 contra as fotos da loja depois da montagem, salvas no HD em Downloads/divina-terra/pinheiros/depois-montagem) e o que vem agora, com linhas que ligam os elementos (`data-ligas`, em `fonte/time/time.js`) e notas de fala na tecla N. Telas em `fonte/time/telas.html` e `fonte/time/time.css`; imagens com `fonte/time/capturas.mjs` e `fonte/time/imagens.py`. Gerar com `python3 fonte/time_build.py`; PDF com `PAGINA=time.html CAPA=pdf-capa-time.html node fonte/gerar-pdf.mjs <base> divina-terra-time.pdf`.
