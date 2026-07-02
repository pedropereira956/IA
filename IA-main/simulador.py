import random
import time
from pedido import Pedido, atribuir_pedido
from algoritmos.informados.a_estrela import a_estrela


# ==========================================================
# 🔍 Funções auxiliares: encontrar estação mais próxima
# ==========================================================
def encontrar_estacao_recarga_mais_proxima(veiculo, cidade, nos_recarga):
    """Devolve a estação de recarga mais próxima (menor distância A*)."""
    menor_distancia = float("inf")
    melhor_estacao = None

    for est in nos_recarga:
        try:
            distancia, _ = a_estrela(cidade, veiculo.localizacao, est)
        except Exception:
            continue
        if distancia < menor_distancia:
            menor_distancia = distancia
            melhor_estacao = est

    return melhor_estacao, menor_distancia

def encontrar_bomba_gasolina_mais_proxima(veiculo, cidade, nos_combustao):
    """Devolve a bomba de gasolina mais próxima (menor distância A*)."""
    menor_distancia = float("inf")
    melhor_estacao = None

    for est in nos_combustao:
        try:
            distancia, _ = a_estrela(cidade, veiculo.localizacao, est)
        except Exception:
            continue
        if distancia < menor_distancia:
            menor_distancia = distancia
            melhor_estacao = est

    return melhor_estacao, menor_distancia

# ==========================================================
# 📊 NOVA FUNÇÃO: Geração de Relatório
# ==========================================================
def gerar_relatorio_final(pedidos, frota, tempo_total_simulacao, algoritmo):
    """Calcula e imprime as métricas de desempenho no final da simulação."""
    pedidos_concluidos = [p for p in pedidos if p.estado == "concluido"]
    total_pedidos = len(pedidos)
    num_concluidos = len(pedidos_concluidos)
    num_rejeitados = total_pedidos - num_concluidos

    if not pedidos_concluidos:
        print("\n--- RELATÓRIO FINAL ---")
        print(f"Algoritmo: {algoritmo.upper()}")
        print("Nenhum pedido foi concluído. Não há métricas para apresentar.")
        return

    # 1. Métricas de Custo e Emissões
    custo_total = sum(p.custo_total for p in pedidos_concluidos)
    emissao_total = sum(p.emissao_co2 for p in pedidos_concluidos)
    dist_empty_total = sum(p.dist_ate_cliente for p in pedidos_concluidos)

    # 2. Métricas de Tempo
    tempos_resposta = [p.tempo_inicio_viagem - p.tempo_criacao for p in pedidos_concluidos if p.tempo_inicio_viagem is not None]
    tempos_missao = [p.tempo_conclusao - p.tempo_criacao for p in pedidos_concluidos if p.tempo_conclusao is not None]

    tempo_resposta_medio = sum(tempos_resposta) / len(tempos_resposta) if tempos_resposta else 0
    tempo_missao_medio = sum(tempos_missao) / len(tempos_missao) if tempos_missao else 0
    
    # 3. Taxa de Ocupação da Frota
    tempo_frota_ocupada = sum(v.tempo_total_ocupado for v in frota) 
    tempo_maximo_possivel = len(frota) * tempo_total_simulacao
    taxa_ocupacao = (tempo_frota_ocupada / tempo_maximo_possivel) * 100 if tempo_maximo_possivel > 0 else 0

    print("\n==================================================")
    print("           📊 RELATÓRIO FINAL DA SIMULAÇÃO")
    print(f"==================================================")
    print(f"Algoritmo Utilizado: {algoritmo.upper()}")
    print(f"Tempo Total de Simulação: {tempo_total_simulacao} segundos")
    print("-" * 50)
    print(f"Pedidos Gerados: {total_pedidos}")
    print(f"Pedidos Concluídos: {num_concluidos}")
    print(f"Pedidos Não Atribuídos/Rejeitados: {num_rejeitados}")
    print("-" * 50)
    print(f"Custo Operacional Total: {custo_total:.2f} €")
    print(f"Emissões Totais (Combustão): {emissao_total / 1000:.2f} kg CO2")
    print(f"Total Empty Miles (sem passageiros): {dist_empty_total:.2f} km")
    print("-" * 50)
    print(f"Tempo Médio de Resposta (Criação -> Início): {tempo_resposta_medio:.1f} s")
    print(f"Tempo Médio de Missão (Total): {tempo_missao_medio:.1f} s")
    print(f"Taxa de Ocupação Média da Frota: {taxa_ocupacao:.2f} %")
    print("==================================================")

