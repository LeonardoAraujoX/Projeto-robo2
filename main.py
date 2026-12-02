"""Linha de comando do Projeto do Robô — Entrega 2 (Grupo 03).

Uso:
    python main.py                                -> demonstração completa
    python main.py '{"custos": [[1,2],[3,4]]}'    -> resolve o texto JSON informado
    python main.py --arquivo grade.json           -> resolve o JSON salvo em um arquivo
    python main.py --medir                        -> só a medição da tarefa 5
"""

import json
import sys

from projeto_robo import INF, guloso, recursivo, resolver, tabela, tabulado
from projeto_robo.medicao import GRADE_EXEMPLO, imprimir

N = None


def mostrar_tabela(mapa, C):
    print("Custos" + " " * (6 * len(mapa[0]) - 3) + "Tabela C")
    for linha_mapa, linha_c in zip(mapa, C):
        esquerda = "".join(f"{'X' if v is None else v:>5}" for v in linha_mapa)
        direita = "".join(f"{'∞' if v == INF else v:>5}" for v in linha_c)
        print(f"{esquerda}   |{direita}")


def demonstracao():
    print("=== resolver() na grade do exemplo ===")
    print(json.dumps(resolver(json.dumps({"custos": GRADE_EXEMPLO}))))

    print("\n=== Tabela C da grade do exemplo (tarefa 2) ===")
    C = tabela(GRADE_EXEMPLO)
    mostrar_tabela(GRADE_EXEMPLO, C)
    print(f"tabulado = {tabulado(GRADE_EXEMPLO)}  |  recursivo = {recursivo(GRADE_EXEMPLO)}"
          f"  |  guloso = {guloso(GRADE_EXEMPLO)}")
    print(f"Casa (1, 2): direita custa {GRADE_EXEMPLO[1][3]} e baixo custa "
          f"{GRADE_EXEMPLO[2][2]} (empate para o guloso), mas a tabela vê "
          f"C(1, 3) = {C[1][3]} contra C(2, 2) = {C[2][2]} e desce.")

    print("\n=== Desempate pela direita (tarefa 4) ===")
    for grade in ([[1, 1], [1, 1]], [[1, 1, 1], [1, 1, 1]],
                  [[1, 1, 1], [1, N, 1], [1, 1, 1]], [[1, 5, 1], [1, 1, 1], [N, 1, 1]]):
        entrada = json.dumps({"custos": grade})
        print(entrada, "->", json.dumps(resolver(entrada)))

    print("\n=== Outros resultados do contrato ===")
    for entrada in ('{"custos": [[3, 2, null], [4, null, 5], [null, 6, 1]]}',
                    '{"custos": "1 2 3"}'):
        print(entrada, "->", json.dumps(resolver(entrada), ensure_ascii=False))

    print("\n=== Medição do trabalho (tarefa 5) ===")
    imprimir()


def main(argumentos):
    if not argumentos:
        demonstracao()
        return
    if argumentos == ["--medir"]:
        imprimir()
        return
    if argumentos[0] == "--arquivo" and len(argumentos) == 2:
        with open(argumentos[1], encoding="utf-8") as arquivo:
            entrada = arquivo.read()
    else:
        entrada = " ".join(argumentos)
    print(json.dumps(resolver(entrada), ensure_ascii=False))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # acentos no terminal do Windows
    main(sys.argv[1:])
