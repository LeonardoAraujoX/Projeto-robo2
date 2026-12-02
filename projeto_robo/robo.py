"""Projeto do Robô — Entrega 2 (Grupo 03).

O robô sai do canto superior esquerdo da grade e precisa chegar ao canto
inferior direito andando só para a DIREITA ou para BAIXO, uma casa por vez.
O custo de uma rota é a soma de todas as casas visitadas (partida e chegada
incluídas). Casas com None (null no JSON) são obstáculos.

Entrega 2: programação dinâmica com TABELA (bottom-up, sem recursão).

Funções exigidas pelo enunciado:
    validar(custos)     -> None se a grade é válida, ou a mensagem de erro
    tabela(mapa)        -> matriz C, onde C[i][j] = menor custo de (i, j) até a
                           chegada (INF quando não há rota a partir dali)
    tabulado(mapa)      -> menor custo a partir de (0, 0), ou None se não há rota
    reconstruir(C)      -> lista de [linha, coluna] da rota ótima (direita no
                           empate), ou [] se não há rota
    resolver(entrada)   -> lê o texto JSON, valida, monta a tabela e devolve o
                           contrato completo com o campo "caminho"
    recursivo(mapa)     -> recursão pura da Entrega 1 (usada na validação cruzada)

Funções auxiliares para a medição (tarefa 5):
    contar_chamadas(mapa) -> (menor custo, chamadas da recursão pura)
    contar_celulas(mapa)  -> (menor custo, células preenchidas na tabela)
"""

import json
import math

# Na grade, um obstáculo é representado por None (null no JSON).
OBSTACULO = None

# Valor usado DENTRO da tabela para "daqui não dá para chegar".
# Ele nunca aparece na saída de resolver (lá vira None / null).
INF = math.inf


# ---------------------------------------------------------------------------
# Validação da entrada (mesmas regras da Entrega 1)
# ---------------------------------------------------------------------------
def validar(custos):
    """Confere se `custos` é uma grade válida.

    Devolve None quando está tudo certo, ou um texto explicando o erro.
    Regras: lista não vazia de linhas; cada linha é uma lista não vazia;
    todas as linhas têm o mesmo tamanho; cada valor é inteiro positivo ou None.
    """
    if not isinstance(custos, list) or len(custos) == 0:
        return "'custos' deve ser uma lista não vazia de linhas"

    largura = len(custos[0]) if isinstance(custos[0], list) else None

    for i, linha in enumerate(custos):
        if not isinstance(linha, list) or len(linha) == 0:
            return f"a linha {i} deve ser uma lista não vazia"
        if len(linha) != largura:
            return (f"todas as linhas devem ter o mesmo tamanho "
                    f"(linha 0 tem {largura}, linha {i} tem {len(linha)})")
        for j, valor in enumerate(linha):
            if valor is OBSTACULO:
                continue
            # Em Python, True/False também são int; por isso excluímos bool.
            if isinstance(valor, bool) or not isinstance(valor, int):
                return (f"valor inválido na linha {i}, coluna {j}: "
                        f"{valor!r} (use inteiro positivo ou null)")
            if valor <= 0:
                return (f"valor inválido na linha {i}, coluna {j}: "
                        f"{valor} (o custo deve ser maior que zero)")
    return None


# Nome usado na Entrega 1 (mantido para compatibilidade).
validar_custos = validar


# ---------------------------------------------------------------------------
# Entrega 1: recursão pura (sem memoização) — usada na validação cruzada
# ---------------------------------------------------------------------------
class Contador:
    """Guarda apenas QUANTAS vezes algo foi feito (não guarda resultados)."""

    def __init__(self):
        self.total = 0


def _menor_custo(mapa, linha, coluna, contador):
    """Menor custo da casa (linha, coluna) até a chegada, ou None."""
    contador.total += 1

    custo_casa = mapa[linha][coluna]
    if custo_casa is OBSTACULO:                       # caso base: obstáculo
        return None

    ultima_linha = len(mapa) - 1
    ultima_coluna = len(mapa[0]) - 1
    if linha == ultima_linha and coluna == ultima_coluna:  # caso base: chegada
        return custo_casa

    melhor_resto = None
    if coluna < ultima_coluna:                        # existe casa à direita
        pela_direita = _menor_custo(mapa, linha, coluna + 1, contador)
        if pela_direita is not None:
            melhor_resto = pela_direita
    if linha < ultima_linha:                          # existe casa abaixo
        por_baixo = _menor_custo(mapa, linha + 1, coluna, contador)
        if por_baixo is not None and (melhor_resto is None or por_baixo < melhor_resto):
            melhor_resto = por_baixo

    if melhor_resto is None:
        return None
    return custo_casa + melhor_resto


def recursivo(mapa):
    """Menor custo da partida (0, 0) até a chegada, ou None se não há rota."""
    return _menor_custo(mapa, 0, 0, Contador())


def contar_chamadas(mapa):
    """Executa a mesma recursão e devolve (menor custo, número de chamadas)."""
    contador = Contador()
    custo = _menor_custo(mapa, 0, 0, contador)
    return custo, contador.total


