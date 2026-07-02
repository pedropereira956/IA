from carro import Veiculo 
from algoritmos.nao_informados.bfs import bfs
from algoritmos.nao_informados.dfs import dfs
from algoritmos.nao_informados.custo_uniforme import uniform_cost_search
from algoritmos.informados.a_estrela import a_estrela

class Pedido:
    def __init__(self, id, origem, destino, num_passageiros, horario=0, prioridade=1, pref_ambiental="qualquer"):
        self.id = id
        self.origem = origem
        self.destino = destino
        self.num_passageiros = num_passageiros
        self.horario = horario
        self.prioridade = prioridade
        self.pref_ambiental = pref_ambiental
        self.estado = "pendente"
        self.veiculo_atribuido = None

        self.tempo_criacao = horario          # Tempo em que o pedido foi gerado na simulação (tempo_atual)
        self.tempo_atribuicao = None          # Tempo em que o veículo foi atribuído
        self.tempo_inicio_viagem = None       # Tempo em que o veículo chegou à origem do cliente (começa a viagem)
        self.tempo_conclusao = None           # Tempo em que o veículo chega ao destino final (fim da viagem)

        self.dist_ate_cliente = 0.0           # Empty miles (km percorridos sem passageiros)
        self.dist_cliente = 0.0               # Distância da viagem do cliente (com passageiros)
        self.custo_total = 0.0                # Custo final calculado (usado para avaliação)
        self.emissao_co2 = 0.0                # Emissões estimadas

    def atribuir_veiculo(self, veiculo, tempo_atribuicao, dist_vm_km, dist_cd_km, custo, emissoes):
        self.veiculo_atribuido = veiculo
        self.estado = "em transporte"
        self.tempo_atribuicao = tempo_atribuicao
        self.dist_ate_cliente = dist_vm_km
        self.dist_cliente = dist_cd_km
        self.custo_total = custo
        self.emissao_co2 = emissoes

    def concluir(self, tempo_conclusao):
        self.estado = "concluido"
        self.tempo_conclusao = tempo_conclusao

    def __repr__(self):
        return (f"Pedido(id = {self.id}, origem = {self.origem}, destino = {self.destino}, "
                f"passageiros = {self.num_passageiros}, prioridade = {self.prioridade}, "
                f"estado = {self.estado})")

# ============================================
# Função global: atribuir pedido a um veículo
# ============================================

CO2_COMBUSTION_FACTOR = 0.18 