# ==========================================================
# 🧩 Função principal de simulação
# ==========================================================
def simular(cidade, frota, nos_recarga, nos_combustao, update_mapa_fn, intervalo_pedidos=50, algoritmo="a*"):
    """
    Simula o funcionamento da frota durante um certo tempo.
    """
    tempo_atual = 0
    pedidos = []
    pedidos_pendentes = []
    id_pedido = 1

    # Inicializar contador de tempo ocupado nos veículos
    for v in frota:
        # ATENÇÃO: É NECESSÁRIO ADICIONAR ESTE ATRIBUTO À CLASSE VEICULO em projeto/carro.py
        v.tempo_total_ocupado = 0
        v.tarefa_atual = None
    
    # Definir o limite de pedidos a gerar
    MAX_PEDIDOS = 4 

    print("\n🚦 Início da simulação...")

    # Condição de paragem: Continua enquanto houver pedidos para gerar, pendentes, ou veículos ocupados.
    while id_pedido <= MAX_PEDIDOS or pedidos_pendentes or any(v.disponivel == False for v in frota):
        
        # Calcular pedidos em execução e em espera
        pedidos_execucao = sum(1 for p in pedidos if p.estado == "em transporte")
        pedidos_em_espera = len(pedidos_pendentes)
        
        print(f"\n==================================================")
        print(f"🕒 Ciclo de Simulação: Tempo {tempo_atual}s")
        print(f"Pedidos em Execução: {pedidos_execucao}")
        print(f"Pedidos em Espera (Pendentes): {pedidos_em_espera}")
        print(f"==================================================")

        # ========================================
        # 1. ATUALIZAR ESTADO DOS VEÍCULOS (FINISH TRIPS)
        # ========================================

        # Verificar se algum veículo terminou a viagem
        for v in frota:
            if not v.disponivel and v.tempo_livre <= tempo_atual:
    
                # CÁLCULO DA MÉTRICA DE TEMPO OCUPADO
                tempo_ocupado_neste_ciclo = v.tempo_livre - (tempo_atual - intervalo_pedidos)
                v.tempo_total_ocupado += max(0, tempo_ocupado_neste_ciclo)

                v.disponivel = True
            
                # Verificar e concluir pedido se a tarefa era um transporte
                if hasattr(v, 'tarefa_atual') and v.tarefa_atual == "pedido":
                    pedido_concluido = next((p for p in pedidos if p.estado == "em transporte" and p.veiculo_atribuido and p.veiculo_atribuido.id == v.id), None)
                    if pedido_concluido:
                        pedido_concluido.concluir(tempo_atual) 
                        print(f"🎉 Veículo {v.id} libertado no nó {v.localizacao}. ✅ Pedido {pedido_concluido.id} concluído.")
                    
                    v.tarefa_atual = None
                
                # Se a tarefa era de recarga/abastecimento (limpar o status)
                elif hasattr(v, 'tarefa_atual') and (v.tarefa_atual == "recarga" or v.tarefa_atual == "abastecimento"):
                    print(f"🎉 Veículo {v.id} libertado no nó {v.localizacao}. ✅ Concluiu tarefa de {v.tarefa_atual}.")
                    v.tarefa_atual = None
                
        # ========================================
        # 2. TENTAR ATRIBUIR PEDIDOS PENDENTES
        # ========================================
        if pedidos_pendentes:
            print(f"⏳ A processar {len(pedidos_pendentes)} pedidos pendentes...")
            
            pedidos_reprocessar = pedidos_pendentes[:]
            pedidos_pendentes = []
            
            for pedido in pedidos_reprocessar:
                veiculo_atribuido = atribuir_pedido(pedido, frota, cidade, algoritmo, nos_recarga, nos_combustao, tempo_atual=tempo_atual)
                
                if veiculo_atribuido:
                    veiculo_atribuido.tarefa_atual = "pedido"
                    print(f"✅ Pedido {pedido.id} (Pendente) atribuído ao veículo {veiculo_atribuido.id}.")
                else:
                    pedidos_pendentes.append(pedido)

        
        # ========================================
        # 3. GERAR NOVO PEDIDO ALEATÓRIO
        # ========================================
        if id_pedido <= MAX_PEDIDOS:
                
            # Gerar novo pedido aleatório
            origem = random.choice(list(cidade.grafo.nodes))
            destino = random.choice(list(cidade.grafo.nodes))
            while destino == origem:
                destino = random.choice(list(cidade.grafo.nodes))

            ESCALA = 500.0

            # Calcular distância real entre origem e destino com A*
            dist_m, _ = a_estrela(cidade, origem, destino)
            dist_km = (dist_m / 1000.0) * ESCALA

            # Estimar tempo com base na velocidade média
            velocidade_media = 100000  # km/h padrão urbano
            tempo_min = (dist_km / velocidade_media) * 60

            # Criar o pedido
            pedido = Pedido(id_pedido, origem, destino, num_passageiros=random.randint(1, 4), horario=tempo_atual)
            pedidos.append(pedido)

            # Mostrar info do pedido
            print(f"\n🆕 Tempo {tempo_atual}s: Novo Pedido {id_pedido} criado ({origem} -> {destino}).")

            # Atribuir pedido ao veículo mais adequado, passando o tempo atual!
            veiculo_atribuido = atribuir_pedido(pedido, frota, cidade, algoritmo, nos_recarga, nos_combustao, tempo_atual=tempo_atual)

            if not veiculo_atribuido:
                pedidos_pendentes.append(pedido)
                print(f"⚠️ Pedido {pedido.id} não atribuído. {len(pedidos_pendentes)} pedidos na fila de espera.")
            else:
                veiculo_atribuido.tarefa_atual = "pedido"

            id_pedido += 1

        # ========================================
        # 4. VERIFICAR SE ALGUM VEÍCULO LIVRE PRECISA RECARREGAR
        # ========================================
        for v in frota:
            if v.disponivel: # Apenas veículos disponíveis podem ir recarregar
                
                # Lógica para veículos elétricos
                if v.tipo == "eletrico" and v.precisa_recarregar():
                    estacao, distancia = encontrar_estacao_recarga_mais_proxima(v, cidade, nos_recarga)
                    distancia_km = distancia / 1000.0
                    if estacao and distancia_km < v.autonomia_atual:
                        
                        no_destino = estacao
                        # Mover e recarregar
                        v.mover(distancia_km, no_destino)
                        v.recarregar()
                        
                        # Simular tempo de deslocação e recarga
                        tempo_gasto_min = (distancia_km / v.velocidade_media) * 60 
                        tempo_total_recarga_segundos = int(tempo_gasto_min * 60 + 600)
                        v.disponivel = False
                        v.tempo_livre = tempo_atual + tempo_total_recarga_segundos
                        v.tarefa_atual = "recarga" 
                        print(f"🔋 Veículo {v.id} ({v.tipo}) foi recarregar na estação {estacao}. Livre em {v.tempo_livre}s.")
                    elif not estacao:
                         print(f"⚠️ Veículo {v.id} ({v.tipo}) precisa recarregar mas NÃO HÁ ESTAÇÃO acessível.")
                    elif estacao and distancia_km >= v.autonomia_atual:
                         print(f"⚠️ Veículo {v.id} ({v.tipo}) precisa recarregar mas a AUTONOMIA É INSUFICIENTE ({v.autonomia_atual:.2f}km) para chegar à estação mais próxima ({distancia_km:.2f}km).")
                         
                # Lógica para veículos a combustão
                elif v.tipo == "combustao" and v.precisa_depositar():
                    bomba, distancia = encontrar_bomba_gasolina_mais_proxima(v, cidade, nos_combustao)
                    distancia_km = distancia / 1000.0
                    
                    if bomba and distancia_km < v.autonomia_atual:
                        # Mover e depositar
                        v.mover(distancia_km, bomba)
                        v.depositar()
                        
                        # Simular tempo de deslocação e abastecimento
                        tempo_gasto_min = (distancia_km / v.velocidade_media) * 60 
                        tempo_total_abastecimento_segundos = int(tempo_gasto_min * 60 + 120)
                        v.disponivel = False
                        v.tempo_livre = tempo_atual + tempo_total_abastecimento_segundos
                        v.tarefa_atual = "abastecimento"
                        print(f"⛽ Veículo {v.id} ({v.tipo}) foi abastecer na bomba {bomba}. Livre em {v.tempo_livre}s.")
                    elif not bomba:
                        print(f"⚠️ Veículo {v.id} ({v.tipo}) precisa abastecer mas NÃO HÁ BOMBA acessível.")
                    elif bomba and distancia_km >= v.autonomia_atual:
                        print(f"⚠️ Veículo {v.id} ({v.tipo}) precisa abastecer mas a AUTONOMIA É INSUFICIENTE ({v.autonomia_atual:.2f}km) para chegar à bomba mais próxima ({distancia_km:.2f}km).")

        # ========================================
        # 5. ATUALIZAR VISUALIZAÇÃO DINÂMICA
        # ========================================
        update_mapa_fn(cidade, frota, pedidos_pendentes)

        # Condição de Paragem Explícita
        if not (id_pedido <= MAX_PEDIDOS or pedidos_pendentes or any(v.disponivel == False for v in frota)):
            print("\n🏁 Todas as tarefas e pedidos concluídos. Fim da simulação.")
            break

        tempo_atual += intervalo_pedidos
        time.sleep(1)

    # Geração do Relatório
    gerar_relatorio_final(pedidos, frota, tempo_atual, algoritmo)
        
    return pedidos