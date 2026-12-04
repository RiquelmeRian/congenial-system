class Pessoa:
    def __init__(self, nome, celular, cpf):
        self.nome = nome
        self.celular = celular
        self.cpf = cpf

    def alterar(self, nome, celular, cpf):
        self.nome = nome
        self.celular = celular
        self.cpf = cpf