def atribuir_pedido(pedido, veiculos, cidade, algoritmo="a*", estacoes_recarga=None, estacoes_combustao=None, tempo_atual = 0):
    """
    Atribui o pedido ao veículo mais adequado, considerando:
    - Distância total (veículo → cliente + cliente → destino)
    - Custo do tipo táxi (distância + tempo + poluição)
    - Autonomia e disponibilidade
    - O veículo é marcado como indisponível até 'tempo_livre'.
    """

    melhor_veiculo = None
    menor_custo_total = float("inf")
    melhor_caminho = None
    explicacoes = []  # mensagens para quando não há veículo adequado

    ESCALA = 500.0  # fator para aumentar distâncias (escala artificial)
    VELOCIDADE_PADRAO = 40  # km/h padrão urbana

    algoritmos_procura = {
        "a*": a_estrela,
        "ucs": uniform_cost_search,
        "bfs": bfs,
        "dfs": dfs,
    }

    # Seleciona a função de procura ou usa A* como fallback
    search_fn = algoritmos_procura.get(algoritmo.lower(), a_estrela)

    for v in veiculos:
        # Ignorar veículos indisponíveis
        if not v.disponivel:
            tempo_restante = max(0.0, v.tempo_livre - tempo_atual)
             
            explicacoes.append(
                f"Veículo {v.id} ({v.tipo}) está ocupado (Restam {tempo_restante:.1f}s)."
            ) # Corrigido para mostrar o tempo restante
            continue

        # Ignorar veículos sem capacidade suficiente
        if v.capacidade < pedido.num_passageiros:
            explicacoes.append(f"Veículo {v.id} ({v.tipo}) não tem capacidade suficiente.")
            continue

        # -------------------------------
        # Calcular distâncias com o algoritmo selecionado
        # -------------------------------
        try:
            # NOVO: Usar a função de procura escolhida
            dist_vm_m, caminho_vm = search_fn(cidade, v.localizacao, pedido.origem)  # veiculo -> cliente
            dist_cd_m, caminho_cd = search_fn(cidade, pedido.origem, pedido.destino)  # cliente -> destino
        except Exception as e:
            # Nota: Se BFS ou DFS for usado, a "distância" será o custo da aresta/profundidade, 
            # não a distância real. Isto é uma limitação dos algoritmos não informados.
            print(f"❌ Erro ao calcular caminho para veículo {v.id} usando {algoritmo.upper()}: {e}")
            continue

        # Converter metros para quilómetros e aplicar escala
        dist_vm_km = (dist_vm_m / 1000) * ESCALA
        dist_cd_km = (dist_cd_m / 1000) * ESCALA
        dist_total_km = dist_vm_km + dist_cd_km

        # ================================
        # Verificação de autonomia
        # ================================
        if dist_total_km > v.autonomia_atual:
            # -------------------------------
            # Caso 1: VEÍCULO ELÉTRICO
            # -------------------------------
            if v.tipo == "eletrico":
                lista_est = estacoes_recarga # Esta lista é agora 'nos_recarga' (IDs de nós)
                estacao_mais_proxima_no, dist_ate_estacao_m = None, float("inf")

                for no_est in (lista_est or []): # <--- Itera diretamente sobre o ID do nó
                    try:
                        dist_temp, _ = a_estrela(cidade, v.localizacao, no_est) # <--- Usa ID do nó
                    except Exception:
                        continue
                    if dist_temp < dist_ate_estacao_m:
                        dist_ate_estacao_m = dist_temp
                        estacao_mais_proxima_no = no_est # <--- Armazena o ID do nó

                dist_ate_estacao_km = dist_ate_estacao_m / 1000

                if estacao_mais_proxima_no and dist_ate_estacao_km <= v.autonomia_atual:
                    print(f"🔋 Veículo {v.id} ({v.tipo}) não tem autonomia suficiente "
                        f"({v.autonomia_atual:.1f} km disponíveis, precisa de {dist_total_km:.1f})")
                    print(f"   👉 Vai recarregar antes! Dirigindo-se à estação mais próxima ({dist_ate_estacao_km:.1f} km)...")

                    # Simular deslocação até à estação
                    v.autonomia_atual -= dist_ate_estacao_km
                    v.localizacao = estacao_mais_proxima_no # <--- Usa ID do nó

                    # Recarregar completamente
                    v.recarregar()

                    print(f"   ⚡ Veículo {v.id} recarregado para {v.autonomia_atual:.1f} km. Retomando pedido.\n")
                else:
                    deficit = dist_total_km - v.autonomia_atual
                    explicacoes.append(
                        f"Veículo {v.id} ({v.tipo}) não tem autonomia suficiente "
                        f"({v.autonomia_atual:.1f} km disponíveis, precisa de {dist_total_km:.1f} km — faltam {deficit:.1f} km)."
                    )
                    continue

            # -------------------------------
            # Caso 2: VEÍCULO A COMBUSTÃO
            # -------------------------------
            elif v.tipo == "combustao":
                estacao_mais_proxima, dist_ate_estacao_m = None, float("inf")

                for est in estacoes_combustao:
                    try:
                        dist_temp, _ = a_estrela(cidade, v.localizacao, est)
                    except Exception:
                        continue
                    if dist_temp < dist_ate_estacao_m:
                        dist_ate_estacao_m = dist_temp
                        estacao_mais_proxima = est

                dist_ate_estacao_km = dist_ate_estacao_m / 1000

                if estacao_mais_proxima and dist_ate_estacao_km <= v.autonomia_atual:
                    print(f"⛽ Veículo {v.id} ({v.tipo}) não tem autonomia suficiente "
                        f"({v.autonomia_atual:.1f} km disponíveis, precisa de {dist_total_km:.1f})")
                    print(f"   👉 Vai reabastecer antes! Dirigindo-se à estação mais próxima ({dist_ate_estacao_km:.1f} km)...")

                    v.autonomia_atual -= dist_ate_estacao_km
                    v.localizacao = estacao_mais_proxima

                    v.depositar()  # usa a função correta de abastecimento
                    print(f"   ⛽ Veículo {v.id} reabastecido para {v.autonomia_atual:.1f} km. Retomando pedido.\n")
                else:
                    deficit = dist_total_km - v.autonomia_atual
                    explicacoes.append(
                        f"Veículo {v.id} ({v.tipo}) não tem autonomia suficiente "
                        f"({v.autonomia_atual:.1f} km disponíveis, precisa de {dist_total_km:.1f} km — faltam {deficit:.1f} km)."
                    )
                    continue

            # -------------------------------
            # Caso 3: OUTROS TIPOS (se existirem)
            # -------------------------------
            else:
                deficit = dist_total_km - v.autonomia_atual
                explicacoes.append(
                    f"Veículo {v.id} ({v.tipo}) não tem autonomia suficiente "
                    f"({v.autonomia_atual:.1f} km disponíveis, precisa de {dist_total_km:.1f} km — faltam {deficit:.1f} km)."
                )
                continue

        # -------------------------------
        # Calcular custo do tipo táxi
        # -------------------------------
        tempo_min = (dist_total_km / v.velocidade_media) * 60  # tempo total estimado
        
        # 1. Penalização Ambiental (CO2): Apenas para veículos a combustão
        emissao_km = CO2_COMBUSTION_FACTOR if v.tipo == "combustao" else 0.0
        emissao_total_g = emissao_km * dist_total_km * 1000 # em gramas

        # 2. Custo Financeiro/Operacional:
        custo_financeiro = (
            v.tarifa_base +
            dist_cd_km * v.custo_km +             # Custo da viagem do cliente (passageiros a bordo)
            dist_vm_km * (v.custo_km * 0.5) +     # Custo de EMPTY MILES (apenas metade do custo por km)
            tempo_min * v.custo_tempo             # Custo de tempo total
        )

        # 3. Custo Total (Função de Fitness): Custo Financeiro + Penalização de CO2
        PENALIDADE_AMBIENTAL_EURO = (emissao_total_g / 1000) * 0.10 
        
        custo_real = custo_financeiro + PENALIDADE_AMBIENTAL_EURO

        # -------------------------------
        # Escolher o veículo com menor custo total
        # -------------------------------
        if custo_real < menor_custo_total:
            menor_custo_total = custo_real
            melhor_veiculo = v
            melhor_caminho = caminho_vm + caminho_cd[1:]  # concatenar caminhos

            # Guardar os valores calculados para a atribuição final
            dados_atribuicao = {
                'dist_vm': dist_vm_km,
                'dist_cd': dist_cd_km,
                'custo': custo_real,
                'emissoes': emissao_total_g,
                'tempo_min': tempo_min
            }

    # -------------------------------
    # Finalizar atribuição
    # -------------------------------
    if melhor_veiculo:
        print(f"\n Pedido {pedido.id} atribuído ao veículo {melhor_veiculo.id} (Algoritmo: {algoritmo.upper()})")
        print(f"   Empty Miles (até cliente): {dados_atribuicao['dist_vm']:.2f} km")
        print(f"   Distância da viagem (cliente): {dados_atribuicao['dist_cd']:.2f} km")
        print(f"   Custo Estimado (incl. CO2): {dados_atribuicao['custo']:.2f}€")
        print(f"   Emissões Est.: {dados_atribuicao['emissoes']:.2f} g CO2")

        # Atualizar estado do veículo
        dist_total_km = dados_atribuicao['dist_vm'] + dados_atribuicao['dist_cd']
        melhor_veiculo.mover(dist_total_km, pedido.destino)
        melhor_veiculo.disponivel = False

        tempo_total_segundos = dados_atribuicao['tempo_min'] * 60 
        melhor_veiculo.tempo_livre = tempo_atual + tempo_total_segundos

        # NOVO: Chamar o método 'atribuir_veiculo' com todos os dados
        pedido.atribuir_veiculo(
            melhor_veiculo, 
            tempo_atual, 
            dados_atribuicao['dist_vm'], 
            dados_atribuicao['dist_cd'], 
            dados_atribuicao['custo'], 
            dados_atribuicao['emissoes']
        )

        # Adicionar o tempo de chegada à origem do cliente (para métrica de T. Resposta)
        tempo_viagem_ate_cliente_segundos = (dados_atribuicao['dist_vm'] / melhor_veiculo.velocidade_media) * 60 * 60
        pedido.tempo_inicio_viagem = tempo_atual + tempo_viagem_ate_cliente_segundos

        return melhor_veiculo

    # -------------------------------
    # Nenhum veículo adequado
    # -------------------------------
    print(f"\n❌ Nenhum veículo adequado para o pedido {pedido.id}")
    if explicacoes:
        print(" Motivos:")
        for e in explicacoes:
            print(f"  - {e}")
    return None