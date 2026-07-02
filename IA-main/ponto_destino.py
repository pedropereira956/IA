import random

def gerar_destinos_aleatorios(cidade, n_destinos=3):
    """
    Gera N destinos aleatórios dentro do grafo da cidade (OSMnx).
    Retorna:
      - lista de coordenadas [[lon, lat], ...]
      - lista de nós correspondentes no grafo
    """
    todos_nos = list(cidade.nodes)
    destinos_nos = random.sample(todos_nos, n_destinos)
    destinos_coords = []

    for no in destinos_nos:
        dados = cidade.nodes[no]
        lon, lat = dados["x"], dados["y"]
        destinos_coords.append([lon, lat])

    return destinos_coords, destinos_nos