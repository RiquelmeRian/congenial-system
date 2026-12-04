from entidade.atendimento import Atendimento
from entidade.clinica import Clinica
from entidade.paciente import Paciente
from entidade.profissional import Profissional
from entidade.tipo_atendimento import TipoAtendimento
from entidade.procedimento import Procedimento
from entidade.pagamento_cartao import PagamentoCartao
from entidade.pagamento_dinheiro import PagamentoDinheiro
from entidade.pagamento_pix import PagamentoPix
from controle.controlador_clinica import ClinicaController
from controle.controlador_atendimento import AtendimentoController
from controle.controlador_pessoa import PessoaController
from controle.controlador_procedimento import ProcedimentoController
from controle.controlador_pagamento import PagamentoController
from persistencia.clinica_dao import ClinicaDAO
from controle.relatorios import (
    clinicas_com_mais_atendimentos,
    atendimentos_mais_caros_e_baratos,
    procedimentos_mais_realizados,
    procedimentos_mais_caros_e_baratos,
)
from datetime import date

def ler_texto(prompt):
    while True:
        valor = input(prompt).strip()
        if valor:
            return valor
        print("O campo não pode ficar vazio.")


def ler_int(prompt, minimo=None):
    while True:
        try:
            valor = int(input(prompt).strip())
            if minimo is not None and valor < minimo:
                print(f"Informe um número maior ou igual a {minimo}.")
                continue
            return valor
        except ValueError:
            print("Informe um número inteiro válido.")


def ler_float(prompt, minimo=0):
    while True:
        try:
            valor = float(input(prompt).strip().replace(",", "."))
            if valor < minimo:
                print(f"Informe um valor maior ou igual a {minimo}.")
                continue
            return valor
        except ValueError:
            print("Informe um valor numérico válido.")


def escolher(lista, titulo):
    if not lista:
        print(f"Não há {titulo} cadastrados.")
        return None
    exibir_lista(titulo, lista)
    while True:
        indice = ler_int("Número do registro (0 para cancelar): ", 0)
        if indice == 0:
            return None
        if indice <= len(lista):
            return lista[indice - 1]
        print("Número fora da lista.")


def menu_pessoas(controller, atendimentos, salvar):
    while True:
        print("\n--- PESSOAS ---\n1. Cadastrar paciente\n2. Cadastrar profissional\n3. Listar pessoas\n4. Excluir pessoa\n0. Voltar")
        op = input("Opção: ").strip()
        try:
            if op == "1":
                obj = Paciente(ler_texto("Nome: "), ler_texto("Celular: "), ler_texto("CPF: "), ler_int("Idade: ", 0))
                controller.incluir(obj)
                salvar()
                mensagem("Paciente cadastrado.")
            elif op == "2":
                obj = Profissional(ler_texto("Nome: "), ler_texto("Celular: "), ler_texto("CPF: "), ler_texto("Especialidade: "), ler_texto("Registro profissional: "))
                controller.incluir(obj)
                salvar()
                mensagem("Profissional cadastrado.")
            elif op == "3":
                exibir_lista("Pessoas", controller.listar())
            elif op == "4":
                cpf = ler_texto("CPF da pessoa a excluir: ")
                pessoa = next((p for p in controller.listar() if p.cpf == cpf), None)
                if pessoa and any(
                    atendimento.paciente is pessoa or atendimento.profissional is pessoa
                    for atendimento in atendimentos
                ):
                    raise ValueError("Não é possível excluir uma pessoa vinculada a um atendimento.")
                controller.excluir(cpf)
                salvar()
                mensagem("Pessoa excluída.")
            elif op == "0": return
            else: print("Opção inválida.")
        except (ValueError, TypeError, LookupError) as erro:
            print(f"Não foi possível concluir a operação: {erro}")


def menu_clinicas(controller, salvar):
    while True:
        print("\n--- CLÍNICAS ---\n1. Cadastrar clínica\n2. Listar clínicas\n3. Excluir clínica\n0. Voltar")
        op = input("Opção: ").strip()
        try:
            if op == "1":
                nome = ler_texto("Nome: ")
                cidade = ler_texto("Cidade: ")
                descricao = ler_texto("Descrição: ")
                abertura = ler_texto("Abertura (HH:MM): ") or "08:00"
                fechamento = ler_texto("Fechamento (HH:MM): ") or "18:00"
                controller.incluir(Clinica(nome, cidade, descricao, abertura, fechamento))
                salvar()
                mensagem("Clínica cadastrada.")
            elif op == "2": exibir_lista("Clínicas", controller.listar())
            elif op == "3":
                controller.excluir(ler_texto("Nome da clínica: "))
                salvar()
                mensagem("Clínica excluída.")
            elif op == "0": return
            else: print("Opção inválida.")
        except (ValueError, TypeError, LookupError) as erro: print(f"Não foi possível concluir a operação: {erro}")


