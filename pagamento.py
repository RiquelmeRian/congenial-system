from datetime import date, datetime
from abc import ABC, abstractmethod


def _data(valor):
    if isinstance(valor, datetime): return valor.date()
    if isinstance(valor, date): return valor
    try: return datetime.strptime(valor, "%Y-%m-%d").date()
    except (TypeError, ValueError) as exc: raise ValueError("Data deve estar no formato AAAA-MM-DD.") from exc

class Pagamento(ABC):
    def __init__(self, data, atendimento, valor_pago):
        self.data, self.atendimento = _data(data), atendimento
        if atendimento is None: raise ValueError("Atendimento obrigatório.")
        if self.data > _data(atendimento.data): raise ValueError("Pagamento deve ser realizado até a data do atendimento.")
        try: valor_pago = float(valor_pago)
        except (TypeError, ValueError) as exc: raise ValueError("Valor pago inválido.") from exc
        if valor_pago <= 0: raise ValueError("O valor pago deve ser maior que zero.")
        if valor_pago > atendimento.valor_restante: raise ValueError("Pagamento excede o valor restante.")
        self.paciente, self.valor_pago = atendimento.paciente, valor_pago
    @abstractmethod
    def modalidade(self): pass