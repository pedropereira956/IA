import heapq

def uniform_cost_search(grafo, origem, destino):
    """
    Uniform Cost Search (UCS)
    - Procura o caminho de menor custo com base em pesos ('distancia' ou 'length').
    - Funciona com grafos networkx ou com atributo .grafo.
    """
    if hasattr(grafo, "grafo"):
        grafo = grafo.grafo

    fronteira = [(0, origem, [origem])]
    visitados = set()

    while fronteira:
        custo, atual, caminho = heapq.heappop(fronteira)

        if atual == destino:
            return custo, caminho

        if atual not in visitados:
            visitados.add(atual)

            for vizinho in grafo.neighbors(atual):
                # Nos grafos do osmnx o peso vem em 'length'
                if isinstance(grafo[atual][vizinho], dict):
                    # MultiGraph tem índices de arestas 0, 1, 2...
                    dist = list(grafo[atual][vizinho].values())[0].get("length", 1)
                else:
                    dist = 1

                if vizinho not in visitados:
                    heapq.heappush(fronteira, (custo + dist, vizinho, caminho + [vizinho]))

    return float("inf"), None
