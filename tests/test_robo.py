"""Testes automáticos do Projeto do Robô — Entrega 2 (Grupo 03).

Rodar a partir da pasta do projeto:
    python -m unittest discover -s tests -v

As listas CASOS_PROFESSOR, CASOS_GRUPO e CASOS_DESEMPATE também são usadas
pelo gerador do relatório, para que as tabelas do PDF mostrem exatamente o
que foi testado.
"""

import ast
import inspect
import json
import math
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from projeto_robo import (  # noqa: E402
    INF, contar_celulas, contar_chamadas, guloso, reconstruir, recursivo, resolver,
    robo, tabela, tabulado, validar,
)

N = None  # atalho para obstáculo

GRADE_EXEMPLO = [
    [2, 1, 9, 9, 9],
    [3, N, 1, 1, 9],
    [1, 1, 1, N, 2],
    [9, 9, 1, 1, 1],
]
CAMINHO_EXEMPLO = [[0, 0], [1, 0], [2, 0], [2, 1], [2, 2], [3, 2], [3, 3], [3, 4]]

# Tabela C esperada para a grade do exemplo (INF = sem rota a partir da casa).
TABELA_EXEMPLO = [
    [11, 15, 14, 22, 21],
    [9, INF, 5, 13, 12],
    [6, 5, 4, INF, 3],
    [21, 12, 3, 2, 1],
]


def texto(custos):
    """Monta o texto JSON de entrada a partir de uma grade Python."""
    return json.dumps({"custos": custos})


# (descrição, texto de entrada, status esperado, custo esperado, caminho esperado)
# Para entrada_invalida, custo e caminho não se aplicam (None).
CASOS_PROFESSOR = [
    ("[[7]]", texto([[7]]), "ok", 7, [[0, 0]]),
    ("[[1, 2, 3]]", texto([[1, 2, 3]]), "ok", 6, [[0, 0], [0, 1], [0, 2]]),
    ("[[1], [2], [3]]", texto([[1], [2], [3]]), "ok", 6, [[0, 0], [1, 0], [2, 0]]),
    ("[[1, 1, 1], [1, 1, 1]]", texto([[1, 1, 1], [1, 1, 1]]), "ok", 4,
     [[0, 0], [0, 1], [0, 2], [1, 2]]),
    ("Grade do exemplo", texto(GRADE_EXEMPLO), "ok", 11, CAMINHO_EXEMPLO),
    ("[[1, 1, null], [2, null, 1], [1, 1, 1]]", texto([[1, 1, N], [2, N, 1], [1, 1, 1]]),
     "ok", 6, [[0, 0], [1, 0], [2, 0], [2, 1], [2, 2]]),
    ("[[null]]", texto([[N]]), "sem_caminho", None, []),
    ("[[null, 1], [1, 1]]", texto([[N, 1], [1, 1]]), "sem_caminho", None, []),
    ("[[1, 1], [1, null]]", texto([[1, 1], [1, N]]), "sem_caminho", None, []),
    ("[[1, null], [null, 1]]", texto([[1, N], [N, 1]]), "sem_caminho", None, []),
    ("custos = []", '{"custos": []}', "entrada_invalida", None, None),
    ("custos = [[]]", '{"custos": [[]]}', "entrada_invalida", None, None),
    ("custos = [[1, 2], [3]]", '{"custos": [[1, 2], [3]]}', "entrada_invalida", None, None),
    ("custos = [[true, 1]]", '{"custos": [[true, 1]]}', "entrada_invalida", None, None),
    ('custos = [["1", 1]]', '{"custos": [["1", 1]]}', "entrada_invalida", None, None),
    ("custos = [[1.5, 1]]", '{"custos": [[1.5, 1]]}', "entrada_invalida", None, None),
    ("custos = [[0, 1]]", '{"custos": [[0, 1]]}', "entrada_invalida", None, None),
    ("custos = [[-1, 1]]", '{"custos": [[-1, 1]]}', "entrada_invalida", None, None),
    ('Texto {"matriz": [[1]]}', '{"matriz": [[1]]}', "entrada_invalida", None, None),
    ("Texto [[1, 2]]", "[[1, 2]]", "entrada_invalida", None, None),
    ('Texto {"custos": [[1, 2]', '{"custos": [[1, 2]', "entrada_invalida", None, None),
]

