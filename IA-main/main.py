import osmnx as ox
import webbrowser
import random
import sys
import copy

from carro import Veiculo
from pedido import Pedido, atribuir_pedido
from simulador import simular
from ponto_destino import gerar_destinos_aleatorios
from ponto_origem import gerar_origens_aleatorias
from grafo.iterativo import visualizar_mapa_interativo
from grafo.cidade import Cidade
from grafo.bombas_gasolina import obter_estacoes_fuel

# Algoritmos de procura
from algoritmos.nao_informados.bfs import bfs
from algoritmos.nao_informados.dfs import dfs
from algoritmos.nao_informados.custo_uniforme import uniform_cost_search
from algoritmos.informados.a_estrela import a_estrela


# ===============================
# FUNÇÕES AUXILIARES
# ===============================

def coordenadas_para_no(G, coordenadas):
    """Encontra o nó mais próximo das coordenadas (lat, lon) no grafo."""
    lat, lon = coordenadas[1], coordenadas[0]  # inverter ordem
    return ox.distance.nearest_nodes(G, lon, lat)

def escolher_algoritmo():
    """Permite ao utilizador escolher o algoritmo de procura ou correr a análise comparativa."""
    print("\n==============================================")
    print("      Escolha do Algoritmo de Procura")
    print("==============================================")
    print("1. A* (A-Estrela) - Informado (Otimizado)")
    print("2. UCS (Custo Uniforme) - Não Informado (Otimizado)")
    print("3. BFS (Busca em Largura) - Não Informado (Geral)")
    print("4. DFS (Busca em Profundidade) - Não Informado (Geral)")
    print("5. Teste de Comparação Automático (Corre os 4)")
    print("6. Sair")
    print("==============================================")
    
    while True:
        escolha = input("Insira o número da sua escolha (1-6): ")
        if escolha == '1':
            return "a*"
        elif escolha == '2':
            return "ucs"
        elif escolha == '3':
            return "bfs" 
        elif escolha == '4':
            return "dfs"
        elif escolha == '5':
            return "comparacao"
        elif escolha == '6':
            print("A sair do programa.")
            sys.exit(0)
        else:
            print("Opção inválida. Por favor, insira um número de 1 a 6.")

# ===============================
# NOVA FUNÇÃO: ANÁLISE COMPARATIVA
# ===============================

def executar_analise_comparativa(cidade, frota_base, nos_recarga, nos_combustao):
    """
    Executa a simulação para todos os algoritmos e compara os resultados.
    """
    ALGORITMOS = ["a*", "ucs", "bfs", "dfs"]
    resultados_finais = {}
    
    # Criamos um dummy wrapper, pois a comparação não precisa de visualização
    def dummy_wrapper(G, frota, pedidos_pendentes, auto_refresh=False):
        pass

    print("\n==============================================")
    print("🚀 INICIANDO TESTE DE ANÁLISE COMPARATIVA")
    print("==============================================")

    for alg in ALGORITMOS:
        print(f"\n--- A Correr Simulação para o Algoritmo: {alg.upper()} ---")
        
        # 1. Criar cópias profundas da frota e da cidade para garantir testes independentes
        # ATENÇÃO: Se a classe Cidade não suportar copy.deepcopy, pode ser necessário 
        # criar uma nova instância de Cidade (se for rápido) e da frota.
        frota_teste = copy.deepcopy(frota_base)
        
        # 2. Executar a simulação (sem visualização dinâmica)
        pedidos_finais = simular(
            cidade, frota_teste, 
            nos_recarga, nos_combustao,
            dummy_wrapper, 
            intervalo_pedidos=50, 
            algoritmo=alg
        )
        
        # 3. Gerar o relatório e capturar as métricas (necessário adaptar gerar_relatorio_final)
        # Assumindo que o simulador já imprime o relatório, podemos focar na impressão final
        
        # Nota: Idealmente, 'gerar_relatorio_final' deveria retornar um dicionário com as métricas
        # para fácil comparação. Como ele só imprime, vamos confiar que ele imprime os dados.
        print(f"✅ Simulação {alg.upper()} concluída.")
        
    print("\n\n==============================================")
    print("📈 TESTE DE COMPARAÇÃO CONCLUÍDO - ANALISAR CONSOLA")
    print("==============================================")
    print("Os relatórios individuais para cada algoritmo foram impressos acima.")
    print("Use estes dados para fundamentar o capítulo de 'Análise de Algoritmos' no seu relatório.")



# ===============================
# MAIN
# ===============================

