class Atendimento:
    def __init__(self, clinica, paciente, profissional, data,
                 horario_inicio, horario_fim, tipo_atendimento, valor):
        self.clinica = clinica
        self.paciente = paciente
        self.profissional = profissional
        self.data = data
        self.horario_inicio = horario_inicio
        self.horario_fim = horario_fim
        self.tipo_atendimento = tipo_atendimento
        self.valor = valor
        self.procedimentos = []
        self.pagamentos = []

        clinica.atendimentos.append(self)

    @property
    def total_procedimentos(self):
        return sum(procedimento.custo for procedimento in self.procedimentos)

    @property
    def valor_restante(self):
        total = self.valor + self.total_procedimentos
        pago = sum(pagamento.valor_pago for pagamento in self.pagamentos)
        return total - pago

    def __str__(self):
        clinica = getattr(self.clinica, "nome", "não informada")
        paciente = getattr(self.paciente, "nome", "não informado")
        return (
            f"Atendimento de {paciente} na clínica {clinica} "
            f"em {self.data}, das {self.horario_inicio} às {self.horario_fim}"
        )

    def __repr__(self):
        return str(self)

    def alterar(self, clinica, paciente, profissional, data,
                horario_inicio, horario_fim, tipo_atendimento, valor):

        if self in self.clinica.atendimentos:
            self.clinica.atendimentos.remove(self)

        self.clinica = clinica
        self.paciente = paciente
        self.profissional = profissional
        self.data = data
        self.horario_inicio = horario_inicio
        self.horario_fim = horario_fim
        self.tipo_atendimento = tipo_atendimento
        self.valor = valor

        clinica.atendimentos.append(self)