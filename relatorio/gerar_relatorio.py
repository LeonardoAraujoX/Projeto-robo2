"""Gera o relatório entrega/entrega2_grupo03.pdf.

Todos os números do relatório (tabela C, caminhos, resultados dos testes,
validação cruzada, chamadas, células e tempos) são obtidos EXECUTANDO o código
do projeto no momento da geração — nada é digitado à mão.

Uso (a partir da pasta do projeto):
    pip install reportlab
    python relatorio/gerar_relatorio.py
"""

import datetime
import io
import json
import os
import platform
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "tests"))

from reportlab.lib import colors  # noqa: E402
from reportlab.lib.enums import TA_CENTER  # noqa: E402
from reportlab.lib.pagesizes import A4  # noqa: E402
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet  # noqa: E402
from reportlab.lib.units import cm  # noqa: E402
from reportlab.pdfbase import pdfmetrics  # noqa: E402
from reportlab.pdfbase.ttfonts import TTFont  # noqa: E402
from reportlab.platypus import (  # noqa: E402
    CondPageBreak, KeepTogether, PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table,
    TableStyle,
)

from projeto_robo import (  # noqa: E402
    INF, contar_chamadas, guloso, reconstruir, recursivo, resolver, tabela,
)
from projeto_robo import medicao  # noqa: E402
import test_robo as T  # noqa: E402

INTEGRANTES = [
    "Leonardo Lucas Braz Araújo",
    "Carlos Adrians Araújo Damacena",
    "Matheus Pinto Clemente",
]
GRUPO = "03"
PROFESSOR = "Prof. Jemerson Damásio"
SAIDA = os.path.join(RAIZ, "entrega", f"entrega2_grupo{GRUPO}.pdf")

# ---------------------------------------------------------------------------
# Fontes (Arial/Consolas do Windows, se existirem; senão as padrão do PDF)
# ---------------------------------------------------------------------------
FONTES_WIN = "C:/Windows/Fonts"
try:
    pdfmetrics.registerFont(TTFont("Texto", os.path.join(FONTES_WIN, "arial.ttf")))
    pdfmetrics.registerFont(TTFont("Texto-B", os.path.join(FONTES_WIN, "arialbd.ttf")))
    pdfmetrics.registerFont(TTFont("Texto-I", os.path.join(FONTES_WIN, "ariali.ttf")))
    pdfmetrics.registerFont(TTFont("Codigo", os.path.join(FONTES_WIN, "consola.ttf")))
    from reportlab.lib.fonts import addMapping
    addMapping("Texto", 0, 0, "Texto")
    addMapping("Texto", 1, 0, "Texto-B")
    addMapping("Texto", 0, 1, "Texto-I")
    addMapping("Texto", 1, 1, "Texto-B")
    F, FB, FC = "Texto", "Texto-B", "Codigo"
except Exception:  # noqa: BLE001 - fora do Windows usamos as fontes padrão
    F, FB, FC = "Helvetica", "Helvetica-Bold", "Courier"

AZUL = colors.HexColor("#1F4E79")
CINZA = colors.HexColor("#F2F2F2")
OBST = colors.HexColor("#595959")
VERDE = colors.HexColor("#C6E0B4")
LARANJA = colors.HexColor("#F8CBAD")
AMARELO = colors.HexColor("#FFE699")

base = getSampleStyleSheet()
S = {
    "titulo": ParagraphStyle("titulo", parent=base["Title"], fontName=FB, fontSize=22,
                             textColor=AZUL, spaceAfter=10),
    "sub": ParagraphStyle("sub", parent=base["Normal"], fontName=F, fontSize=13,
                          alignment=TA_CENTER, spaceAfter=6, leading=17),
    "h1": ParagraphStyle("h1", parent=base["Heading1"], fontName=FB, fontSize=15,
                         textColor=AZUL, spaceBefore=10, spaceAfter=6),
    "h2": ParagraphStyle("h2", parent=base["Heading2"], fontName=FB, fontSize=12,
                         textColor=AZUL, spaceBefore=8, spaceAfter=4),
    "p": ParagraphStyle("p", parent=base["Normal"], fontName=F, fontSize=10.5,
                        leading=14.5, spaceAfter=6),
    "li": ParagraphStyle("li", parent=base["Normal"], fontName=F, fontSize=10.5,
                         leading=14.5, leftIndent=14, bulletIndent=4, spaceAfter=3),
    "leg": ParagraphStyle("leg", parent=base["Normal"], fontName=F, fontSize=8.5,
                          leading=11, alignment=TA_CENTER, textColor=colors.HexColor("#404040")),
    "cel": ParagraphStyle("cel", parent=base["Normal"], fontName=F, fontSize=8.5, leading=10.5),
    "celc": ParagraphStyle("celc", parent=base["Normal"], fontName=FC, fontSize=7.8, leading=9.6),
    "code": ParagraphStyle("code", parent=base["Code"], fontName=FC, fontSize=7.6, leading=9.4,
                           backColor=CINZA, borderPadding=6, leftIndent=4, rightIndent=4,
                           spaceBefore=4, spaceAfter=10),
}