# ---------------------------------------------------------------------------
# Regra gulosa da Entrega 1 (mantida para comparar com a tabela)
# ---------------------------------------------------------------------------
def guloso(mapa):
    """Anda sempre para o vizinho livre mais barato (direita no empate).

    Devolve o custo total, ou None se a partida for obstáculo ou se o robô
    ficar preso antes da chegada.
    """
    ultima_linha = len(mapa) - 1
    ultima_coluna = len(mapa[0]) - 1

    linha, coluna = 0, 0
    if mapa[0][0] is OBSTACULO:
        return None
    total = mapa[0][0]

    while not (linha == ultima_linha and coluna == ultima_coluna):
        direita = None
        baixo = None
        if coluna < ultima_coluna and mapa[linha][coluna + 1] is not OBSTACULO:
            direita = mapa[linha][coluna + 1]
        if linha < ultima_linha and mapa[linha + 1][coluna] is not OBSTACULO:
            baixo = mapa[linha + 1][coluna]

        if direita is None and baixo is None:
            return None
        if direita is not None and (baixo is None or direita <= baixo):
            coluna += 1
            total += direita
        else:
            linha += 1
            total += baixo
    return total


# ---------------------------------------------------------------------------
# Entrega 2: programação dinâmica com tabela (tarefa 2)
# ---------------------------------------------------------------------------
def _preencher(mapa, contador):
    """Preenche a tabela C de baixo para cima e da direita para a esquerda.

    É um laço duplo comum (sem recursão). Cada casa é calculada UMA vez e
    usa apenas a vizinha da direita (mesma linha, já pronta) e a de baixo
    (linha de baixo, já pronta).
    """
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

            # Fora da grade conta como INF (caso base).
            direita = C[i][j + 1] if j + 1 < n else INF
            baixo = C[i + 1][j] if i + 1 < m else INF
            melhor = min(direita, baixo)

            # INF + número continua INF: casa sem saída fica INF.
            C[i][j] = custo_casa + melhor if melhor != INF else INF
    return C


def tabela(mapa):
    """Devolve a matriz C preenchida (C[i][j] = menor custo de (i, j) até a chegada)."""
    return _preencher(mapa, Contador())


def tabulado(mapa):
    """Menor custo a partir de (0, 0) usando a tabela, ou None se não há rota."""
    C = tabela(mapa)
    return None if C[0][0] == INF else C[0][0]


def contar_celulas(mapa):
    """Monta a tabela e devolve (menor custo, quantidade de células preenchidas)."""
    contador = Contador()
    C = _preencher(mapa, contador)
    custo = None if C[0][0] == INF else C[0][0]
    return custo, contador.total


# ---------------------------------------------------------------------------
# Reconstrução da rota (tarefa 3)
# ---------------------------------------------------------------------------
def reconstruir(C):
    """Devolve a rota ótima como lista de [linha, coluna], ou [] se não há rota.

    Parte de (0, 0) e, a cada passo, vai para a vizinha (direita ou baixo) de
    menor valor na tabela. Como C[i][j] = custo(i, j) + min(direita, baixo),
    a vizinha escolhida sempre continua uma rota ótima. No EMPATE vai para a
    DIREITA (comparação direita <= baixo), que é exatamente a regra de
    desempate: entre as rotas de custo mínimo, fica a que vai para a direita
    no primeiro ponto em que elas diferem.
    """
    if not C or not C[0] or C[0][0] == INF:
        return []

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
    return caminho


# ---------------------------------------------------------------------------
# Função de contrato
# ---------------------------------------------------------------------------
def resolver(entrada):
    """Recebe a entrada e devolve um dicionário de resultado.

    A entrada pode ser o TEXTO JSON (como na Entrega 1) ou o dicionário já
    lido do JSON (como no resolver(dados) da Aula 4). As regras são as mesmas.

    {"status": "ok", "custo": <inteiro>, "caminho": [[0, 0], ..., [m-1, n-1]]}
    {"status": "sem_caminho", "custo": None, "caminho": []}
    {"status": "entrada_invalida", "erro": "<mensagem>"}
    """
    if isinstance(entrada, str):
        try:
            dados = json.loads(entrada)
        except (ValueError, RecursionError) as erro:
            return {"status": "entrada_invalida", "erro": f"JSON mal formado: {erro}"}
    else:
        dados = entrada

    if not isinstance(dados, dict):
        return {"status": "entrada_invalida",
                "erro": "a entrada deve ser um objeto JSON com a chave 'custos'"}
    if "custos" not in dados:
        return {"status": "entrada_invalida", "erro": "falta a chave 'custos'"}

    mensagem = validar(dados["custos"])
    if mensagem is not None:
        return {"status": "entrada_invalida", "erro": mensagem}

    C = tabela(dados["custos"])
    if C[0][0] == INF:
        return {"status": "sem_caminho", "custo": None, "caminho": []}
    return {"status": "ok", "custo": C[0][0], "caminho": reconstruir(C)}
