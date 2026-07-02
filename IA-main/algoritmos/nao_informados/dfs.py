def dfs(cidade, start_node, goal_node):
    """
    Busca em Profundidade (Depth-First Search) para encontrar um caminho para o objetivo.
    
    Retorna: (custo_em_passos, caminho_lista_de_nos) ou (None, None)
    """
    G = cidade.grafo
    
    # Se o nó de início é o nó objetivo
    if start_node == goal_node:
        return 0, [start_node]
    
    # Pilha de nós a explorar (LIFO)
    stack = [start_node]
    
    # Dicionário para rastrear os pais e reconstruir o caminho
    came_from = {start_node: None}
    
    # Conjunto para nós visitados (para evitar ciclos e reexploração)
    visited = {start_node}
    
    while stack:
        current_node = stack.pop()

        # Usar neighbors do grafo real
        for neighbor in G.neighbors(current_node):
            if neighbor not in visited:
                visited.add(neighbor)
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
                
                stack.append(neighbor)

    # Objetivo não alcançado
    return None, None