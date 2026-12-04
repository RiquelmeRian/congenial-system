from entidade.pessoa import Pessoa

class Profissional(Pessoa):
    def __init__(self, nome, celular, cpf, especialidade, registro_profissional):
        super().__init__(nome, celular, cpf)
        self.especialidade = especialidade
        self.registro_profissional = registro_profissional

    def alterar(self, nome, celular, cpf, especialidade, registro_profissional):
        super().alterar(nome, celular, cpf)
        self.especialidade = especialidade
        self.registro_profissional = registro_profissional