import collections

def bfs(cidade, start_node, goal_node):
    """
    Busca em Largura (Breadth-First Search) para encontrar o caminho mais curto em número de nós.
    
    Retorna: (custo_em_passos, caminho_lista_de_nos) ou (None, None)
    """
    G = cidade.grafo
    
    # Se o nó de início é o nó objetivo
    if start_node == goal_node:
        return 0, [start_node]

    # Fila de nós a explorar (FIFO)
    queue = collections.deque([start_node])
    
    # Dicionário para rastrear os pais e reconstruir o caminho
    came_from = {start_node: None}

    while queue:
        current_node = queue.popleft()

        for neighbor in G.neighbors(current_node):
            if neighbor not in came_from:
                came_from[neighbor] = current_node
                
                if neighbor == goal_node:
                    # Caminho encontrado: Reconstruir o caminho
                    path = []
                    node = neighbor
                    while node is not None:
                        path.append(node)
                        node = came_from[node]
                    
                    path.reverse()
                    
                    # Devolve o custo (número de passos) e o caminho
                    return len(path) - 1, path
                
                queue.append(neighbor)

    # Objetivo não alcançado
    return None, None