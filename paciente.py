from entidade.pessoa import Pessoa

class Paciente(Pessoa):
    def __init__(self, nome, celular, cpf, idade):
        super().__init__(nome, celular, cpf)
        self.idade = idade

    def alterar(self, nome, celular, cpf, idade):
        super().alterar(nome, celular, cpf)
        self.idade = idade