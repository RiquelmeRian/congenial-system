class PessoaController:
    def __init__(self):
        self.pessoas = []

    def incluir(self, pessoa):
        self.pessoas.append(pessoa)
        return pessoa

    def excluir(self, cpf):
        for pessoa in self.pessoas:
            if pessoa.cpf == cpf:
                self.pessoas.remove(pessoa)
                return True
        raise LookupError("Pessoa não encontrada.")

    def alterar(self, cpf, nome, celular, novo_cpf):
        for pessoa in self.pessoas:
            if pessoa.cpf == cpf:
                pessoa.alterar(nome, celular, novo_cpf)
                return True
        return False

    def listar(self):
        return self.pessoas