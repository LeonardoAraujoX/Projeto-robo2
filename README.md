# Projeto do Robô — Entrega 2 (Grupo 03)

Programa em Python que encontra a **rota mais barata** de um robô em uma grade
usando **programação dinâmica com tabela** (bottom-up, sem recursão), devolve a
**lista de coordenadas da rota** e compara o trabalho com a recursão pura da
Entrega 1.

Integrantes: Leonardo Lucas Braz Araújo, Carlos Adrians Araújo Damacena e
Matheus Pinto Clemente.

## Arquivos

```
projeto_robo/
├── __init__.py
├── robo.py           ← validar, tabela, tabulado, reconstruir, resolver
│                       (+ recursivo, guloso e contar_chamadas da Entrega 1, contar_celulas)
└── medicao.py        ← medição de chamadas, células e tempos (tarefa 5)
tests/
└── test_robo.py      ← 29 testes automáticos (unittest)
relatorio/
└── gerar_relatorio.py ← gera entrega/entrega2_grupo03.pdf executando o código
entrega/
├── entrega2_grupo03.pdf ← relatório
└── entrega2_grupo03.zip ← código para enviar
main.py               ← demonstração pela linha de comando
empacotar.py          ← gera o .zip
```

## Como executar

Requer Python 3.10 ou mais novo. O código não usa bibliotecas externas (só o
gerador do relatório usa `reportlab`). No Windows, se `python` não funcionar,
use `py`.

```bash
python main.py                 # demonstração completa
python main.py --medir         # só a medição da tarefa 5
python main.py '{\"custos\": [[1, 1], [1, 1]]}'
python -m unittest discover -s tests -v
python relatorio/gerar_relatorio.py   # (pip install reportlab)
python empacotar.py
```

O resultado esperado dos testes termina com `Ran 29 tests` e `OK`.

## Contrato

| Situação | Saída de `resolver(entrada)` |
|---|---|
| Existe rota | `{"status": "ok", "custo": 11, "caminho": [[0, 0], [1, 0], [2, 0], [2, 1], [2, 2], [3, 2], [3, 3], [3, 4]]}` |
| Entrada válida, sem rota | `{"status": "sem_caminho", "custo": null, "caminho": []}` |
| Entrada inválida | `{"status": "entrada_invalida", "erro": "mensagem"}` |

Empate: entre rotas de mesmo custo mínimo, vence a que vai para a **direita** no
primeiro ponto em que elas diferem.

---

## Explicação do código (para a apresentação)

### As cinco perguntas
- **Estado:** `C[i][j]` = menor custo de `(i, j)` até a chegada (∞ se não há rota).
- **Recorrência:** `C[i][j] = custo[i][j] + min(C[i][j+1], C[i+1][j])`.
- **Casos base:** chegada = o próprio custo; obstáculo = ∞; fora da grade = ∞.
- **Ordem:** linhas de baixo para cima, colunas da direita para a esquerda —
  assim a casa da direita e a de baixo já estão prontas.
- **Reconstrução:** de `(0, 0)`, anda para a vizinha de menor `C`, direita no
  empate (`direita <= baixo`), até a chegada.
- **Custo:** `m · n` células × trabalho constante = **O(m · n)** de tempo e memória.

### `tabela(mapa)` e `tabulado(mapa)`
Dois laços `for` (sem recursão) preenchem a matriz `C`. `tabulado` devolve
`C[0][0]`, ou `None` quando é ∞.

Tabela da grade do exemplo (X = obstáculo, ∞ = sem rota):

```
Custos               Tabela C
 2  1  9  9  9       11 15 14 22 21
 3  X  1  1  9        9  ∞  5 13 12
 1  1  1  X  2        6  5  4  ∞  3
 9  9  1  1  1       21 12  3  2  1
```

Casa (1, 2): o guloso via 1 (direita) contra 1 (baixo), empate, e ia para a
direita. A tabela vê `C(1,3) = 13` contra `C(2,2) = 4` e desce.

### `reconstruir(C)` e `resolver(entrada)`
`reconstruir` segue a tabela a partir de `(0, 0)`. `resolver` aceita o texto
JSON ou o dicionário já lido (como o `resolver(dados)` da Aula 4), valida com as
mesmas regras da Entrega 1, monta a tabela e devolve o contrato. O ∞
nunca sai de `resolver`: vira `None`/`null`.

### Testes
- Casos do professor e do grupo da Entrega 1, agora conferindo `caminho`.
- Desempate: os dois do enunciado + três do grupo (com empate e obstáculos).
- Validação cruzada: 300 grades aleatórias até 5×5 (semente 2026) — `tabulado`
  bate com `recursivo`, o caminho segue as regras, soma o custo ótimo e é
  igual ao escolhido por uma força bruta com a regra de desempate.
- Medição: chamadas da recursão (9, 19, 923, 184.755, 10) e células da tabela
  (sempre `m · n`, até 200×200); verificação de que não há recursão.

### Medição (tarefa 5)

| Grade | 2×3 | 3×3 | 6×6 | 10×10 | 1×10 | 20×20 | 50×50 | 200×200 | Exemplo |
|---|---|---|---|---|---|---|---|---|---|
| Chamadas (recursão) | 9 | 19 | 923 | 184.755 | 10 | — | — | — | 43 |
| Células (tabela) | 6 | 9 | 36 | 100 | 10 | 400 | 2.500 | 40.000 | 20 |

A recursão visita cada casa uma vez por rota que chega nela (cresce
exponencialmente nas grades quadradas); a tabela calcula cada casa uma vez. Na
1×10 só há uma rota, então não há repetição e os dois fazem 10.
