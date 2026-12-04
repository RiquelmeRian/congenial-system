class Procedimento:
    def __init__(self, descricao, custo, profissional):
        if not descricao or profissional is None: raise ValueError("Descrição e profissional responsável são obrigatórios.")
        try: custo = float(custo)
        except (TypeError, ValueError) as exc: raise ValueError("Custo inválido.") from exc
        if custo < 0: raise ValueError("Custo não pode ser negativo.")
        self.descricao, self.custo, self.profissional = descricao, custo, profissional
        self.atendimento = None