if __name__ == "__main__":

    algoritmo_escolhido = escolher_algoritmo()

    print(f"\nAlgoritmo selecionado: {algoritmo_escolhido.upper()}")


    print("📍 A carregar grafo real de Braga a partir do OpenStreetMap...")

    # Coordenadas aproximadas do centro de Gualtar
    latitude, longitude = 41.5588274, -8.3969801

    # Grafo real apenas num raio de 1000 metros
    cidade = Cidade("Braga", (41.5588274, -8.3969801), dist=3000)

    print(f"✅ Grafo carregado: {len(cidade.grafo.nodes)} nós, {len(cidade.grafo.edges)} arestas")

    # ===============================
    # DEFINIÇÃO DOS PONTOS DO DATASET
    # ===============================
    origem_points, nos_origem = gerar_origens_aleatorias(cidade.grafo, n_origens=10)
    
    end_points, nos_fim = gerar_destinos_aleatorios(cidade.grafo, n_destinos=10)

    estacoes_eletricas, estacoes_combustao = obter_estacoes_fuel(
        center_point=(41.5588274, -8.3969801),
        dist_m=3000
    )

    # Converter coordenadas em nós do grafo
    nos_origem = [coordenadas_para_no(cidade.grafo, op) for op in origem_points]
    nos_fim = [coordenadas_para_no(cidade.grafo, ep) for ep in end_points]
    nos_recarga = [coordenadas_para_no(cidade.grafo, e) for e in estacoes_eletricas]
    nos_combustao = [coordenadas_para_no(cidade.grafo, c) for c in estacoes_combustao]

    print("Nós pedidos:", nos_origem)
    print("Nós finais:", nos_fim)
    print("Nós das estações de recarga:", nos_recarga)

    # ===============================
    # TESTE DE ALGORITMOS DE PROCURA
    # ===============================
    #print("\n--- Teste de Algoritmos no mapa real ---")
    #print("BFS:", bfs(cidade, no_inicio, nos_fim[0]))
    #print("DFS:", dfs(cidade, no_inicio, nos_fim[0]))
    #print("UCS:", uniform_cost_search(cidade, no_inicio, nos_fim[0]))
    #print("A*:", a_estrela(cidade, no_inicio, nos_fim[0]))

    # ===============================
    # CRIAR VEÍCULOS E PEDIDOS
    # ===============================

    # 1. Obter todos os nós disponíveis no grafo
    todos_nos = list(cidade.grafo.nodes)
    
    # 2. Definir o número de veículos na frota
    num_veiculos = 3 
    
    # 3. Escolher N nós iniciais aleatórios (sem repetição) para a frota
    nos_iniciais_frota = random.sample(todos_nos, num_veiculos)

    print("Nós carros:", nos_iniciais_frota)
    
    # 4. Criar os veículos atribuindo uma localização inicial aleatória
    v1 = Veiculo(id=1, tipo="combustao", autonomia_max=600, custo_km=0.4,
                 capacidade=4, localizacao=nos_iniciais_frota[0])
    v2 = Veiculo(id=2, tipo="eletrico", autonomia_max=600, custo_km=0.4,
                 capacidade=4, localizacao=nos_iniciais_frota[1])
    v3 = Veiculo(id=3, tipo="eletrico", autonomia_max=600, custo_km=0.4,
             capacidade=4, localizacao=nos_iniciais_frota[2])
    v3.autonomia_atual = 5 

    frota_base = [v1, v2, v3]

    # -----------------------------------------------------------------
    # MODO DE EXECUÇÃO
    # -----------------------------------------------------------------

    if algoritmo_escolhido == "comparacao":
        # MODO DE TESTE DE COMPARAÇÃO
        executar_analise_comparativa(cidade, frota_base, nos_recarga, nos_combustao)
        
    else:
        # MODO DE SIMULAÇÃO DINÂMICA (Original)
        
        map_filename = "simulacao_braga_dinamica.html"
        start_point_coords = (longitude, latitude) 

        # NOTA: Clonamos a frota base para a simulação dinâmica para não a modificar
        frota_simulacao = copy.deepcopy(frota_base)

        def atualizar_mapa_wrapper(G, frota, pedidos_pendentes, auto_refresh=True):
            """Wrapper que chama a função de visualização com todos os parâmetros estáticos e dinâmicos."""
            visualizar_mapa_interativo(
                cidade, start_point_coords, estacoes_combustao, estacoes_eletricas,
                frota=frota,
                pedidos_pendentes=pedidos_pendentes,
                map_filename=map_filename,
                auto_refresh=auto_refresh
            )

        # Chamada inicial para criar o mapa base
        atualizar_mapa_wrapper(cidade.grafo, frota_simulacao, [])

        print(f"🗺️ O mapa interativo '{map_filename}' abriu no seu browser. Atualize o separador para ver os movimentos.")
        webbrowser.open(map_filename, new=2)

        # SIMULAÇÃO DINÂMICA
        print("\n--- A iniciar simulação dinâmica contínua ---")
        simular(
            cidade, frota_simulacao, 
            nos_recarga, nos_combustao,
            atualizar_mapa_wrapper, 
            intervalo_pedidos=50, 
            algoritmo=algoritmo_escolhido
        )

        atualizar_mapa_wrapper(cidade.grafo, frota_simulacao, [], auto_refresh=False)

        print("\n--- Estado final da frota após simulação ---")
        for v in frota_simulacao:
            print(v)
            
    # Os pedidos de transporte chegam de forma dinâmica ao longo do dia, especificando a
    # localização de origem e o destino, o número de passageiros, o horário pretendido, a
    # prioridade e a preferência ambiental.

    # A tarefa principal é desenvolver uma estratégia inteligente de alocação e gestão de
    # frota, capaz de adaptar-se a condições dinâmicas (como variação de procura, trânsito,
    # disponibilidade de estações de recarga) e de otimizar as operações com base em
    # critérios de custo, tempo de resposta, satisfação do cliente e sustentabilidade
    # ambiental

    # Avaliar a eficiência dos algoritmos com base em métricas quantitativas (tempo médio de resposta ao pedido, taxa de ocupação da frota, custos operacionais totais, emissões de CO2 estimadas, número de pedidos não atendidos ou rejeitados, km percorridos sem passageiros)

    # Simular condições dinâmicas, como mudanças de trânsito que afetam a deslocação, falhas em estações de recarga, entre outros

    # Localização e disponibilidade das estações de recarga
    # Condições de trânsito variáveis ao longo do dia
    # Preferências dos clientes (tempo de espera máximo, preferência ambiental)
    # Distribuição geográfica dos pedidos (zonas centrais vs. periféricas)
    # Priorização de pedidos urgentes ou de clientes premium