CASOS_GRUPO = [
    ("Próprio: [[3, 2, null], [4, null, 5], [null, 6, 1]]",
     texto([[3, 2, N], [4, N, 5], [N, 6, 1]]), "sem_caminho", None, []),
    ('Próprio: {"custos": "1 2 3"}', '{"custos": "1 2 3"}', "entrada_invalida", None, None),
    ("Próprio: [[1, 3, 1], [1, 5, 1], [4, 2, 1]]",
     texto([[1, 3, 1], [1, 5, 1], [4, 2, 1]]), "ok", 7,
     [[0, 0], [0, 1], [0, 2], [1, 2], [2, 2]]),
    ("Próprio: [[1, 1, 1], [null, null, null], [1, 1, 1]]",
     texto([[1, 1, 1], [N, N, N], [1, 1, 1]]), "sem_caminho", None, []),
    ("Próprio: [[1, 1, 1], [2, 9, 9], [1, 1, 1]]",
     texto([[1, 1, 1], [2, 9, 9], [1, 1, 1]]), "ok", 6,
     [[0, 0], [1, 0], [2, 0], [2, 1], [2, 2]]),
    ("Próprio: [[null, 1, 1], [1, 1, 1]]", texto([[N, 1, 1], [1, 1, 1]]),
     "sem_caminho", None, []),
    ('Próprio: {"custos": null}', '{"custos": null}', "entrada_invalida", None, None),
    ("Próprio: texto vazio", "", "entrada_invalida", None, None),
]

# Desempate pela direita: (descrição, grade, custo, caminho esperado).
CASOS_DESEMPATE = [
    # Exigidos pelo enunciado.
    ("Enunciado: [[1, 1], [1, 1]]", [[1, 1], [1, 1]], 3,
     [[0, 0], [0, 1], [1, 1]]),
    ("Enunciado: [[1, 1, 1], [1, 1, 1]]", [[1, 1, 1], [1, 1, 1]], 4,
     [[0, 0], [0, 1], [0, 2], [1, 2]]),
    # Próprio 1 (empate + obstáculo): contornar o obstáculo central por cima
    # ou por baixo custa 5 nos dois casos; vence a rota por cima (direita).
    ("Próprio: [[1, 1, 1], [1, null, 1], [1, 1, 1]]", [[1, 1, 1], [1, N, 1], [1, 1, 1]], 5,
     [[0, 0], [0, 1], [0, 2], [1, 2], [2, 2]]),
    # Próprio 2 (empate no meio da rota): o começo é forçado pelos 9; em (1, 1)
    # as duas continuações custam 2 e a direita vence.
    ("Próprio: [[1, 1, 9], [9, 1, 1], [9, 1, 1]]", [[1, 1, 9], [9, 1, 1], [9, 1, 1]], 5,
     [[0, 0], [0, 1], [1, 1], [1, 2], [2, 2]]),
    # Próprio 3 (empate + obstáculo, primeiro passo para BAIXO): ir para a
    # direita no início custa 8, então a rota desce; o empate só aparece em
    # (1, 1), onde vence a direita.
    ("Próprio: [[1, 5, 1], [1, 1, 1], [null, 1, 1]]", [[1, 5, 1], [1, 1, 1], [N, 1, 1]], 5,
     [[0, 0], [1, 0], [1, 1], [1, 2], [2, 2]]),
]

# (linhas, colunas, chamadas da recursão) — tabela da tarefa 5.
MEDICOES_PROFESSOR = [
    (2, 3, 9),
    (3, 3, 19),
    (6, 6, 923),
    (10, 10, 184755),
    (1, 10, 10),
]
GRADES_GRANDES = [(20, 20), (50, 50), (200, 200)]
CHAMADAS_GRADE_EXEMPLO = 43

# Validação cruzada.
SEMENTE = 2026
QTD_GRADES_ALEATORIAS = 300


def grade_de_uns(linhas, colunas):
    return [[1] * colunas for _ in range(linhas)]


def grade_aleatoria(gerador):
    """Grade de até 5x5, custos de 1 a 9 e cerca de 20% de obstáculos."""
    linhas = gerador.randint(1, 5)
    colunas = gerador.randint(1, 5)
    return [[None if gerador.random() < 0.2 else gerador.randint(1, 9)
             for _ in range(colunas)] for _ in range(linhas)]


def grades_aleatorias(quantidade=QTD_GRADES_ALEATORIAS, semente=SEMENTE):
    gerador = random.Random(semente)
    return [grade_aleatoria(gerador) for _ in range(quantidade)]