def cadastrar_tipo(tipos, salvar):
    try:
        tipo = TipoAtendimento(ler_texto("Nome do tipo: "), ler_texto("Descrição: "))
        if any(t.nome.lower() == tipo.nome.lower() for t in tipos):
            raise ValueError("Já existe um tipo de atendimento com esse nome.")
        tipos.append(tipo)
        salvar()
        print("Tipo de atendimento cadastrado.")
    except (ValueError, TypeError) as erro: print(f"Não foi possível concluir: {erro}")


def menu_atendimentos(controller, clinicas, pessoas, tipos, procedimentos, pagamentos, salvar):
    while True:
        print("\n--- ATENDIMENTOS ---\n1. Agendar atendimento\n2. Listar atendimentos\n3. Excluir atendimento\n0. Voltar")
        op = input("Opção: ").strip()
        try:
            if op == "1":
                clinica = escolher(clinicas, "clínicas")
                pacientes = [p for p in pessoas if isinstance(p, Paciente)]
                paciente = escolher(pacientes, "pacientes")
                profissionais = [p for p in pessoas if isinstance(p, Profissional)]
                profissional = escolher(profissionais, "profissionais")
                tipo = escolher(tipos, "tipos de atendimento")
                if not all((clinica, paciente, profissional, tipo)):
                    print("Agendamento cancelado.")
                    continue
                data_txt = ler_texto("Data (AAAA-MM-DD): ")
                data_atendimento = date.fromisoformat(data_txt)
                inicio = ler_texto("Horário inicial (HH:MM): ")
                fim = ler_texto("Horário final (HH:MM): ")
                valor = ler_float("Valor do atendimento: ")
                atendimento = Atendimento(clinica, paciente, profissional, data_atendimento, inicio, fim, tipo, valor)
                controller.incluir(atendimento)
                salvar()
                mensagem("Atendimento agendado.")
            elif op == "2": exibir_lista("Atendimentos", controller.listar())
            elif op == "3":
                atendimento = escolher(controller.listar(), "atendimentos")
                if atendimento:
                    controller.excluir(atendimento)
                    for proc in list(procedimentos.listar()):
                        if proc in atendimento.procedimentos: procedimentos.excluir(proc)
                    for pag in list(pagamentos.listar()):
                        if pag.atendimento is atendimento: pagamentos.excluir(pag)
                    salvar()
                    mensagem("Atendimento excluído.")
            elif op == "0": return
            else: print("Opção inválida.")
        except (ValueError, TypeError, LookupError, AttributeError) as erro:
            print(f"Não foi possível concluir a operação: {erro}")


def menu_procedimentos(controller, atendimentos, pessoas, salvar):
    while True:
        print("\n--- PROCEDIMENTOS ---\n1. Registrar procedimento\n2. Listar procedimentos\n0. Voltar")
        op = input("Opção: ").strip()
        try:
            if op == "1":
                atendimento = escolher(atendimentos, "atendimentos")
                profissionais = [p for p in pessoas if isinstance(p, Profissional)]
                profissional = escolher(profissionais, "profissionais")
                if not atendimento or not profissional: continue
                proc = Procedimento(ler_texto("Descrição: "), ler_float("Custo: "), profissional)
                controller.incluir(proc, atendimento)
                salvar()
                mensagem("Procedimento registrado.")
            elif op == "2": exibir_lista("Procedimentos", controller.listar())
            elif op == "0": return
            else: print("Opção inválida.")
        except (ValueError, TypeError, LookupError) as erro: print(f"Não foi possível concluir: {erro}")


def menu_pagamentos(controller, atendimentos, salvar):
    while True:
        print("\n--- PAGAMENTOS ---\n1. Registrar pagamento\n2. Listar pagamentos\n0. Voltar")
        op = input("Opção: ").strip()
        try:
            if op == "1":
                atendimento = escolher(atendimentos, "atendimentos")
                if not atendimento: continue
                print(f"Saldo restante: R$ {atendimento.valor_restante:.2f}")
                valor = ler_float("Valor pago: ", 0.01)
                print("1. Dinheiro\n2. PIX\n3. Cartão de crédito")
                modalidade = input("Modalidade: ").strip()
                hoje = date.today()
                if modalidade == "1": pagamento = PagamentoDinheiro(hoje, atendimento, valor)
                elif modalidade == "2": pagamento = PagamentoPix(hoje, atendimento, valor, ler_texto("CPF do pagador: "))
                elif modalidade == "3": pagamento = PagamentoCartao(hoje, atendimento, valor, ler_texto("Número do cartão: "), ler_texto("Bandeira: "))
                else:
                    print("Modalidade inválida.")
                    continue
                controller.incluir(pagamento)
                salvar()
                mensagem(f"Pagamento registrado. Saldo restante: R$ {atendimento.valor_restante:.2f}")
            elif op == "2": exibir_lista("Pagamentos", controller.listar())
            elif op == "0": return
            else: print("Opção inválida.")
        except (ValueError, TypeError, LookupError) as erro: print(f"Não foi possível concluir: {erro}")


