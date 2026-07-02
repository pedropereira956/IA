import osmnx as ox
import folium
from folium.plugins import MarkerCluster
import os # NOVO: Para operações de ficheiros
import tempfile # NOVO: Para criar caminhos temporários

def visualizar_mapa_interativo(cidade, start_point, estacoes_combustao, estacoes_eletricas, frota=None, pedidos_pendentes=None, map_filename="simulacao_braga.html", auto_refresh=True):
    """
    Cria ou atualiza o mapa com pontos estáticos (sempre presentes) e dinâmicos (veículos, pendentes).
    Sobrescreve o ficheiro HTML em cada chamada usando escrita atómica.
    """
    G = cidade.grafo
    
    # CORREÇÃO 1: Usar o nome correto do tileset para evitar falhas
    m = folium.Map(location=[41.5588274, -8.3969801], zoom_start=14, tiles="CartoDB dark_matter")

    # 2. Desenhar o grafo (Estradas)
    nodes, edges = ox.graph_to_gdfs(G)
    
    # Desenhar as arestas (ruas)
    for _, edge in edges.iterrows():
        try:
            locations = [(lat, lon) for lon, lat in edge.geometry.coords]
            
            folium.PolyLine(
                locations=locations,
                weight=0.5,
                color='#666666',
                opacity=0.7
            ).add_to(m)
        except:
            continue
    
    # --- PONTOS ESTÁTICOS ---
    
    # Ponto Inicial (Base)
    folium.Marker(
        location=[start_point[1], start_point[0]], 
        popup='Start Point (Frota)', 
        icon=folium.Icon(color='purple', icon='home')
    ).add_to(m)

    # Estações de Combustão
    mc_combustao = MarkerCluster(name='Bombas').add_to(m)
    for lon, lat in estacoes_combustao:
        folium.Marker(
            location=[lat, lon],
            popup='Bomba de Gasolina',
            icon=folium.Icon(color='darkred', icon='fire', prefix='fa')
        ).add_to(mc_combustao)

    # Estações Elétricas
    mc_eletrica = folium.FeatureGroup(name='Recargas Elétricas').add_to(m)
    for lon, lat in estacoes_eletricas:
        folium.Marker(
            location=[lat, lon],
            popup='Estação de Recarga',
            icon=folium.Icon(color='green', icon='bolt', prefix='fa')
        ).add_to(mc_eletrica)
        
    # --- PONTOS DINÂMICOS (Veículos) ---
    
    # NOVO CLUSTER para garantir que todos os veículos são visíveis
    mc_frota = MarkerCluster(name='Frota de Veículos').add_to(m) 
    veiculo_locations = {}
    
    # 1. Veículos (Frota)
    if frota:
        for v in frota:
            try:
                node_data = G.nodes[v.localizacao]
                lat, lon = node_data['y'], node_data['x']
                veiculo_locations[v.id] = (lat, lon) 
            except KeyError:
                continue

            # Definir ícone e cor
            if v.tipo == "eletrico":
                icon_color = 'blue' if v.disponivel else 'cadetblue'
                icon_name = 'car-battery'   # ← NOVO ÍCONE
            else:
                icon_color = 'orange' if v.disponivel else 'cadetblue'
                icon_name = 'car'
            
            status = "LIVRE" if v.disponivel else f"OCUPADO (Livre em {int(v.tempo_livre/60)} min)"
            
            # Adicionar marcador do VEÍCULO ao cluster da frota
            folium.Marker(
                location=[lat, lon],
                popup=f"Veículo {v.id} ({v.tipo.capitalize()}) - {status} | Autonomia: {v.autonomia_atual:.1f} km",
                icon=folium.Icon(color=icon_color, icon=icon_name, prefix='fa')
            ).add_to(mc_frota)

            # Lógica de pedidos removida
            
    # Adicionar Layer Control para ligar/desligar camadas
    folium.LayerControl().add_to(m)

    # Escrita Atómica
    tmp_path = os.path.join(tempfile.gettempdir(), map_filename + '.tmp')

    # 1. Salvar o mapa no ficheiro temporário
    m.save(tmp_path)
    
    # 2. Ler o conteúdo do HTML
    with open(tmp_path, 'r', encoding='utf-8') as f:
        html_content = f.read()

    # 3. Definir o CSS de fundo escuro (para transição suave)
    dark_css = '<style>body { background-color: #000000; margin: 0; padding: 0; }</style>'
    
    injection_content = dark_css

    # INJEÇÃO CONDICIONAL DO REFRESH
    if auto_refresh: # <--- SÓ INJETA SE FOR TRUE
        injection_content += '\n<meta http-equiv="refresh" content="1">'

    # Encontrar a tag de fecho da cabeça e injetar o conteúdo antes dela
    modified_html_content = html_content.replace('</head>', f'{injection_content}\n</head>')

    # 4. Escrever o conteúdo modificado de volta para o ficheiro temporário
    with open(tmp_path, 'w', encoding='utf-8') as f:
        f.write(modified_html_content)

    # 5. Renomear/mover o ficheiro temporário para o destino final (operação atómica)
    os.rename(tmp_path, map_filename)
    
    return m