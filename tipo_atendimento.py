class TipoAtendimento:
    def __init__(self, nome, descricao):
        self.nome = nome
        self.descricao = descricao

    def alterar(self, nome, descricao):
        self.nome = nome
        self.descricao = descricao
