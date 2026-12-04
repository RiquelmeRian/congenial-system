from entidade.pagamento import Pagamento

class PagamentoDinheiro(Pagamento):
    def modalidade(self): return "Dinheiro"