class ClinicaController:
    def __init__(self):
        self.clinicas = []

    def incluir(self, clinica):
        self.clinicas.append(clinica)
        return clinica

    def excluir(self, nome):
        for clinica in self.clinicas:
            if clinica.nome == nome:
                if clinica.atendimentos:
                    raise ValueError("Não é possível excluir uma clínica com atendimentos vinculados.")
                self.clinicas.remove(clinica)
                return True
        raise LookupError("Clínica não encontrada.")

    def alterar(self, nome, novo_nome, cidade, descricao):
        for clinica in self.clinicas:
            if clinica.nome == nome:
                clinica.alterar(novo_nome, cidade, descricao)
                return True
        return False

    def listar(self):
        return self.clinicas