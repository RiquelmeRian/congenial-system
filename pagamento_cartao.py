from entidade.pagamento import Pagamento

class PagamentoCartao(Pagamento):
    def __init__(self, data, atendimento, valor_pago, numero_cartao, bandeira):
        if not numero_cartao or not bandeira: raise ValueError("Número do cartão e bandeira são obrigatórios.")
        self.numero_cartao, self.bandeira = numero_cartao, bandeira
        super().__init__(data, atendimento, valor_pago)
    def modalidade(self): return "Cartão de crédito"