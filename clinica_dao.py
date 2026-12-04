import json
import os
from datetime import date
from pathlib import Path

from entidade.atendimento import Atendimento
from entidade.clinica import Clinica
from entidade.paciente import Paciente
from entidade.pagamento_cartao import PagamentoCartao
from entidade.pagamento_dinheiro import PagamentoDinheiro
from entidade.pagamento_pix import PagamentoPix
from entidade.procedimento import Procedimento
from entidade.profissional import Profissional
from entidade.tipo_atendimento import TipoAtendimento


class ClinicaDAO:
    VERSAO = 1

    def __init__(self, caminho=None):
        if caminho is None:
            caminho = Path(__file__).resolve().parent.parent / "dados_clinica.json"
        self.caminho = Path(caminho)

    def salvar(self, pessoas, clinicas, tipos, atendimentos, procedimentos, pagamentos):
        pessoa_ids = self._ids(pessoas, "pessoa")
        clinica_ids = self._ids(clinicas, "clinica")
        tipo_ids = self._ids(tipos, "tipo")
        atendimento_ids = self._ids(atendimentos, "atendimento")

        dados = {
            "versao": self.VERSAO,
            "pessoas": [self._pessoa_para_dados(pessoa, pessoa_ids[id(pessoa)]) for pessoa in pessoas],
            "clinicas": [
                {
                    "id": clinica_ids[id(clinica)],
                    "nome": clinica.nome,
                    "cidade": clinica.cidade,
                    "descricao": clinica.descricao,
                    "abertura": clinica.abertura,
                    "fechamento": clinica.fechamento,
                }
                for clinica in clinicas
            ],
            "tipos": [
                {"id": tipo_ids[id(tipo)], "nome": tipo.nome, "descricao": tipo.descricao}
                for tipo in tipos
            ],
            "atendimentos": [
                {
                    "id": atendimento_ids[id(atendimento)],
                    "clinica_id": self._referencia(clinica_ids, atendimento.clinica, "clínica"),
                    "paciente_id": self._referencia(pessoa_ids, atendimento.paciente, "paciente"),
                    "profissional_id": self._referencia(pessoa_ids, atendimento.profissional, "profissional"),
                    "tipo_id": self._referencia(tipo_ids, atendimento.tipo_atendimento, "tipo de atendimento"),
                    "data": atendimento.data.isoformat(),
                    "horario_inicio": atendimento.horario_inicio,
                    "horario_fim": atendimento.horario_fim,
                    "valor": atendimento.valor,
                }
                for atendimento in atendimentos
            ],
            "procedimentos": [
                {
                    "id": f"procedimento-{indice}",
                    "descricao": procedimento.descricao,
                    "custo": procedimento.custo,
                    "profissional_id": self._referencia(pessoa_ids, procedimento.profissional, "profissional"),
                    "atendimento_id": self._referencia(
                        atendimento_ids, procedimento.atendimento, "atendimento"
                    ),
                }
                for indice, procedimento in enumerate(procedimentos)
            ],
            "pagamentos": [
                self._pagamento_para_dados(pagamento, indice, atendimento_ids)
                for indice, pagamento in enumerate(pagamentos)
            ],
        }

        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        temporario = self.caminho.with_name(self.caminho.name + ".tmp")
        with temporario.open("w", encoding="utf-8") as arquivo:
            json.dump(dados, arquivo, ensure_ascii=False, indent=2)
            arquivo.write("\n")
            arquivo.flush()
            os.fsync(arquivo.fileno())
        temporario.replace(self.caminho)

    def carregar(self):
        if not self.caminho.exists():
            return {
                "pessoas": [],
                "clinicas": [],
                "tipos": [],
                "atendimentos": [],
                "procedimentos": [],
                "pagamentos": [],
            }

        try:
            with self.caminho.open("r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
        except json.JSONDecodeError as erro:
            raise ValueError(f"Arquivo de persistência inválido: {self.caminho}") from erro

        if not isinstance(dados, dict) or dados.get("versao") != self.VERSAO:
            raise ValueError(f"Versão ou formato de persistência inválido: {self.caminho}")

        pessoas = {}
        for registro in self._registros(dados, "pessoas"):
            tipo = registro.get("tipo")
            if tipo == "paciente":
                pessoa = Paciente(
                    registro["nome"], registro["celular"], registro["cpf"], registro["idade"]
                )
            elif tipo == "profissional":
                pessoa = Profissional(
                    registro["nome"],
                    registro["celular"],
                    registro["cpf"],
                    registro["especialidade"],
                    registro["registro_profissional"],
                )
            else:
                raise ValueError(f"Tipo de pessoa inválido no arquivo: {tipo}")
            self._registrar(pessoas, registro, pessoa, "pessoas")

        clinicas = {}
        for registro in self._registros(dados, "clinicas"):
            clinica = Clinica(
                registro["nome"],
                registro["cidade"],
                registro["descricao"],
                registro["abertura"],
                registro["fechamento"],
            )
            self._registrar(clinicas, registro, clinica, "clínicas")

        tipos = {}
        for registro in self._registros(dados, "tipos"):
            tipo = TipoAtendimento(registro["nome"], registro["descricao"])
            self._registrar(tipos, registro, tipo, "tipos")

        atendimentos = {}
        for registro in self._registros(dados, "atendimentos"):
            atendimento = Atendimento(
                self._resolver(clinicas, registro, "clinica_id", "clínica"),
                self._resolver(pessoas, registro, "paciente_id", "paciente"),
                self._resolver(pessoas, registro, "profissional_id", "profissional"),
                date.fromisoformat(registro["data"]),
                registro["horario_inicio"],
                registro["horario_fim"],
                self._resolver(tipos, registro, "tipo_id", "tipo de atendimento"),
                registro["valor"],
            )
            self._registrar(atendimentos, registro, atendimento, "atendimentos")

        procedimentos = {}
        for registro in self._registros(dados, "procedimentos"):
            atendimento = self._resolver(atendimentos, registro, "atendimento_id", "atendimento")
            procedimento = Procedimento(
                registro["descricao"],
                registro["custo"],
                self._resolver(pessoas, registro, "profissional_id", "profissional"),
            )
            procedimento.atendimento = atendimento
            atendimento.procedimentos.append(procedimento)
            self._registrar(procedimentos, registro, procedimento, "procedimentos")

        pagamentos = {}
        for registro in self._registros(dados, "pagamentos"):
            atendimento = self._resolver(atendimentos, registro, "atendimento_id", "atendimento")
            modalidade = registro["modalidade"]
            if modalidade == "dinheiro":
                pagamento = PagamentoDinheiro(
                    registro["data"], atendimento, registro["valor_pago"]
                )
            elif modalidade == "pix":
                pagamento = PagamentoPix(
                    registro["data"],
                    atendimento,
                    registro["valor_pago"],
                    registro["cpf_pagador"],
                )
            elif modalidade == "cartao":
                pagamento = PagamentoCartao(
                    registro["data"],
                    atendimento,
                    registro["valor_pago"],
                    registro["numero_cartao"],
                    registro["bandeira"],
                )
            else:
                raise ValueError(f"Modalidade de pagamento inválida: {modalidade}")
            atendimento.pagamentos.append(pagamento)
            self._registrar(pagamentos, registro, pagamento, "pagamentos")

        return {
            "pessoas": list(pessoas.values()),
            "clinicas": list(clinicas.values()),
            "tipos": list(tipos.values()),
            "atendimentos": list(atendimentos.values()),
            "procedimentos": list(procedimentos.values()),
            "pagamentos": list(pagamentos.values()),
        }

    @staticmethod
    def _ids(registros, prefixo):
        identificadores = {id(registro): f"{prefixo}-{indice}" for indice, registro in enumerate(registros)}
        if len(identificadores) != len(registros):
            raise ValueError(f"Há registros duplicados na lista de {prefixo}.")
        return identificadores

    @staticmethod
    def _referencia(identificadores, registro, nome):
        try:
            return identificadores[id(registro)]
        except KeyError as erro:
            raise ValueError(f"Não é possível salvar: {nome} relacionado não está cadastrado.") from erro

    @staticmethod
    def _pessoa_para_dados(pessoa, identificador):
        dados = {
            "id": identificador,
            "nome": pessoa.nome,
            "celular": pessoa.celular,
            "cpf": pessoa.cpf,
        }
        if isinstance(pessoa, Paciente):
            dados.update({"tipo": "paciente", "idade": pessoa.idade})
        elif isinstance(pessoa, Profissional):
            dados.update(
                {
                    "tipo": "profissional",
                    "especialidade": pessoa.especialidade,
                    "registro_profissional": pessoa.registro_profissional,
                }
            )
        else:
            raise ValueError(f"Tipo de pessoa não suportado: {type(pessoa).__name__}")
        return dados

    @staticmethod
    def _pagamento_para_dados(pagamento, indice, atendimento_ids):
        dados = {
            "id": f"pagamento-{indice}",
            "data": pagamento.data.isoformat(),
            "valor_pago": pagamento.valor_pago,
            "atendimento_id": ClinicaDAO._referencia(
                atendimento_ids, pagamento.atendimento, "atendimento"
            ),
        }
        if isinstance(pagamento, PagamentoDinheiro):
            dados["modalidade"] = "dinheiro"
        elif isinstance(pagamento, PagamentoPix):
            dados.update({"modalidade": "pix", "cpf_pagador": pagamento.cpf_pagador})
        elif isinstance(pagamento, PagamentoCartao):
            dados.update(
                {
                    "modalidade": "cartao",
                    "numero_cartao": pagamento.numero_cartao,
                    "bandeira": pagamento.bandeira,
                }
            )
        else:
            raise ValueError(f"Tipo de pagamento não suportado: {type(pagamento).__name__}")
        return dados

    @staticmethod
    def _registros(dados, chave):
        registros = dados.get(chave)
        if not isinstance(registros, list):
            raise ValueError(f"Lista '{chave}' ausente ou inválida no arquivo de persistência.")
        return registros

    @staticmethod
    def _registrar(destino, registro, objeto, nome):
        if not isinstance(registro, dict):
            raise ValueError(f"Registro inválido na lista de {nome}.")
        identificador = registro.get("id")
        if not isinstance(identificador, str) or not identificador or identificador in destino:
            raise ValueError(f"Identificador ausente ou duplicado na lista de {nome}.")
        destino[identificador] = objeto

    @staticmethod
    def _resolver(origem, registro, campo, nome):
        try:
            return origem[registro[campo]]
        except (KeyError, TypeError) as erro:
            raise ValueError(f"Referência inválida para {nome} no arquivo de persistência.") from erro