def menu_relatorios(atendimentos, procedimentos, clinicas):
    while True:
        print("\n--- RELATÓRIOS ---\n1. Clínicas com mais atendimentos\n2. Atendimentos mais caros e mais baratos\n3. Procedimentos mais realizados\n4. Procedimentos mais caros e mais baratos\n0. Voltar")
        op = input("Opção: ").strip()
        try:
            if op == "1": exibir_lista("Clínicas por quantidade de atendimentos", clinicas_com_mais_atendimentos(atendimentos))
            elif op == "2": exibir_lista("Atendimentos mais caros e mais baratos", atendimentos_mais_caros_e_baratos(atendimentos))
            elif op == "3": exibir_lista("Procedimentos mais realizados", procedimentos_mais_realizados(procedimentos))
            elif op == "4": exibir_lista("Procedimentos mais caros e mais baratos", procedimentos_mais_caros_e_baratos(procedimentos))
            elif op == "0": return
            else: print("Opção inválida.")
        except (ValueError, TypeError, LookupError) as erro: print(f"Erro ao gerar relatório: {erro}")


def main():
    dao = ClinicaDAO()
    dados = dao.carregar()

    pessoas = PessoaController()
    pessoas.pessoas = dados["pessoas"]
    clinicas = ClinicaController()
    clinicas.clinicas = dados["clinicas"]
    atendimentos = AtendimentoController()
    atendimentos.atendimentos = dados["atendimentos"]
    procedimentos = ProcedimentoController()
    procedimentos.procedimentos = dados["procedimentos"]
    pagamentos = PagamentoController()
    pagamentos.pagamentos = dados["pagamentos"]
    tipos = dados["tipos"]

    def salvar():
        dao.salvar(
            pessoas.listar(),
            clinicas.listar(),
            tipos,
            atendimentos.listar(),
            procedimentos.listar(),
            pagamentos.listar(),
        )

    while True:
        print("\n========== SISTEMA DE GERENCIAMENTO DE CLÍNICAS ==========")
        print("1. Cadastrar pessoas")
        print("2. Cadastrar clínicas")
        print("3. Cadastrar tipo de atendimento")
        print("4. Listar tipos de atendimento")
        print("5. Gerenciar atendimentos")
        print("6. Gerenciar procedimentos")
        print("7. Gerenciar pagamentos")
        print("8. Relatórios")
        print("0. Sair")
        opcao = input("Escolha uma opção: ").strip()
        if opcao == "1": menu_pessoas(pessoas, atendimentos.listar(), salvar)
        elif opcao == "2": menu_clinicas(clinicas, salvar)
        elif opcao == "3": cadastrar_tipo(tipos, salvar)
        elif opcao == "4": exibir_lista("Tipos de atendimento", tipos)
        elif opcao == "5": menu_atendimentos(atendimentos, clinicas.listar(), pessoas.listar(), tipos, procedimentos, pagamentos, salvar)
        elif opcao == "6": menu_procedimentos(procedimentos, atendimentos.listar(), pessoas.listar(), salvar)
        elif opcao == "7": menu_pagamentos(pagamentos, atendimentos.listar(), salvar)
        elif opcao == "8": menu_relatorios(atendimentos.listar(), procedimentos.listar(), clinicas.listar())
        elif opcao == "0":
            salvar()
            break
        else: print("Opção inválida. Escolha uma opção do menu.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nSistema encerrado pelo usuário.")

def exibir_lista(titulo, itens):
    print(f"\n=== {titulo} ===")

    if isinstance(itens, dict):
        for secao, registros in itens.items():
            exibir_lista(secao.replace("_", " ").capitalize(), registros)
        return

    if not itens:
        print("Nenhum registro cadastrado.")
        return

    for i, item in enumerate(itens, 1):
        if isinstance(item, tuple) and len(item) == 2:
            print(f"{i}. {item[0]}: {item[1]}")
            continue

        atributos = getattr(item, "__dict__", None)
        if not isinstance(atributos, dict):
            print(f"{i}. {item}")
            continue

        print(f"{i}. {type(item).__name__}")

        for atributo, valor in atributos.items():
            if atributo in ("atendimentos", "procedimentos"):
                continue

            if hasattr(valor, "nome"):
                valor = valor.nome

            print(f"   {atributo.replace('_', ' ').capitalize()}: {valor}")


def mensagem(texto): print(texto)