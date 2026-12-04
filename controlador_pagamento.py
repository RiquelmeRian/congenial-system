from entidade.pagamento import Pagamento, _data

class PagamentoController:
    def __init__(self): self.pagamentos = []
    def incluir(self, pagamento):
        if not isinstance(pagamento, Pagamento): raise TypeError("Pagamento inválido.")
        if pagamento in self.pagamentos: raise ValueError("Pagamento já cadastrado.")
        pagamento.atendimento.pagamentos.append(pagamento)
        self.pagamentos.append(pagamento)
    def excluir(self, pagamento):
        if pagamento not in self.pagamentos: return False
        self.pagamentos.remove(pagamento)
        if pagamento in pagamento.atendimento.pagamentos: pagamento.atendimento.pagamentos.remove(pagamento)
        return True
    def alterar(self, pagamento, data, valor_pago):
        if pagamento not in self.pagamentos: return False
        atendimento = pagamento.atendimento
        d = _data(data)
        if d > _data(atendimento.data): raise ValueError("Pagamento deve ser realizado até a data do atendimento.")
        v = float(valor_pago)
        outros = sum(p.valor_pago for p in atendimento.pagamentos if p is not pagamento)
        if v <= 0 or v + outros > atendimento.valor + atendimento.total_procedimentos: raise ValueError("Valor pago inválido ou acima do saldo.")
        pagamento.data, pagamento.valor_pago = d, v
        return True
    def listar(self): return list(self.pagamentos)