def problema_na_rota(mapa, caminho, custo):
    """Confere as regras da rota. Devolve None se estiver tudo certo, ou o problema."""
    m, n = len(mapa), len(mapa[0])
    if not caminho:
        return "caminho vazio"
    if caminho[0] != [0, 0]:
        return f"não começa em [0, 0]: {caminho[0]}"
    if caminho[-1] != [m - 1, n - 1]:
        return f"não termina em [{m - 1}, {n - 1}]: {caminho[-1]}"
    if len(caminho) != m + n - 1:
        return f"tamanho {len(caminho)} diferente de m + n - 1 = {m + n - 1}"
    for (i1, j1), (i2, j2) in zip(caminho, caminho[1:]):
        if (i2 - i1, j2 - j1) not in ((0, 1), (1, 0)):
            return f"passo inválido de [{i1}, {j1}] para [{i2}, {j2}]"
    for i, j in caminho:
        if not (0 <= i < m and 0 <= j < n):
            return f"[{i}, {j}] fora da grade"
        if mapa[i][j] is None:
            return f"[{i}, {j}] é obstáculo"
    soma = sum(mapa[i][j] for i, j in caminho)
    if soma != custo:
        return f"soma da rota {soma} diferente do custo {custo}"
    return None


def todas_as_rotas(mapa):
    """Força bruta: todas as rotas válidas como (custo, movimentos, caminho)."""
    m, n = len(mapa), len(mapa[0])
    rotas = []

    def andar(i, j, movimentos, caminho, soma):
        if mapa[i][j] is None:
            return
        soma += mapa[i][j]
        caminho = caminho + [[i, j]]
        if i == m - 1 and j == n - 1:
            rotas.append((soma, movimentos, caminho))
            return
        if j + 1 < n:
            andar(i, j + 1, movimentos + "D", caminho, soma)   # D = direita
        if i + 1 < m:
            andar(i + 1, j, movimentos + "B", caminho, soma)   # B = baixo

    andar(0, 0, "", [], 0)
    return rotas


def rota_esperada_pelo_desempate(mapa):
    """Entre as rotas de custo mínimo, a que vai para a direita no 1º ponto em que diferem."""
    rotas = todas_as_rotas(mapa)
    if not rotas:
        return None, []
    menor = min(r[0] for r in rotas)
    # "D" < "B" na ordem abaixo: a direita ganha no primeiro movimento diferente.
    melhor = min((r for r in rotas if r[0] == menor),
                 key=lambda r: r[1].replace("D", "0").replace("B", "1"))
    return menor, melhor[2]


# ---------------------------------------------------------------------------
class TestResolver(unittest.TestCase):
    def _conferir(self, casos):
        for descricao, entrada, status, custo, caminho in casos:
            with self.subTest(caso=descricao):
                resultado = resolver(entrada)
                self.assertEqual(resultado["status"], status)
                if status == "entrada_invalida":
                    self.assertIsInstance(resultado.get("erro"), str)
                    self.assertTrue(resultado["erro"])
                    self.assertNotIn("custo", resultado)
                    self.assertNotIn("caminho", resultado)
                else:
                    self.assertEqual(resultado,
                                     {"status": status, "custo": custo, "caminho": caminho})

    def test_casos_do_professor(self):
        self._conferir(CASOS_PROFESSOR)

    def test_casos_do_grupo(self):
        self._conferir(CASOS_GRUPO)

    def test_sem_caminho_tem_caminho_vazio(self):
        resultado = resolver(texto([[1, N], [N, 1]]))
        self.assertEqual(resultado, {"status": "sem_caminho", "custo": None, "caminho": []})

    def test_saida_nunca_tem_infinito(self):
        for grade in [GRADE_EXEMPLO, [[N]], [[1, N], [N, 1]], [[3, 2, N], [4, N, 5], [N, 6, 1]]]:
            with self.subTest(grade=grade):
                resultado = resolver(texto(grade))
                saida = json.dumps(resultado, allow_nan=False)  # falha se houver inf
                self.assertNotIn("Infinity", saida)
                self.assertNotIsInstance(resultado["custo"], float)

    def test_aceita_dicionario_como_na_aula_4(self):
        # resolver(dados) da Aula 4 recebe o dicionário já lido do JSON.
        self.assertEqual(resolver({"custos": GRADE_EXEMPLO}),
                         {"status": "ok", "custo": 11, "caminho": CAMINHO_EXEMPLO})
        self.assertEqual(resolver({"custos": [[1, N], [N, 1]]}),
                         {"status": "sem_caminho", "custo": None, "caminho": []})
        # Texto e dicionário dão sempre a mesma resposta.
        for _, entrada, *_ in CASOS_PROFESSOR + CASOS_GRUPO:
            try:
                dados = json.loads(entrada)
            except ValueError:
                continue
            with self.subTest(entrada=entrada):
                self.assertEqual(resolver(dados)["status"], resolver(entrada)["status"])
                self.assertEqual(resolver(dados).get("caminho"), resolver(entrada).get("caminho"))

    def test_entrada_de_outro_tipo_e_invalida(self):
        for entrada in [None, 42, [[1, 2]], {"matriz": [[1]]}, {"custos": [[True]]}]:
            with self.subTest(entrada=entrada):
                self.assertEqual(resolver(entrada)["status"], "entrada_invalida")

    def test_outras_chaves_sao_ignoradas(self):
        resultado = resolver('{"custos": [[1, 2]], "nome": "teste"}')
        self.assertEqual(resultado, {"status": "ok", "custo": 3, "caminho": [[0, 0], [0, 1]]})


