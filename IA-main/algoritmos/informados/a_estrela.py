import heapq
import math

def heuristica(grafo, atual, destino):
    """
    Heurística baseada na distância euclidiana entre coordenadas (x, y).
    Funciona com grafos do osmnx (que têm 'x' e 'y' nos nós).
    """
    try:
        lat1, lon1 = grafo.nodes[atual]["y"], grafo.nodes[atual]["x"]
        lat2, lon2 = grafo.nodes[destino]["y"], grafo.nodes[destino]["x"]
        return math.sqrt((lat1 - lat2) ** 2 + (lon1 - lon2) ** 2)
    except KeyError:
        return 0

def a_estrela(grafo, origem, destino):
    """
    Algoritmo A* (A Estrela)
    - Usa custo real + heurística para encontrar o caminho ótimo.
    - Compatível com networkx e com classe Cidade.
    """
    if hasattr(grafo, "grafo"):
        grafo = grafo.grafo

    fronteira = [(0, origem, [origem])]
    custos = {origem: 0}
    visitados = set()

    while fronteira:
        _, atual, caminho = heapq.heappop(fronteira)

        if atual == destino:
            return custos[atual], caminho

        if atual in visitados:
            continue
        visitados.add(atual)

        for vizinho in grafo.neighbors(atual):
            if isinstance(grafo[atual][vizinho], dict):
                dist = list(grafo[atual][vizinho].values())[0].get("length", 1)
            else:
                dist = 1

            novo_custo = custos[atual] + dist

            if vizinho not in custos or novo_custo < custos[vizinho]:
                custos[vizinho] = novo_custo
                prioridade = novo_custo + heuristica(grafo, vizinho, destino)
                heapq.heappush(fronteira, (prioridade, vizinho, caminho + [vizinho]))

    return float("inf"), None
