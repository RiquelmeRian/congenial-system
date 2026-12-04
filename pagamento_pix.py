from entidade.pagamento import Pagamento

class PagamentoPix(Pagamento):
    def __init__(self, data, atendimento, valor_pago, cpf_pagador):
        if not cpf_pagador: raise ValueError("CPF do pagador é obrigatório para PIX.")
        self.cpf_pagador = cpf_pagador
        super().__init__(data, atendimento, valor_pago)
    def modalidade(self): return "PIX"