class TestValidar(unittest.TestCase):
    def test_grade_valida(self):
        self.assertIsNone(validar(GRADE_EXEMPLO))

    def test_grades_invalidas(self):
        for custos in [[], [[]], [[1, 2], [3]], [[True, 1]], [["1", 1]], [[1.5, 1]],
                       [[0, 1]], [[-1, 1]], "1 2 3", None, [1, 2]]:
            with self.subTest(custos=custos):
                self.assertIsInstance(validar(custos), str)


class TestTabela(unittest.TestCase):
    def test_tabela_da_grade_do_exemplo(self):
        self.assertEqual(tabela(GRADE_EXEMPLO), TABELA_EXEMPLO)

    def test_tabulado(self):
        self.assertEqual(tabulado(GRADE_EXEMPLO), 11)
        self.assertEqual(tabulado([[7]]), 7)
        self.assertIsNone(tabulado([[1, N], [N, 1]]))
        self.assertIsNone(tabulado([[N]]))

    def test_casa_1_2_olha_o_futuro(self):
        # Na casa (1, 2) as vizinhas custam 1 e 1 (empate para o guloso),
        # mas a tabela sabe que pela direita faltam 13 e por baixo só 4.
        C = tabela(GRADE_EXEMPLO)
        self.assertEqual(GRADE_EXEMPLO[1][3], GRADE_EXEMPLO[2][2])
        self.assertEqual(C[1][3], 13)
        self.assertEqual(C[2][2], 4)
        self.assertEqual(C[1][2], 1 + 4)

    def test_obstaculos_e_casas_sem_saida_sao_inf(self):
        C = tabela([[3, 2, N], [4, N, 5], [N, 6, 1]])
        self.assertEqual(C[0][0], INF)
        self.assertEqual(C[0][2], INF)
        self.assertEqual(C[2][2], 1)

    def test_nao_altera_a_grade(self):
        copia = [linha[:] for linha in GRADE_EXEMPLO]
        tabela(GRADE_EXEMPLO)
        resolver(texto(GRADE_EXEMPLO))
        self.assertEqual(GRADE_EXEMPLO, copia)

    def test_sem_recursao(self):
        # Nenhuma das funções da Entrega 2 chama a si mesma.
        for funcao in [robo._preencher, tabela, tabulado, reconstruir, contar_celulas]:
            with self.subTest(funcao=funcao.__name__):
                arvore = ast.parse(inspect.getsource(funcao))
                chamadas = {no.func.id for no in ast.walk(arvore)
                            if isinstance(no, ast.Call) and isinstance(no.func, ast.Name)}
                self.assertNotIn(funcao.__name__, chamadas)

    def test_grade_maior_que_o_limite_de_recursao(self):
        # Uma recursão precisaria de m + n - 1 chamadas encadeadas (> limite padrão).
        lado = 700
        self.assertGreater(2 * lado - 1, sys.getrecursionlimit())
        self.assertEqual(tabulado(grade_de_uns(lado, lado)), 2 * lado - 1)


class TestReconstruir(unittest.TestCase):
    def test_caminho_da_grade_do_exemplo(self):
        self.assertEqual(reconstruir(tabela(GRADE_EXEMPLO)), CAMINHO_EXEMPLO)

    def test_sem_rota_devolve_lista_vazia(self):
        self.assertEqual(reconstruir(tabela([[1, N], [N, 1]])), [])
        self.assertEqual(reconstruir(tabela([[N]])), [])

    def test_grade_de_uma_casa(self):
        self.assertEqual(reconstruir(tabela([[7]])), [[0, 0]])

    def test_desempate_pela_direita(self):
        for descricao, grade, custo, caminho in CASOS_DESEMPATE:
            with self.subTest(caso=descricao):
                self.assertEqual(resolver(texto(grade)),
                                 {"status": "ok", "custo": custo, "caminho": caminho})
                # Confere que existe MAIS DE UMA rota ótima (é mesmo um empate).
                rotas = todas_as_rotas(grade)
                otimas = [r for r in rotas if r[0] == custo]
                self.assertGreater(len(otimas), 1)


