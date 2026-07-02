class Veiculo:
    def __init__(self, id, tipo, autonomia_max, custo_km, capacidade, localizacao,
                 tarifa_base=2.00, custo_tempo=0.05, taxa_pol=0.05, velocidade_media=100):
        self.id = id
        self.tipo = tipo  # "eletrico" ou "combustao"
        self.autonomia_max = autonomia_max
        self.autonomia_atual = autonomia_max
        self.custo_km = custo_km
        self.capacidade = capacidade
        self.localizacao = localizacao
        self.disponivel = True
        self.tempo_livre = 0
        self.tarifa_base = tarifa_base
        self.custo_tempo = custo_tempo      # €/min
        self.taxa_pol = taxa_pol if tipo == "combustao" else 0.0  # só polui se for combustão
        self.velocidade_media = velocidade_media
        self.tempo_total_ocupado = 0 

    def __repr__(self):
        return (f"Veiculo(id={self.id}, tipo={self.tipo}, loc={self.localizacao}, "
                f"autonomia={self.autonomia_atual}/{self.autonomia_max}, disponibilidade={self.disponivel})")

    def mover(self, distancia, novo_destino):
        """Atualiza localização e autonomia após deslocação."""
        if distancia > self.autonomia_atual:
            raise ValueError(f"O veículo {self.id} não tem autonomia suficiente!")
        self.autonomia_atual -= distancia
        self.localizacao = novo_destino

    def reabastecer(self):
        """Recupera a autonomia total."""
        self.autonomia_atual = self.autonomia_max

    def custo_viagem(self, distancia):
        """Cálculo simples do custo de deslocação."""
        return distancia * self.custo_km

    def precisa_recarregar(self):
        return self.tipo == "eletrico" and self.autonomia_atual < 0.2 * self.autonomia_max

    def recarregar(self):
        print(f"🔋 Veículo {self.id} recarregado!")
        self.autonomia_atual = self.autonomia_max

    def precisa_depositar(self):
        return self.tipo == "combustao" and self.autonomia_atual < 0.2 * self.autonomia_max

    def depositar(self):
        print(f"🔋 Veículo {self.id} com deposito cheio!")
        self.autonomia_atual = self.autonomia_max
