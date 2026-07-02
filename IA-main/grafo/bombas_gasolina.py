import osmnx as ox

def obter_estacoes_fuel(center_point=(41.5588274, -8.3969801), dist_m=3000):
    """
    Retorna duas listas de coordenadas [[lon, lat], ...]:
      - estacoes_eletricas: pontos de recarga elétrica simulados (índices ímpares)
      - estacoes_combustao: bombas de combustível (índices pares)
    A divisão é determinística e espacialmente mais variada.
    """
    tags = {"amenity": "fuel"}
    gdf = ox.features_from_point(center_point, tags=tags, dist=dist_m)

    coords = []
    if not gdf.empty:
        for _, row in gdf.iterrows():
            geom = row.geometry
            if geom is None:
                continue
            pt = geom.centroid if geom.geom_type != "Point" else geom
            lon, lat = round(pt.x, 7), round(pt.y, 7)
            coords.append([lon, lat])

    seen = set()
    unique_coords = []
    for lon, lat in coords:
        if (lon, lat) not in seen:
            seen.add((lon, lat))
            unique_coords.append([lon, lat])

    if not unique_coords:
        print("⚠️ Nenhuma estação de combustível encontrada na área.")
        return [], []

    # Divisão alternada: pares = combustível, ímpares = elétricos
    estacoes_combustao = [coord for i, coord in enumerate(unique_coords) if i % 2 == 0]
    estacoes_eletricas = [coord for i, coord in enumerate(unique_coords) if i % 2 == 1]

    print(f"🔋 Estações elétricas: {len(estacoes_eletricas)} | ⛽ Estações combustão: {len(estacoes_combustao)} (total {len(unique_coords)})")

    return estacoes_eletricas, estacoes_combustao


