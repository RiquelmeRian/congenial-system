class Clinica:
    def __init__(self, nome, cidade, descricao, abertura="08:00", fechamento="18:00"):
        self.nome = nome
        self.cidade = cidade
        self.descricao = descricao
        self.abertura = abertura
        self.fechamento = fechamento
        self.atendimentos = []

    def alterar(self, nome, cidade, descricao):
        self.nome = nome
        self.cidade = cidade
        self.descricao = descricao