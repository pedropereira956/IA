import osmnx as ox
import networkx as nx

class Cidade:
    def __init__(self, nome, centro, dist=3000):
        self.nome = nome
        self.grafo = ox.graph_from_point(centro, dist=dist, network_type="drive").to_undirected()

    def distancia(self, origem, destino):
        try:
            return nx.shortest_path_length(self.grafo, origem, destino, weight="length")
        except nx.NetworkXNoPath:
            return float("inf")

    def caminho(self, origem, destino):
        try:
            return nx.shortest_path(self.grafo, origem, destino, weight="length")
        except nx.NetworkXNoPath:
            return None

    def __repr__(self):
        return f"Cidade({self.nome}, {len(self.grafo.nodes)} nós, {len(self.grafo.edges)} ligações)"
