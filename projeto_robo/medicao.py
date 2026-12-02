"""Medição do trabalho (tarefa 5): recursão pura (Entrega 1) x tabela (Entrega 2).

Para cada grade conta:
  * chamadas da recursão pura (só nas grades em que ela termina em tempo razoável);
  * células preenchidas pela tabela;
  * tempo de execução de cada uma (média de várias repetições).

Nas grades em que a recursão é inviável, mostramos a ESTIMATIVA de chamadas
pela fórmula C(m + n, m) - 1 (válida para grades sem obstáculos), que bate com
todas as medições feitas.
"""

import math
import time

from .robo import contar_celulas, contar_chamadas

N = None
GRADE_EXEMPLO = [
    [2, 1, 9, 9, 9],
    [3, N, 1, 1, 9],
    [1, 1, 1, N, 2],
    [9, 9, 1, 1, 1],
]

# (linhas, colunas, roda a recursão?) — grades da tabela do enunciado.
GRADES = [
    (2, 3, True),
    (3, 3, True),
    (6, 6, True),
    (10, 10, True),
    (1, 10, True),
    (20, 20, False),
    (50, 50, False),
    (200, 200, False),
]


def grade_de_uns(linhas, colunas):
    return [[1] * colunas for _ in range(linhas)]


def cronometrar(funcao, grade, tempo_minimo=0.05, max_repeticoes=10_000):
    """Tempo médio (segundos) de uma execução, repetindo até somar tempo_minimo."""
    repeticoes = 0
    inicio = time.perf_counter()
    while True:
        funcao(grade)
        repeticoes += 1
        decorrido = time.perf_counter() - inicio
        if decorrido >= tempo_minimo or repeticoes >= max_repeticoes:
            return decorrido / repeticoes


def medir_grade(nome, grade, roda_recursao=True):
    linhas, colunas = len(grade), len(grade[0])
    custo_tab, celulas = contar_celulas(grade)
    tempo_tab = cronometrar(contar_celulas, grade)

    linha = {
        "grade": nome,
        "linhas": linhas,
        "colunas": colunas,
        "custo": custo_tab,
        "celulas": celulas,
        "tempo_tabela": tempo_tab,
        "chamadas": None,
        "tempo_recursao": None,
        "estimativa_chamadas": math.comb(linhas + colunas, linhas) - 1,
    }
    if roda_recursao:
        custo_rec, chamadas = contar_chamadas(grade)
        if custo_rec != custo_tab:
            raise AssertionError(f"{nome}: recursão {custo_rec} x tabela {custo_tab}")
        linha["chamadas"] = chamadas
        linha["tempo_recursao"] = cronometrar(contar_chamadas, grade)
    return linha


def medir_tudo():
    resultados = [medir_grade(f"{l} × {c}", grade_de_uns(l, c), roda)
                  for l, c, roda in GRADES]
    resultados.append(medir_grade("Exemplo (4 × 5)", GRADE_EXEMPLO, True))
    return resultados


def formatar_tempo(segundos):
    if segundos is None:
        return "—"
    if segundos < 1e-3:
        return f"{segundos * 1e6:.1f} µs"
    if segundos < 1:
        return f"{segundos * 1e3:.2f} ms"
    return f"{segundos:.2f} s"


def formatar_inteiro(valor):
    return "—" if valor is None else f"{valor:,}".replace(",", ".")


def formatar_estimativa(valor):
    if valor < 10**7:
        return formatar_inteiro(valor)
    expoente = len(str(valor)) - 1
    mantissa = valor / 10**expoente
    return f"≈ {mantissa:.2f} × 10^{expoente}".replace(".", ",", 1)


def imprimir(resultados=None):
    resultados = resultados or medir_tudo()
    cab = (f"{'Grade':<17}{'Custo':>6}{'Chamadas (rec.)':>17}{'Tempo rec.':>13}"
           f"{'Células (tab.)':>16}{'Tempo tab.':>13}{'Razão':>10}")
    print(cab)
    print("-" * len(cab))
    for r in resultados:
        razao = "—" if r["chamadas"] is None else f"{r['chamadas'] / r['celulas']:.1f}x"
        print(f"{r['grade']:<17}{r['custo']:>6}{formatar_inteiro(r['chamadas']):>17}"
              f"{formatar_tempo(r['tempo_recursao']):>13}{formatar_inteiro(r['celulas']):>16}"
              f"{formatar_tempo(r['tempo_tabela']):>13}{razao:>10}")
    print("\nEstimativa de chamadas da recursão onde ela não foi executada "
          "(C(m + n, m) - 1):")
    for r in resultados:
        if r["chamadas"] is None:
            print(f"  {r['grade']:<10} {formatar_estimativa(r['estimativa_chamadas'])}")
    return resultados
