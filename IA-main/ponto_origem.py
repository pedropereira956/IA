import random

def gerar_origens_aleatorias(cidade, n_origens=3):
    """
    Gera N origens aleatórias dentro do grafo da cidade (OSMnx).
    Retorna:
      - lista de coordenadas [[lon, lat], ...]
      - lista de nós correspondentes no grafo
    """
    # Obter todos os nós do grafo
    todos_nos = list(cidade.nodes)

    # Escolher N nós aleatórios sem repetição
    origens_nos = random.sample(todos_nos, n_origens)
    origens_coords = []

    # Obter as coordenadas (lon, lat) de cada nó
    for no in origens_nos:
        dados = cidade.nodes[no]
        lon, lat = dados["x"], dados["y"]
        origens_coords.append([lon, lat])

    return origens_coords, origens_nos