class TestValidacaoCruzada(unittest.TestCase):
    """Grades aleatórias pequenas (até 5x5, com obstáculos, semente fixa)."""

    def setUp(self):
        self.grades = grades_aleatorias()

    def test_quantidade_e_variedade(self):
        self.assertGreaterEqual(len(self.grades), 50)
        com_rota = sum(1 for g in self.grades if recursivo(g) is not None)
        self.assertGreater(com_rota, 0)
        self.assertGreater(len(self.grades) - com_rota, 0)
        self.assertTrue(any(v is None for g in self.grades for linha in g for v in linha))

    def test_tabulado_bate_com_recursivo(self):
        for k, grade in enumerate(self.grades):
            with self.subTest(grade=k, custos=grade):
                self.assertEqual(tabulado(grade), recursivo(grade))

    def test_caminho_respeita_as_regras_e_soma_o_custo(self):
        for k, grade in enumerate(self.grades):
            with self.subTest(grade=k, custos=grade):
                resultado = resolver(texto(grade))
                if resultado["status"] == "sem_caminho":
                    self.assertIsNone(recursivo(grade))
                    self.assertEqual(resultado["caminho"], [])
                    continue
                self.assertEqual(resultado["status"], "ok")
                self.assertEqual(resultado["custo"], recursivo(grade))
                self.assertIsNone(problema_na_rota(grade, resultado["caminho"],
                                                   resultado["custo"]))

    def test_caminho_e_o_do_desempate_pela_direita(self):
        # Força bruta: lista TODAS as rotas e escolhe pela regra do enunciado.
        for k, grade in enumerate(self.grades):
            with self.subTest(grade=k, custos=grade):
                custo, caminho = rota_esperada_pelo_desempate(grade)
                resultado = resolver(texto(grade))
                self.assertEqual(resultado["custo"], custo)
                self.assertEqual(resultado["caminho"], caminho)

    def test_conferidor_de_rotas_pega_erros(self):
        # Garante que problema_na_rota realmente reprova rotas erradas.
        g = [[1, 1], [1, 1]]
        self.assertIsNone(problema_na_rota(g, [[0, 0], [0, 1], [1, 1]], 3))
        self.assertIsNotNone(problema_na_rota(g, [[0, 0], [1, 1]], 2))           # diagonal
        self.assertIsNotNone(problema_na_rota(g, [[0, 0], [0, 1], [1, 1]], 4))   # soma
        self.assertIsNotNone(problema_na_rota(g, [[0, 1], [1, 1]], 2))           # início
        self.assertIsNotNone(problema_na_rota([[1, N], [1, 1]],
                                              [[0, 0], [0, 1], [1, 1]], 3))      # obstáculo


class TestMedicao(unittest.TestCase):
    def test_chamadas_da_recursao(self):
        for linhas, colunas, esperado in MEDICOES_PROFESSOR:
            with self.subTest(grade=f"{linhas}x{colunas}"):
                _, chamadas = contar_chamadas(grade_de_uns(linhas, colunas))
                self.assertEqual(chamadas, esperado)
                self.assertEqual(chamadas, math.comb(linhas + colunas, linhas) - 1)

    def test_celulas_da_tabela(self):
        for linhas, colunas in [(l, c) for l, c, _ in MEDICOES_PROFESSOR] + GRADES_GRANDES:
            with self.subTest(grade=f"{linhas}x{colunas}"):
                custo, celulas = contar_celulas(grade_de_uns(linhas, colunas))
                self.assertEqual(celulas, linhas * colunas)
                self.assertEqual(custo, linhas + colunas - 1)

    def test_grade_do_exemplo(self):
        self.assertEqual(contar_chamadas(GRADE_EXEMPLO), (11, CHAMADAS_GRADE_EXEMPLO))
        self.assertEqual(contar_celulas(GRADE_EXEMPLO), (11, 20))


class TestGuloso(unittest.TestCase):
    def test_guloso_erra_onde_a_tabela_acerta(self):
        self.assertEqual(guloso(GRADE_EXEMPLO), 26)
        self.assertEqual(tabulado(GRADE_EXEMPLO), 11)


if __name__ == "__main__":
    unittest.main(verbosity=2)