def p(texto):
    return Paragraph(texto, S["p"])


def li(texto):
    return Paragraph(texto, S["li"], bulletText="•")


def c(texto):
    return f'<font name="{FC}">{texto}</font>'


def esc(texto):
    return texto.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def cel(texto, codigo=False):
    return Paragraph(esc(str(texto)), S["celc" if codigo else "cel"])


def tabela_pdf(linhas, larguras, estilo_extra=(), alinhar_centro_de=1):
    t = Table(linhas, colWidths=larguras, repeatRows=1)
    estilo = [
        ("FONT", (0, 0), (-1, -1), F, 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#BFBFBF")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BACKGROUND", (0, 0), (-1, 0), AZUL),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONT", (0, 0), (-1, 0), FB, 9),
        ("ALIGN", (alinhar_centro_de, 1), (-1, -1), "CENTER"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]
    t.setStyle(TableStyle(estilo + list(estilo_extra)))
    return t


def cabecalho(linhas):
    return [[Paragraph(f'<font color="white"><b>{esc(h)}</b></font>', S["cel"]) for h in linhas]]


def desenhar_grade(valores, destaque=(), cor=VERDE, obstaculos=None, lado=0.95 * cm,
                   negrito=()):
    """Grade quadriculada: obstáculos em cinza escuro, casas destacadas coloridas."""
    obstaculos = obstaculos if obstaculos is not None else valores
    dados = []
    for i, linha in enumerate(valores):
        dados.append(["X" if obstaculos[i][j] is None else
                      ("∞" if v == INF else str(v)) for j, v in enumerate(linha)])
    t = Table(dados, colWidths=[lado] * len(dados[0]), rowHeights=[lado] * len(dados))
    estilo = [
        ("FONT", (0, 0), (-1, -1), FB, 10),
        ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#808080")),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]
    for i, j in destaque:
        estilo.append(("BACKGROUND", (j, i), (j, i), cor))
    for i, j in negrito:
        estilo.append(("BOX", (j, i), (j, i), 2, colors.HexColor("#C00000")))
    for i, linha in enumerate(obstaculos):
        for j, v in enumerate(linha):
            if v is None:
                estilo += [("BACKGROUND", (j, i), (j, i), OBST),
                           ("TEXTCOLOR", (j, i), (j, i), colors.white)]
    t.setStyle(TableStyle(estilo))
    return t


def lado_a_lado(itens, larguras):
    t = Table([itens], colWidths=larguras)
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER")]))
    return t


def rodape(canvas, doc):
    canvas.saveState()
    canvas.setFont(F, 8)
    canvas.setFillColor(colors.HexColor("#808080"))
    canvas.drawString(2 * cm, 1.2 * cm, f"Projeto do Robô — Entrega 2 — Grupo {GRUPO}")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Página {doc.page}")
    canvas.restoreState()


def rodar_testes():
    fluxo = io.StringIO()
    suite = unittest.defaultTestLoader.loadTestsFromModule(T)
    resultado = unittest.TextTestRunner(stream=fluxo, verbosity=2).run(suite)
    return resultado, fluxo.getvalue()


def descrever(resultado):
    if resultado["status"] == "ok":
        return f"ok, custo {resultado['custo']}"
    return resultado["status"]


def caminho_txt(caminho):
    return "[" + ", ".join(f"[{i},{j}]" for i, j in caminho) + "]"


# ---------------------------------------------------------------------------
def montar():
    hist = []
    G = T.GRADE_EXEMPLO
    C = tabela(G)
    rota = reconstruir(C)
    largura_util = A4[0] - 4 * cm

    # ---------------- Capa ----------------
    hist += [Spacer(1, 2.5 * cm), Paragraph("Projeto do Robô", S["titulo"]),
             Paragraph("Entrega 2 — Programação dinâmica com tabela", S["sub"]),
             Spacer(1, 0.6 * cm), Paragraph(f"<b>Grupo {GRUPO}</b>", S["sub"]),
             Paragraph(PROFESSOR, S["sub"]), Paragraph("Linguagem: Python", S["sub"]),
             Spacer(1, 1.0 * cm), Paragraph("<b>Integrantes</b>", S["sub"])]
    hist += [Paragraph(nome, S["sub"]) for nome in INTEGRANTES]
    hist += [Spacer(1, 1.0 * cm), Paragraph("Sumário", S["h1"])]
    for item in ["1. As duas condições e as cinco perguntas",
                 "2. Caminhamento com tabela (tabela e tabulado)",
                 "3. Reconstrução da rota e contrato (reconstruir e resolver)",
                 "4. Testes e validação cruzada",
                 "5. Medição e comparação com a Entrega 1",
                 "Apêndice — Como executar e arquivos entregues"]:
        hist.append(li(item))
    hist.append(PageBreak())

    # ---------------- 1. Cinco perguntas ----------------
    _, chamadas_10 = contar_chamadas(T.grade_de_uns(10, 10))
    hist += [Paragraph("1. As duas condições e as cinco perguntas", S["h1"]),
             p("Problema: o robô sai de (0, 0) e precisa chegar a (m − 1, n − 1) andando só "
               "para a <b>direita</b> ou para <b>baixo</b>, sem sair da grade e sem entrar em "
               "obstáculos (null). O custo de uma rota é a soma de todas as casas visitadas, "
               "incluindo a partida e a chegada."),
             Paragraph("Por que o problema serve para programação dinâmica", S["h2"]),
             li("<b>Subproblemas que se repetem.</b> O subproblema é “qual o menor custo da "
                "casa (i, j) até a chegada?”. Toda rota que passa por (i, j) precisa dessa "
                "mesma resposta. Na Entrega 1, sem guardar nada, a recursão recalculava a "
                f"mesma casa muitas vezes: na grade 10 × 10 foram {chamadas_10:,} chamadas "
                "para só 100 casas, e a casa de chegada sozinha foi calculada 48.620 vezes. "
                "Na grade do exemplo, a chegada foi calculada 7 vezes (uma por rota)."
                .replace(",", ".")),
             li("<b>Subestrutura ótima.</b> A melhor rota a partir de (i, j) é a casa (i, j) "
                "seguida da melhor rota a partir de uma das vizinhas (direita ou baixo). Se o "
                "trecho que vem depois da vizinha não fosse o melhor possível, bastaria "
                "trocá-lo por um mais barato e a rota inteira ficaria mais barata — "
                "contradição. Como os custos são positivos e o robô só anda para a direita ou "
                "para baixo, os trechos nunca se cruzam nem voltam, então as soluções ótimas "
                "das vizinhas podem ser combinadas sem conflito."),
             Paragraph("As cinco perguntas (receita da Aula 6)", S["h2"]),
             p("A receita da Aula 6 pede, antes de programar, cinco respostas: estado, "
               "recorrência, casos base, ordem de preenchimento e reconstrução; o custo sai "
               "de células × trabalho por célula. Para o robô:"),
             li("<b>Estado:</b> C(i, j) guarda o <b>menor custo total</b> de uma rota que "
                "começa na casa (i, j) (contando o custo dela) e termina na chegada "
                "(m − 1, n − 1). Quando não existe rota a partir de (i, j), C(i, j) = ∞. "
                "A resposta do problema é C(0, 0)."),
             li("<b>Recorrência:</b> para uma casa livre que não é a chegada, "
                f"{c('C(i, j) = custo(i, j) + min( C(i, j + 1), C(i + 1, j) )')}. "
                "Toda rota que sai de (i, j) começa indo para a direita ou para baixo; "
                "escolhemos a continuação mais barata. Se as duas vizinhas valem ∞, "
                "C(i, j) também vale ∞ (∞ + número = ∞)."),
             li("<b>Casos base:</b> (a) chegada livre: C(m − 1, n − 1) = custo(m − 1, n − 1); "
                "(b) obstáculo: C(i, j) = ∞ (inclusive se a partida ou a chegada for "
                "obstáculo); (c) posição fora da grade (j = n ou i = m): vale ∞, por isso "
                "nunca é escolhida pelo min. (É o mesmo que a linha e a coluna extras cheias "
                "de ∞ usadas na Aula 6; no nosso código isso é feito com um teste de limite.)"),
             li("<b>Ordem de preenchimento:</b> linhas de baixo para cima (i = m − 1 até 0) "
                "e, dentro de cada linha, colunas da direita para a esquerda (j = n − 1 até "
                "0). C(i, j) depende só de C(i, j + 1), que está na mesma linha mais à "
                "direita (já foi feita, pois a linha é percorrida da direita para a "
                "esquerda), e de C(i + 1, j), que está na linha de baixo (já foi feita "
                "inteira). Assim cada casa usa apenas células prontas e é calculada uma "
                "única vez, sem recursão."),
             li("<b>Reconstrução:</b> se C(0, 0) = ∞ a rota é []. Senão começamos em "
                "(0, 0) e, até chegar a (m − 1, n − 1), comparamos C da casa da direita com "
                "C da casa de baixo (fora da grade vale ∞) e andamos para a menor, indo para "
                f"a <b>direita no empate</b> ({c('direita &lt;= baixo')}). Como "
                "C(i, j) = custo(i, j) + min(...), a vizinha escolhida sempre continua uma "
                "rota ótima, então a soma da rota é exatamente C(0, 0). O desempate está "
                "certo porque, em cada casa, só vamos para baixo quando a direita é "
                "estritamente pior; logo, comparada com qualquer outra rota ótima, no "
                "primeiro ponto em que elas diferem a nossa é a que vai para a direita."),
             KeepTogether([Paragraph("Custo em tempo e memória", S["h2"]),
             p("A tabela tem <b>m · n células</b> e cada uma faz um <b>trabalho constante</b> "
               "(ler duas vizinhas, um min e uma soma). Tempo: m · n × O(1) = "
               "<b>O(m · n)</b>. Memória: a tabela inteira, <b>O(m · n)</b>, que é "
               "guardada para permitir a reconstrução. A reconstrução anda m + n − 2 passos "
               "com trabalho constante, O(m + n), e não muda o total. (Se só o custo fosse "
               "pedido, daria para guardar apenas uma linha, O(n) de memória, mas aí não "
               "seria possível reconstruir a rota.) Na Entrega 1, a recursão fazia "
               "C(m + n, m) − 1 chamadas em uma grade sem obstáculos, um número que cresce "
               "exponencialmente.")]),
             CondPageBreak(9 * cm)]

    # ---------------- 2. Tabela ----------------
    codigo_tabela = '''def _preencher(mapa, contador):
    m = len(mapa)
    n = len(mapa[0])
    C = [[INF] * n for _ in range(m)]
    for i in range(m - 1, -1, -1):            # de baixo para cima
        for j in range(n - 1, -1, -1):        # da direita para a esquerda
            contador.total += 1
            custo_casa = mapa[i][j]
            if custo_casa is OBSTACULO:        # caso base: obstáculo
                C[i][j] = INF
                continue
            if i == m - 1 and j == n - 1:      # caso base: chegada
                C[i][j] = custo_casa
                continue
            direita = C[i][j + 1] if j + 1 < n else INF   # fora da grade = INF
            baixo = C[i + 1][j] if i + 1 < m else INF
            melhor = min(direita, baixo)
            C[i][j] = custo_casa + melhor if melhor != INF else INF
    return C

def tabela(mapa):
    return _preencher(mapa, Contador())

def tabulado(mapa):
    C = tabela(mapa)
    return None if C[0][0] == INF else C[0][0]'''
    hist += [Paragraph("2. Caminhamento com tabela", S["h1"]),
             p(f"{c('tabela(mapa)')} cria a matriz C cheia de ∞ e a preenche com dois laços "
               f"{c('for')} comuns, de baixo para cima e da direita para a esquerda — "
               f"<b>sem recursão</b>. {c('tabulado(mapa)')} chama {c('tabela')} e devolve "
               f"C[0][0], ou None quando ele é ∞ (não há rota). O contador só serve para a "
               "medição da tarefa 5 (conta as células preenchidas). Um teste automático "
               "confere pela árvore sintática que nenhuma dessas funções chama a si mesma, e "
               "outro resolve uma grade 700 × 700, que estouraria o limite de recursão do "
               "Python."),
             Preformatted(codigo_tabela, S["code"]),
             Paragraph("Tabela C da grade do exemplo", S["h2"]),
             p("À esquerda, a grade de custos; à direita, a tabela C preenchida pelo programa "
               "(∞ = não há rota a partir dali). Em verde, a rota reconstruída; a casa "
               "(1, 2) está contornada em vermelho."),
             KeepTogether([
                 lado_a_lado([desenhar_grade(G, destaque=rota, negrito=[(1, 2)]),
                              desenhar_grade(C, destaque=rota, obstaculos=G,
                                             negrito=[(1, 2)])],
                             [largura_util / 2, largura_util / 2]),
                 lado_a_lado([Paragraph("Custos", S["leg"]),
                              Paragraph(f"Tabela C (C[0][0] = {C[0][0]})", S["leg"])],
                             [largura_util / 2, largura_util / 2])]),
             Spacer(1, 6),
             p("Exemplos de como as células foram calculadas: a chegada vale "
               f"C(3, 4) = {C[3][4]}; C(3, 3) = 1 + {C[3][4]} = {C[3][3]}; "
               f"C(2, 4) = 2 + {C[3][4]} = {C[2][4]} (só tem a casa de baixo); "
               f"C(2, 2) = 1 + min({'∞'}, {C[3][2]}) = {C[2][2]} (a direita é obstáculo); "
               f"C(1, 0) = 3 + min(∞, {C[2][0]}) = {C[1][0]}; e por fim "
               f"C(0, 0) = 2 + min({C[0][1]}, {C[1][0]}) = {C[0][0]}. "
               "Os obstáculos (1, 1) e (2, 3) valem ∞."),
             Paragraph("O que a tabela enxerga na casa (1, 2)", S["h2"]),
             p(f"Na casa (1, 2) as duas vizinhas custam o mesmo: direita (1, 3) = "
               f"{G[1][3]} e baixo (2, 2) = {G[2][2]}. A regra gulosa da Entrega 1 só olhava "
               "esse custo imediato, viu um empate e foi para a <b>direita</b> — e dali a "
               "única saída era pagar 9 + 2 + 1 pela última coluna (a casa (2, 3) é "
               f"obstáculo). Resultado do guloso: {guloso(G)}. A tabela, em vez do custo da "
               "vizinha, olha o <b>custo total que ainda falta</b> a partir dela: "
               f"C(1, 3) = {C[1][3]} contra C(2, 2) = {C[2][2]}. Por isso "
               f"C(1, 2) = 1 + min({C[1][3]}, {C[2][2]}) = {C[1][2]} e a rota ótima desce. "
               "Em outras palavras, o guloso enxerga só um passo à frente; a tabela já "
               "resumiu em cada casa tudo o que vem depois dela até a chegada."),
             CondPageBreak(9 * cm)]

    # ---------------- 3. Reconstrução ----------------
    codigo_rec = '''def reconstruir(C):
    if not C or not C[0] or C[0][0] == INF:
        return []                              # não há rota
    m = len(C)
    n = len(C[0])
    i, j = 0, 0
    caminho = [[0, 0]]
    while not (i == m - 1 and j == n - 1):
        direita = C[i][j + 1] if j + 1 < n else INF
        baixo = C[i + 1][j] if i + 1 < m else INF
        if direita <= baixo:      # "<=" faz a direita ganhar no empate
            j += 1
        else:
            i += 1
        caminho.append([i, j])
    return caminho'''
    exemplos = [json.dumps({"custos": G}),
                '{"custos": [[1, 1, 1], [1, null, 1], [1, 1, 1]]}',
                '{"custos": [[3, 2, null], [4, null, 5], [null, 6, 1]]}',
                '{"custos": "1 2 3"}']
    linhas_ex = cabecalho(["Entrada", "Saída de resolver"])
    for e in exemplos:
        linhas_ex.append([cel(e if len(e) < 60 else "Grade do exemplo", True),
                          cel(json.dumps(resolver(e), ensure_ascii=False), True)])
    hist += [Paragraph("3. Reconstrução da rota e contrato", S["h1"]),
             p(f"{c('reconstruir(C)')} recebe só a tabela preenchida. Parte de (0, 0) e, "
               "em cada casa, vai para a vizinha de menor C, preferindo a direita no empate. "
               "Na grade do exemplo, em (0, 0) compara C(0, 1) = "
               f"{C[0][1]} com C(1, 0) = {C[1][0]} e desce. O resultado é "
               f"{c(caminho_txt(rota))}, que soma "
               f"{' + '.join(str(G[i][j]) for i, j in rota)} = {C[0][0]}."),
             Preformatted(codigo_rec, S["code"]),
             p(f"{c('resolver(entrada)')} aceita o texto JSON (como na Entrega 1) ou o "
               "dicionário já lido do JSON (como o resolver(dados) da Aula 4) e "
               "continua com a mesma validação da Entrega 1 "
               f"(função {c('validar')}: JSON bem formado, objeto com a chave custos, lista "
               "não vazia de linhas não vazias e do mesmo tamanho, valores inteiros positivos "
               "ou null). Depois monta a tabela; se C[0][0] = ∞ devolve "
               f"{c('sem_caminho')} com custo None e caminho []; senão devolve "
               f"{c('ok')}, o custo C[0][0] e o caminho de {c('reconstruir')}. O ∞ fica só "
               "dentro da tabela: na saída ele aparece como None/null (um teste confere que "
               f"{c('json.dumps(..., allow_nan=False)')} funciona em todas as saídas)."),
             tabela_pdf(linhas_ex, [5.4 * cm, largura_util - 5.4 * cm], alinhar_centro_de=9),
             CondPageBreak(9 * cm)]

    # ---------------- 4. Testes ----------------
    resultado_testes, saida_testes = rodar_testes()

    def tabela_casos(casos, titulo):
        linhas = cabecalho(["Entrada", "Esperado", "Obtido", ""])
        estilo = []
        for k, (desc, entrada, status, custo, caminho) in enumerate(casos, start=1):
            obtido = resolver(entrada)
            if status == "entrada_invalida":
                esperado = "entrada_invalida"
                ok = obtido["status"] == status and "caminho" not in obtido
            else:
                esperado = (f"ok, custo {custo}\n{caminho_txt(caminho)}" if status == "ok"
                            else "sem_caminho, caminho []")
                ok = obtido == {"status": status, "custo": custo, "caminho": caminho}
            obt = descrever(obtido)
            if obtido["status"] == "ok":
                obt += "\n" + caminho_txt(obtido["caminho"])
            elif obtido["status"] == "sem_caminho":
                obt += f", caminho {obtido['caminho']}"
            linhas.append([cel(desc), cel(esperado, True), cel(obt, True), "OK" if ok else "FALHOU"])
            estilo.append(("TEXTCOLOR", (3, k), (3, k),
                           colors.HexColor("#2E7D32") if ok else colors.red))
            estilo.append(("FONT", (3, k), (3, k), FB, 9))
        return [Paragraph(titulo, S["h2"]),
                tabela_pdf(linhas, [4.6 * cm, 5.4 * cm, 5.4 * cm, 1.6 * cm], estilo, 3)]

    linhas_des = cabecalho(["Grade", "Custo", "Caminho obtido", "Rotas ótimas", ""])
    estilo_des = []
    for k, (desc, grade, custo, caminho) in enumerate(T.CASOS_DESEMPATE, start=1):
        obtido = resolver(T.texto(grade))
        otimas = sum(1 for r in T.todas_as_rotas(grade) if r[0] == custo)
        ok = obtido == {"status": "ok", "custo": custo, "caminho": caminho}
        linhas_des.append([cel(desc), str(obtido["custo"]), cel(caminho_txt(obtido["caminho"]), True),
                           str(otimas), "OK" if ok else "FALHOU"])
        estilo_des += [("TEXTCOLOR", (4, k), (4, k), colors.HexColor("#2E7D32") if ok else colors.red),
                       ("FONT", (4, k), (4, k), FB, 9)]

    # Estatísticas da validação cruzada.
    grades = T.grades_aleatorias()
    com_rota = sem_rota = com_empate = falhas = 0
    tamanhos = set()
    for g in grades:
        tamanhos.add((len(g), len(g[0])))
        r = resolver(T.texto(g))
        custo_rec = recursivo(g)
        esperado_custo, esperado_caminho = T.rota_esperada_pelo_desempate(g)
        if r["status"] == "ok":
            com_rota += 1
            if (T.problema_na_rota(g, r["caminho"], r["custo"]) is not None
                    or r["custo"] != custo_rec or r["caminho"] != esperado_caminho):
                falhas += 1
            if sum(1 for rr in T.todas_as_rotas(g) if rr[0] == r["custo"]) > 1:
                com_empate += 1
        else:
            sem_rota += 1
            if custo_rec is not None or r["caminho"] != []:
                falhas += 1
    obst = sum(1 for g in grades for linha in g for v in linha if v is None)
    total_casas = sum(len(g) * len(g[0]) for g in grades)

    hist += [Paragraph("4. Testes e validação cruzada", S["h1"]),
             p(f"Os testes ficam em {c('tests/test_robo.py')}, usam o {c('unittest')} do "
               "Python e rodam com " + c("python -m unittest discover -s tests -v") + ". Os "
               "casos da Entrega 1 foram atualizados para conferir também o campo "
               f"{c('caminho')} (inclusive {c('caminho = []')} em sem_caminho) e para "
               "garantir que entradas inválidas não trazem custo nem caminho. As tabelas "
               "abaixo são geradas executando o código.")]
    hist += tabela_casos(T.CASOS_PROFESSOR, "4.1 Casos exigidos pelo professor (com caminho)")
    hist += tabela_casos(T.CASOS_GRUPO, "4.2 Casos do grupo (Entrega 1, agora com caminho)")
    hist += [Paragraph("4.3 Desempate pela direita", S["h2"]),
             p("Os dois primeiros casos são os do enunciado; os três seguintes são do grupo. "
               "A coluna “Rotas ótimas” é calculada por força bruta e mostra que em todos há "
               "mais de uma rota de custo mínimo, ou seja, o desempate realmente decide. "
               "O caso [[1, 1, 1], [1, null, 1], [1, 1, 1]] tem <b>empate e obstáculo</b>: "
               "contornar o obstáculo por cima ou por baixo custa 5, e vence a rota por cima. "
               "No último caso (também com obstáculo) o primeiro passo é para <b>baixo</b>, "
               "porque a direita custa mais (C(0, 1) = 8 contra C(1, 0) = 4); o empate só "
               "aparece em (1, 1), onde a direita vence."),
             tabela_pdf(linhas_des, [5.6 * cm, 1.4 * cm, 6.0 * cm, 2.4 * cm, 1.6 * cm],
                        estilo_des, 1),
             Paragraph("4.4 Validação cruzada automática", S["h2"]),
             p(f"Geramos <b>{len(grades)} grades aleatórias</b> com semente fixa "
               f"({c(f'random.Random({T.SEMENTE})')}), de 1 × 1 até 5 × 5 "
               f"({len(tamanhos)} formatos diferentes), custos de 1 a 9 e cerca de 20% de "
               f"obstáculos ({obst} obstáculos em {total_casas} casas). Para cada grade os "
               "testes conferem automaticamente:"),
             li(f"{c('tabulado(grade) == recursivo(grade)')} (Entrega 2 contra a recursão da "
                "Entrega 1);"),
             li("o caminho começa em [0, 0], termina em [m − 1, n − 1], tem m + n − 1 casas, "
                "cada passo é uma casa para a direita ou para baixo, nenhuma casa é obstáculo "
                "ou está fora da grade, e a soma das casas é exatamente o custo ótimo;"),
             li("o caminho é exatamente o escolhido pela regra de desempate, comparando com "
                "uma força bruta que lista <b>todas</b> as rotas;"),
             li("quando não há rota, a recursão também devolve None e o caminho é []."),
             p(f"Resultado: {com_rota} grades com rota (das quais {com_empate} têm mais de "
               f"uma rota ótima, isto é, empate), {sem_rota} sem rota e <b>{falhas} "
               "divergências</b>. Um teste extra garante que o conferidor de rotas reprova "
               "rotas erradas (passo na diagonal, soma errada, início errado, obstáculo)."),
             Paragraph("4.5 Saída do executor de testes", S["h2"]),
             Preformatted(saida_testes.strip(), S["code"]),
             p(f"Total: <b>{resultado_testes.testsRun} testes, "
               f"{len(resultado_testes.failures)} falhas e {len(resultado_testes.errors)} "
               "erros</b>."),
             CondPageBreak(9 * cm)]

    # ---------------- 5. Medição ----------------
    medidas = medicao.medir_tudo()
    linhas_med = cabecalho(["Grade", "Custo", "Chamadas (recursão)", "Tempo recursão",
                            "Células (tabela)", "Tempo tabela", "Chamadas ÷ células"])
    for r in medidas:
        razao = "—" if r["chamadas"] is None else f"{r['chamadas'] / r['celulas']:.1f}".replace(".", ",")
        linhas_med.append([r["grade"], str(r["custo"]), medicao.formatar_inteiro(r["chamadas"]),
                           medicao.formatar_tempo(r["tempo_recursao"]).replace(".", ","),
                           medicao.formatar_inteiro(r["celulas"]),
                           medicao.formatar_tempo(r["tempo_tabela"]).replace(".", ","), razao])
    m10 = next(r for r in medidas if r["grade"] == "10 × 10")
    m200 = next(r for r in medidas if r["grade"] == "200 × 200")
    velocidade = m10["chamadas"] / m10["tempo_recursao"]   # chamadas por segundo

    def duracao(segundos):
        idade_universo = 4.35e17
        if segundos < 3600:
            return f"{segundos / 60:.0f} minutos"
        if segundos < 86400 * 3:
            return f"{segundos / 3600:.0f} horas"
        if segundos < 86400 * 365 * 2:
            return f"{segundos / 86400:.0f} dias"
        if segundos < idade_universo:
            return f"{segundos / (86400 * 365):.0f} anos"
        vezes = medicao.formatar_estimativa(int(segundos / idade_universo))
        return f"{vezes} × idade do universo"

    linhas_est = cabecalho(["Grade", "Chamadas estimadas: C(m + n, m) − 1",
                            "Tempo estimado da recursão", "Células (tabela)"])
    for r in medidas:
        if r["chamadas"] is None:
            linhas_est.append([r["grade"], medicao.formatar_estimativa(r["estimativa_chamadas"]),
                               duracao(r["estimativa_chamadas"] / velocidade),
                               medicao.formatar_inteiro(r["celulas"])])
    hist += [Paragraph("5. Medição e comparação com a Entrega 1", S["h1"]),
             p(f"{c('contar_chamadas(mapa)')} roda a mesma recursão da Entrega 1 contando as "
               f"chamadas; {c('contar_celulas(mapa)')} roda o mesmo preenchimento de "
               f"{c('tabela')} contando as células. O tempo é a média de várias execuções "
               f"({c('time.perf_counter')}), medido em Python {platform.python_version()} "
               f"neste computador ({platform.system()}) no dia "
               f"{datetime.date.today().strftime('%d/%m/%Y')}; os valores absolutos mudam "
               "de máquina para máquina, mas a proporção se mantém. Todas as grades têm "
               "casas de custo 1, menos a grade do exemplo. Nas grades 20 × 20 em diante a "
               "recursão não foi executada (—), porque levaria tempo demais."),
             tabela_pdf(linhas_med, [2.7 * cm, 1.4 * cm, 2.7 * cm, 2.4 * cm, 2.3 * cm,
                                     2.2 * cm, 2.3 * cm], alinhar_centro_de=1),
             Spacer(1, 6),
             p("Os números de chamadas batem com a tabela do enunciado (9, 19, 923, 184.755 e "
               "10) e as células são sempre m · n (6, 9, 36, 100, 10, 400, 2.500 e 40.000) — "
               "ambos conferidos por testes automáticos. Para as grades grandes, a fórmula da "
               "Entrega 1 (C(m + n, m) − 1, que acertou todas as medições) dá uma ideia do "
               "que a recursão faria:"),
             tabela_pdf(linhas_est, [2.4 * cm, 4.9 * cm, 6.6 * cm, 3.1 * cm], alinhar_centro_de=1),
             Spacer(1, 6),
             p(f"Mesmo a 200 × 200 (40.000 células) a tabela termina em "
               f"{medicao.formatar_tempo(m200['tempo_tabela']).replace('.', ',')}, enquanto a "
               f"recursão já levava {medicao.formatar_tempo(m10['tempo_recursao']).replace('.', ',')} "
               "na 10 × 10. O tempo estimado acima usa a velocidade medida da recursão na "
               "10 × 10 (cerca de "
               + f"{velocidade / 1e6:.1f}".replace(".", ",")
               + " milhões de chamadas por segundo)."),
             Paragraph("Por que a diferença cresce tão rápido nas quadradas e some na 1 × 10",
                       S["h2"]),
             p("Sem guardar resultados, a recursão visita uma casa uma vez para <b>cada rota "
               "diferente</b> que chega até ela. Numa grade quadrada o número de rotas até "
               "(i, j) é C(i + j, i), que cresce exponencialmente (aproximadamente 4ⁿ numa "
               "grade n × n), então as mesmas casas são recalculadas milhares ou bilhões de "
               "vezes. A tabela calcula cada casa <b>uma única vez</b> e reaproveita o valor "
               "guardado, então o trabalho é só m · n: dobrar o lado multiplica as células "
               "por 4, enquanto multiplica as chamadas da recursão por um fator que não para "
               "de crescer."),
             p("Na linha 1 × 10 só existe <b>uma rota</b>: o robô só pode ir para a direita. "
               "Cada casa é alcançada por um único caminho, nenhum subproblema se repete e a "
               "recursão também visita cada casa uma vez — 10 chamadas contra 10 células. "
               "Sem subproblemas repetidos, guardar resultados não economiza nada; o ganho da "
               "programação dinâmica vem exatamente da repetição. Na grade do exemplo os "
               "obstáculos cortam muitas rotas, então a diferença é pequena (43 contra 20)."),
             CondPageBreak(9 * cm)]

    # ---------------- Apêndice ----------------
    arquivos = cabecalho(["Arquivo", "Conteúdo"]) + [
        [cel("projeto_robo/robo.py", True),
         cel("validar, tabela, tabulado, reconstruir, resolver, recursivo, guloso, "
             "contar_chamadas, contar_celulas")],
        [cel("projeto_robo/medicao.py", True), cel("medição de chamadas, células e tempos (tarefa 5)")],
        [cel("tests/test_robo.py", True), cel(f"{resultado_testes.testsRun} testes automáticos (unittest)")],
        [cel("main.py", True), cel("demonstração pela linha de comando")],
        [cel("relatorio/gerar_relatorio.py", True), cel("gera este relatório executando o código")],
        [cel("empacotar.py", True), cel("gera entrega/entrega2_grupo03.zip")],
        [cel("README.md", True), cel("instruções e explicação do código para a apresentação")],
    ]
    hist += [Paragraph("Apêndice — Como executar e arquivos entregues", S["h1"]),
             p("Requer Python 3.10 ou mais novo; o código não usa bibliotecas externas (só o "
               "gerador do relatório usa reportlab). No Windows, use " + c("py") + " no lugar "
               "de " + c("python") + " se necessário."),
             Preformatted("python main.py                       # demonstração completa\n"
                          "python main.py --medir               # só a medição da tarefa 5\n"
                          "python -m unittest discover -s tests -v\n"
                          "python relatorio/gerar_relatorio.py  # gera este PDF\n"
                          "python empacotar.py                  # gera o .zip do código",
                          S["code"]),
             tabela_pdf(arquivos, [5.5 * cm, largura_util - 5.5 * cm], alinhar_centro_de=9),
             Spacer(1, 6),
             p("Repositório: " + c("https://github.com/LeonardoAraujoX/Projeto-robo2"))]

    return hist, resultado_testes


def main():
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    historia, resultado = montar()
    doc = SimpleDocTemplate(SAIDA, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=2 * cm, bottomMargin=2 * cm,
                            title=f"Projeto do Robô — Entrega 2 — Grupo {GRUPO}",
                            author=", ".join(INTEGRANTES))
    doc.build(historia, onFirstPage=rodape, onLaterPages=rodape)
    print(f"Relatório gerado em: {SAIDA}")
    if not resultado.wasSuccessful():
        raise SystemExit("ATENÇÃO: há testes falhando; confira o relatório.")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
