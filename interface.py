import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
from pathlib import Path
import json
import hashlib
import hmac
import os
import base64
import sys
from pathlib import Path

# Localiza automaticamente a pasta MVC
PASTA_MVC = Path(__file__).resolve().parent.parent

if str(PASTA_MVC) not in sys.path:
    sys.path.insert(0, str(PASTA_MVC))
from entidade.paciente import Paciente
from entidade.profissional import Profissional
from entidade.clinica import Clinica
from entidade.atendimento import Atendimento
from entidade.tipo_atendimento import TipoAtendimento
from entidade.procedimento import Procedimento
from entidade.pagamento_dinheiro import PagamentoDinheiro
from entidade.pagamento_pix import PagamentoPix
from entidade.pagamento_cartao import PagamentoCartao

from controle.controlador_pessoa import PessoaController
from controle.controlador_clinica import ClinicaController
from controle.controlador_atendimento import AtendimentoController
from controle.controlador_procedimento import ProcedimentoController
from controle.controlador_pagamento import PagamentoController
from persistencia.clinica_dao import ClinicaDAO

BG = "#F3F6FA"
SIDEBAR = "#172B4D"
PRIMARY = "#2878D0"
WHITE = "#FFFFFF"
TEXT = "#26364A"
MUTED = "#8492A6"
BORDER = "#E1E8F0"


class InterfaceClinica:
    def __init__(self, root):
        self.root = root
        self.root.withdraw()
        self.root.title("Clínica dos Deuses | Gestão de Clínicas")
        self.root.geometry("1250x780")
        self.root.minsize(1000, 650)
        self.root.configure(bg=BG)

        self.dao = ClinicaDAO()
        dados = self.dao.carregar()

        self.pessoas = PessoaController()
        self.pessoas.pessoas = dados["pessoas"]

        self.clinicas = ClinicaController()
        self.clinicas.clinicas = dados["clinicas"]

        self.atendimentos = AtendimentoController()
        self.atendimentos.atendimentos = dados["atendimentos"]

        self.procedimentos = ProcedimentoController()
        self.procedimentos.procedimentos = dados["procedimentos"]

        self.pagamentos = PagamentoController()
        self.pagamentos.pagamentos = dados["pagamentos"]

        self.tipos = dados["tipos"]

        self.arquivo_usuarios = Path(__file__).resolve().parent.parent / "usuarios_acesso.json"
        self.usuarios = self.carregar_usuarios()
        self.usuario_logado = None

        self.configurar_estilos()
        self.mostrar_login()

    # -------------------- Persistência --------------------

    def salvar_dados(self):
        self.dao.salvar(
            self.pessoas.listar(),
            self.clinicas.listar(),
            self.tipos,
            self.atendimentos.listar(),
            self.procedimentos.listar(),
            self.pagamentos.listar(),
        )

    def carregar_usuarios(self):
        if not self.arquivo_usuarios.exists():
            return []
        try:
            dados = json.loads(self.arquivo_usuarios.read_text(encoding="utf-8"))
            return dados if isinstance(dados, list) else []
        except (OSError, json.JSONDecodeError):
            messagebox.showerror(
                "Erro", "Não foi possível ler usuarios_acesso.json. O arquivo foi preservado."
            )
            return []

    def salvar_usuarios(self):
        self.arquivo_usuarios.parent.mkdir(parents=True, exist_ok=True)
        temporario = self.arquivo_usuarios.with_suffix(".json.tmp")
        temporario.write_text(
            json.dumps(self.usuarios, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
        temporario.replace(self.arquivo_usuarios)

    @staticmethod
    def hash_senha(senha, salt=None):
        salt = salt or os.urandom(16)
        derivada = hashlib.pbkdf2_hmac("sha256", senha.encode("utf-8"), salt, 240000)
        return {
            "salt": base64.b64encode(salt).decode("ascii"),
            "hash": base64.b64encode(derivada).decode("ascii")
        }

    def validar_login(self, login, senha):
        usuario = next((u for u in self.usuarios if u["login"].lower() == login.lower()), None)
        if not usuario:
            return None
        salt = base64.b64decode(usuario["salt"])
        tentativa = hashlib.pbkdf2_hmac("sha256", senha.encode("utf-8"), salt, 240000)
        esperado = base64.b64decode(usuario["hash"])
        return usuario if hmac.compare_digest(tentativa, esperado) else None


    def configurar_estilos(self):
        estilo = ttk.Style()
        estilo.theme_use("clam")
        estilo.configure(
            "Treeview", background=WHITE, foreground=TEXT,
            fieldbackground=WHITE, rowheight=32, font=("Segoe UI", 9)
        )
        estilo.configure(
            "Treeview.Heading", background="#EAF0F7",
            foreground=TEXT, font=("Segoe UI", 9, "bold"), padding=8
        )
        estilo.map("Treeview", background=[("selected", "#D7E9FB")],
                   foreground=[("selected", TEXT)])
        estilo.configure("TCombobox", padding=6)
        estilo.configure("TEntry", padding=7)

    def label(self, parent, texto, **kwargs):
        return tk.Label(parent, text=texto, bg=kwargs.pop("bg", WHITE),
                        fg=kwargs.pop("fg", TEXT),
                        font=kwargs.pop("font", ("Segoe UI", 10)), **kwargs)

    def botao(self, parent, texto, comando, cor=PRIMARY):
        return tk.Button(
            parent, text=texto, command=comando, bg=cor, fg=WHITE,
            activebackground=cor, activeforeground=WHITE, relief="flat",
            bd=0, padx=14, pady=9, font=("Segoe UI", 9, "bold"),
            cursor="hand2"
        )

    # -------------------- Login e usuários --------------------

    def mostrar_login(self):
        self.login_window = tk.Toplevel(self.root)
        self.login_window.title("Acesso | Clínica dos Deuses")
        self.login_window.geometry("440x440")
        self.login_window.resizable(False, False)
        self.login_window.configure(bg=BG)
        self.login_window.protocol("WM_DELETE_WINDOW", self.root.destroy)
        self.login_window.grab_set()

        painel = tk.Frame(self.login_window, bg=WHITE, padx=35, pady=30,
                          highlightbackground=BORDER, highlightthickness=1)
        painel.pack(fill="both", expand=True, padx=25, pady=25)

        self.label(painel, "✚ Clínica dos Deuses", font=("Segoe UI", 21, "bold"),
                   fg=SIDEBAR).pack(pady=(5, 4))
        self.label(painel, "Acesso ao sistema de gestão", fg=MUTED).pack(pady=(0, 22))

        if not self.usuarios:
            self.label(painel, "Primeiro acesso: crie a conta administradora.",
                       fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w")
            texto_botao = "Criar administrador"
        else:
            texto_botao = "Entrar"

        self.label(painel, "Usuário", fg=TEXT).pack(anchor="w", pady=(8, 4))
        self.login_entry = ttk.Entry(painel, font=("Segoe UI", 11))
        self.login_entry.pack(fill="x", ipady=3)

        self.label(painel, "Senha", fg=TEXT).pack(anchor="w", pady=(13, 4))
        self.senha_entry = ttk.Entry(painel, show="•", font=("Segoe UI", 11))
        self.senha_entry.pack(fill="x", ipady=3)
        self.senha_entry.bind("<Return>", lambda e: self.entrar())

        self.botao(painel, texto_botao, self.entrar).pack(fill="x", pady=(22, 8))
        self.label(painel, "As contas de acesso são armazenadas separadamente dos cadastros.",
                   fg=MUTED, font=("Segoe UI", 8)).pack(pady=(10, 0))
        self.login_entry.focus_set()

    def entrar(self):
        login = self.login_entry.get().strip()
        senha = self.senha_entry.get()
        if not login or not senha:
            messagebox.showwarning("Atenção", "Informe usuário e senha.", parent=self.login_window)
            return

        if not self.usuarios:
            if len(senha) < 8:
                messagebox.showwarning("Senha fraca", "Use uma senha com pelo menos 8 caracteres.",
                                       parent=self.login_window)
                return
            credenciais = self.hash_senha(senha)
            self.usuarios.append({
                "nome": "Administrador", "login": login,
                "salt": credenciais["salt"], "hash": credenciais["hash"],
                "perfil": "Administrador"
            })
            self.salvar_usuarios()
            usuario = self.usuarios[0]
        else:
            usuario = self.validar_login(login, senha)
            if not usuario:
                messagebox.showerror("Acesso negado", "Usuário ou senha incorretos.",
                                     parent=self.login_window)
                return

        self.usuario_logado = usuario
        self.login_window.grab_release()
        self.login_window.destroy()
        self.root.deiconify()
        self.criar_layout()
        self.abrir_pagina("Dashboard")

    def criar_usuario(self):
        janela = self.dialogo("Criar usuário do sistema", 430, 360)
        campos = {}
        for chave, titulo in [("nome", "Nome completo"), ("login", "Nome de usuário"),
                              ("senha", "Senha (mínimo 8 caracteres)")]:
            self.label(janela, titulo).pack(anchor="w", pady=(9, 3))
            entrada = ttk.Entry(janela, **({"show": "•"} if chave == "senha" else {}))
            entrada.pack(fill="x")
            campos[chave] = entrada

        def salvar():
            nome = campos["nome"].get().strip()
            login = campos["login"].get().strip()
            senha = campos["senha"].get()
            if not nome or not login or len(senha) < 8:
                messagebox.showwarning("Dados inválidos",
                    "Preencha nome, usuário e senha com pelo menos 8 caracteres.", parent=janela)
                return
            if any(u["login"].lower() == login.lower() for u in self.usuarios):
                messagebox.showwarning("Usuário existente", "Esse nome de usuário já está em uso.",
                                       parent=janela)
                return
            credenciais = self.hash_senha(senha)
            self.usuarios.append({
                "nome": nome, "login": login, "salt": credenciais["salt"],
                "hash": credenciais["hash"], "perfil": "Funcionário"
            })
            self.salvar_usuarios()
            janela.destroy()
            messagebox.showinfo("Sucesso", "Usuário criado com sucesso.")

        self.botao(janela, "Criar usuário", salvar).pack(fill="x", pady=20)

    def listar_usuarios(self):
        janela = self.dialogo("Usuários com acesso ao sistema", 700, 420)
        tabela = self.criar_tabela(janela, ("nome", "login", "perfil"),
                                   ("Nome", "Usuário", "Perfil"))
        for u in self.usuarios:
            tabela.insert("", "end", values=(u["nome"], u["login"], u["perfil"]))
        barra = tk.Frame(janela, bg=WHITE)
        barra.pack(fill="x", padx=15, pady=10)

        def excluir():
            selecao = tabela.selection()
            if not selecao:
                messagebox.showwarning("Atenção", "Selecione um usuário.", parent=janela)
                return
            login = tabela.item(selecao[0], "values")[1]
            if login == self.usuario_logado["login"]:
                messagebox.showwarning("Atenção", "Não é possível excluir a própria conta.",
                                       parent=janela)
                return
            if not messagebox.askyesno("Confirmar", f"Excluir o acesso de {login}?", parent=janela):
                return
            self.usuarios = [u for u in self.usuarios if u["login"] != login]
            self.salvar_usuarios()
            tabela.delete(selecao[0])

        self.botao(barra, "Excluir acesso selecionado", excluir, "#B94A48").pack(side="right")

    # -------------------- Layout --------------------

    def criar_layout(self):
        self.sidebar = tk.Frame(self.root, bg=SIDEBAR, width=235)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.label(self.sidebar, "✚ Clínica dos Deuses", bg=SIDEBAR, fg=WHITE,
                   font=("Segoe UI", 17, "bold")).pack(pady=(30, 5), padx=8)
        self.label(self.sidebar, "SISTEMA DE GESTÃO", bg=SIDEBAR, fg="#91A8C8",
                   font=("Segoe UI", 8)).pack(pady=(0, 25))

        menus = [
            ("⌂", "Dashboard"), ("♙", "Pacientes"), ("✚", "Profissionais"),
            ("▣", "Clínicas"), ("▤", "Atendimentos"), ("⚕", "Procedimentos"),
            ("R$", "Pagamentos"), ("▥", "Relatórios"), ("⚙", "Usuários")
        ]
        for icone, nome in menus:
            tk.Button(
                self.sidebar, text=f"  {icone}   {nome}", anchor="w",
                bg=SIDEBAR, fg="#DCE6F4", activebackground="#29466D",
                activeforeground=WHITE, relief="flat", bd=0,
                font=("Segoe UI", 10), padx=17, pady=11, cursor="hand2",
                command=lambda n=nome: self.abrir_pagina(n)
            ).pack(fill="x", padx=9, pady=1)

        rodape = tk.Frame(self.sidebar, bg=SIDEBAR)
        rodape.pack(side="bottom", fill="x", pady=15, padx=15)
        self.label(rodape, self.usuario_logado["nome"], bg=SIDEBAR, fg=WHITE,
                   font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.label(rodape, self.usuario_logado["perfil"], bg=SIDEBAR,
                   fg="#91A8C8", font=("Segoe UI", 8)).pack(anchor="w")

        self.conteudo = tk.Frame(self.root, bg=BG)
        self.conteudo.pack(side="right", fill="both", expand=True)

    def limpar_conteudo(self):
        for widget in self.conteudo.winfo_children():
            widget.destroy()

    def cabecalho(self, titulo, subtitulo):
        self.label(self.conteudo, titulo, bg=BG, fg=TEXT,
                   font=("Segoe UI", 23, "bold")).pack(anchor="w", padx=28, pady=(23, 3))
        self.label(self.conteudo, subtitulo, bg=BG, fg=MUTED,
                   font=("Segoe UI", 10)).pack(anchor="w", padx=28, pady=(0, 15))

    def abrir_pagina(self, pagina):
        self.limpar_conteudo()
        paginas = {
            "Dashboard": self.pagina_dashboard,
            "Pacientes": self.pagina_pacientes,
            "Profissionais": self.pagina_profissionais,
            "Clínicas": self.pagina_clinicas,
            "Atendimentos": self.pagina_atendimentos,
            "Procedimentos": self.pagina_procedimentos,
            "Pagamentos": self.pagina_pagamentos,
            "Relatórios": self.pagina_relatorios,
            "Usuários": self.pagina_usuarios
        }
        paginas[pagina]()

    def criar_tabela(self, parent, colunas, titulos):
        frame = tk.Frame(parent, bg=WHITE)
        frame.pack(fill="both", expand=True, padx=15, pady=10)
        tabela = ttk.Treeview(frame, columns=colunas, show="headings")
        for coluna, titulo in zip(colunas, titulos):
            tabela.heading(coluna, text=titulo)
            tabela.column(coluna, width=120, anchor="center")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=tabela.yview)
        tabela.configure(yscrollcommand=scroll.set)
        tabela.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        return tabela

    def dialogo(self, titulo, largura=500, altura=500):
        janela = tk.Toplevel(self.root)
        janela.title(titulo)
        janela.geometry(f"{largura}x{altura}")
        janela.configure(bg=WHITE)
        janela.transient(self.root)
        janela.grab_set()
        return janela

    def formulario(self, parent, campos):
        entradas = {}
        grade = tk.Frame(parent, bg=WHITE)
        grade.pack(fill="x", padx=18, pady=8)
        for i, (chave, titulo) in enumerate(campos):
            linha, coluna = divmod(i, 2)
            self.label(grade, titulo).grid(row=linha*2, column=coluna, sticky="w",
                                           padx=8, pady=(7, 3))
            entrada = ttk.Entry(grade)
            entrada.grid(row=linha*2+1, column=coluna, sticky="ew",
                         padx=8, pady=(0, 8), ipady=3)
            entradas[chave] = entrada
        grade.grid_columnconfigure(0, weight=1)
        grade.grid_columnconfigure(1, weight=1)
        return entradas

    def valor(self, entradas, chave):
        return entradas[chave].get().strip()

    # -------------------- Dashboard --------------------

    def pagina_dashboard(self):
        self.cabecalho("Dashboard", "Visão geral da clínica e dos registros cadastrados.")
        cards = tk.Frame(self.conteudo, bg=BG)
        cards.pack(fill="x", padx=20)
        pacientes = sum(isinstance(p, Paciente) for p in self.pessoas.listar())
        profissionais = sum(isinstance(p, Profissional) for p in self.pessoas.listar())
        dados = [
            ("Pacientes", pacientes), ("Profissionais", profissionais),
            ("Atendimentos", len(self.atendimentos.listar())),
            ("Clínicas", len(self.clinicas.listar()))
        ]
        for titulo, numero in dados:
            card = tk.Frame(cards, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
            card.pack(side="left", fill="both", expand=True, padx=7, ipady=12)
            self.label(card, titulo, fg=MUTED).pack(anchor="w", padx=15, pady=(10, 4))
            self.label(card, str(numero), fg=TEXT,
                       font=("Segoe UI", 22, "bold")).pack(anchor="w", padx=15, pady=(0, 8))

        area = tk.Frame(self.conteudo, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        area.pack(fill="both", expand=True, padx=27, pady=22)
        self.label(area, "Próximos atendimentos", font=("Segoe UI", 13, "bold")).pack(
            anchor="w", padx=15, pady=12)
        tabela = self.criar_tabela(area, ("paciente", "profissional", "clinica", "data", "hora"),
                                   ("Paciente", "Profissional", "Clínica", "Data", "Horário"))
        futuros = sorted(self.atendimentos.listar(), key=lambda a: (a.data, a.horario_inicio))
        for a in futuros[:100]:
            tabela.insert("", "end", values=(
                a.paciente.nome, a.profissional.nome, a.clinica.nome,
                a.data.strftime("%d/%m/%Y"), a.horario_inicio
            ))

    # -------------------- Pacientes e profissionais --------------------

    def pagina_pacientes(self):
        self.cabecalho("Pacientes", "Cadastre, consulte, altere e exclua pacientes.")
        barra = tk.Frame(self.conteudo, bg=BG)
        barra.pack(fill="x", padx=27)
        busca = ttk.Entry(barra)
        busca.pack(side="left", fill="x", expand=True, ipady=5)
        busca.insert(0, "Pesquisar por nome ou CPF...")
        tabela = self.criar_tabela(self.conteudo,
            ("nome", "cpf", "celular", "idade"),
            ("Nome", "CPF", "Celular", "Idade"))

        def atualizar(filtro=""):
            tabela.delete(*tabela.get_children())
            for p in self.pessoas.listar():
                if isinstance(p, Paciente) and (
                    filtro.lower() in p.nome.lower() or filtro in p.cpf
                ):
                    tabela.insert("", "end", iid=p.cpf,
                                  values=(p.nome, p.cpf, p.celular, p.idade))

        def pesquisar(event=None):
            termo = busca.get().strip()
            if termo == "Pesquisar por nome ou CPF...":
                termo = ""
            atualizar(termo)

        busca.bind("<KeyRelease>", pesquisar)
        self.botao(barra, "+ Novo paciente", lambda: self.form_paciente(atualizar)).pack(
            side="left", padx=8)
        acoes = tk.Frame(self.conteudo, bg=BG)
        acoes.pack(fill="x", padx=27, pady=(0, 10))

        def selecionado():
            sel = tabela.selection()
            if not sel:
                messagebox.showwarning("Atenção", "Selecione um paciente.")
                return None
            return next((p for p in self.pessoas.listar()
                         if isinstance(p, Paciente) and p.cpf == sel[0]), None)

        self.botao(acoes, "Editar", lambda: self.form_paciente(atualizar, selecionado()),
                   "#64748B").pack(side="left", padx=(0, 7))
        self.botao(acoes, "Excluir", lambda: self.excluir_pessoa(selecionado(), atualizar),
                   "#B94A48").pack(side="left")
        atualizar()

    def form_paciente(self, atualizar, paciente=None):
        janela = self.dialogo("Editar paciente" if paciente else "Novo paciente", 560, 390)
        entradas = self.formulario(janela, [
            ("nome", "Nome completo"), ("celular", "Celular"),
            ("cpf", "CPF"), ("idade", "Idade")
        ])
        if paciente:
            for k in entradas:
                entradas[k].insert(0, str(getattr(paciente, k)))
            entradas["cpf"].configure(state="disabled")

        def salvar():
            nome, celular = self.valor(entradas, "nome"), self.valor(entradas, "celular")
            cpf = paciente.cpf if paciente else self.valor(entradas, "cpf")
            try:
                idade = int(self.valor(entradas, "idade"))
                if not nome or not celular or not cpf or idade < 0:
                    raise ValueError("Preencha todos os campos corretamente.")
                if paciente:
                    paciente.alterar(nome, celular, cpf, idade)
                else:
                    if any(p.cpf == cpf for p in self.pessoas.listar()):
                        raise ValueError("Já existe uma pessoa cadastrada com esse CPF.")
                    self.pessoas.incluir(Paciente(nome, celular, cpf, idade))
                self.salvar_dados()
                janela.destroy()
                atualizar()
            except (ValueError, TypeError) as erro:
                messagebox.showerror("Não foi possível salvar", str(erro), parent=janela)

        self.botao(janela, "Salvar paciente", salvar).pack(fill="x", padx=25, pady=15)

    def pagina_profissionais(self):
        self.cabecalho("Profissionais", "Gerencie os profissionais que realizam atendimentos.")
        barra = tk.Frame(self.conteudo, bg=BG)
        barra.pack(fill="x", padx=27)
        tabela = self.criar_tabela(self.conteudo,
            ("nome", "cpf", "celular", "especialidade", "registro"),
            ("Nome", "CPF", "Celular", "Especialidade", "Registro"))
        self.botao(barra, "+ Novo profissional",
                   lambda: self.form_profissional(atualizar)).pack(side="left")

        def atualizar():
            tabela.delete(*tabela.get_children())
            for p in self.pessoas.listar():
                if isinstance(p, Profissional):
                    tabela.insert("", "end", iid=p.cpf,
                        values=(p.nome, p.cpf, p.celular, p.especialidade, p.registro_profissional))

        def selecionado():
            sel = tabela.selection()
            if not sel:
                messagebox.showwarning("Atenção", "Selecione um profissional.")
                return None
            return next((p for p in self.pessoas.listar()
                         if isinstance(p, Profissional) and p.cpf == sel[0]), None)

        acoes = tk.Frame(self.conteudo, bg=BG)
        acoes.pack(fill="x", padx=27, pady=8)
        self.botao(acoes, "Editar", lambda: self.form_profissional(atualizar, selecionado()),
                   "#64748B").pack(side="left", padx=(0, 7))
        self.botao(acoes, "Excluir", lambda: self.excluir_pessoa(selecionado(), atualizar),
                   "#B94A48").pack(side="left")
        atualizar()

    def form_profissional(self, atualizar, profissional=None):
        janela = self.dialogo("Profissional", 560, 430)
        entradas = self.formulario(janela, [
            ("nome", "Nome completo"), ("celular", "Celular"),
            ("cpf", "CPF"), ("especialidade", "Especialidade"),
            ("registro", "Registro profissional")
        ])
        if profissional:
            valores = {"nome": profissional.nome, "celular": profissional.celular,
                       "cpf": profissional.cpf, "especialidade": profissional.especialidade,
                       "registro": profissional.registro_profissional}
            for k, v in valores.items():
                entradas[k].insert(0, str(v))
            entradas["cpf"].configure(state="disabled")

        def salvar():
            cpf = profissional.cpf if profissional else self.valor(entradas, "cpf")
            try:
                nome = self.valor(entradas, "nome")
                celular = self.valor(entradas, "celular")
                especialidade = self.valor(entradas, "especialidade")
                registro = self.valor(entradas, "registro")
                if not all((nome, celular, cpf, especialidade, registro)):
                    raise ValueError("Preencha todos os campos.")
                if profissional:
                    profissional.alterar(nome, celular, cpf, especialidade, registro)
                else:
                    if any(p.cpf == cpf for p in self.pessoas.listar()):
                        raise ValueError("Já existe uma pessoa cadastrada com esse CPF.")
                    self.pessoas.incluir(Profissional(nome, celular, cpf, especialidade, registro))
                self.salvar_dados()
                janela.destroy()
                atualizar()
            except (ValueError, TypeError) as erro:
                messagebox.showerror("Erro", str(erro), parent=janela)

        self.botao(janela, "Salvar profissional", salvar).pack(fill="x", padx=25, pady=15)

    def excluir_pessoa(self, pessoa, atualizar):
        if pessoa is None:
            return
        if any(a.paciente is pessoa or a.profissional is pessoa for a in self.atendimentos.listar()):
            messagebox.showerror("Não permitido",
                "Esta pessoa está vinculada a um atendimento. Exclua ou ajuste o atendimento primeiro.")
            return
        if messagebox.askyesno("Confirmar exclusão", f"Excluir {pessoa.nome}?"):
            self.pessoas.excluir(pessoa.cpf)
            self.salvar_dados()
            atualizar()

    # -------------------- Clínicas --------------------

    def pagina_clinicas(self):
        self.cabecalho("Clínicas", "Cadastre e gerencie as unidades de atendimento.")
        barra = tk.Frame(self.conteudo, bg=BG)
        barra.pack(fill="x", padx=27)
        tabela = self.criar_tabela(self.conteudo,
            ("nome", "cidade", "descricao", "abertura", "fechamento"),
            ("Clínica", "Cidade", "Descrição", "Abertura", "Fechamento"))
        self.botao(barra, "+ Nova clínica", lambda: self.form_clinica(atualizar)).pack(side="left")

        def atualizar():
            tabela.delete(*tabela.get_children())
            for i, c in enumerate(self.clinicas.listar()):
                tabela.insert("", "end", iid=str(i),
                    values=(c.nome, c.cidade, c.descricao, c.abertura, c.fechamento))

        def excluir():
            sel = tabela.selection()
            if not sel:
                messagebox.showwarning("Atenção", "Selecione uma clínica.")
                return
            c = self.clinicas.listar()[int(sel[0])]
            if messagebox.askyesno("Confirmar", f"Excluir a clínica {c.nome}?"):
                try:
                    self.clinicas.excluir(c.nome)
                    self.salvar_dados()
                    atualizar()
                except ValueError as erro:
                    messagebox.showerror("Não foi possível excluir", str(erro))

        self.botao(barra, "Excluir selecionada", excluir, "#B94A48").pack(side="left", padx=8)
        atualizar()

    def form_clinica(self, atualizar):
        janela = self.dialogo("Nova clínica", 560, 420)
        entradas = self.formulario(janela, [
            ("nome", "Nome"), ("cidade", "Cidade"), ("descricao", "Descrição"),
            ("abertura", "Abertura (HH:MM)"), ("fechamento", "Fechamento (HH:MM)")
        ])
        entradas["abertura"].insert(0, "08:00")
        entradas["fechamento"].insert(0, "18:00")

        def salvar():
            valores = {k: self.valor(entradas, k) for k in entradas}
            if not all(valores.values()):
                messagebox.showwarning("Atenção", "Preencha todos os campos.", parent=janela)
                return
            if any(c.nome.lower() == valores["nome"].lower() for c in self.clinicas.listar()):
                messagebox.showwarning("Atenção", "Já existe uma clínica com esse nome.", parent=janela)
                return
            try:
                self.clinicas.incluir(Clinica(**valores))
                self.salvar_dados()
                janela.destroy()
                atualizar()
            except (ValueError, TypeError) as erro:
                messagebox.showerror("Erro", str(erro), parent=janela)

        self.botao(janela, "Salvar clínica", salvar).pack(fill="x", padx=25, pady=15)

    # -------------------- Tipos e atendimentos --------------------

    def garantir_tipo(self):
        if not self.tipos:
            messagebox.showwarning("Tipos de atendimento",
                "Cadastre pelo menos um tipo de atendimento antes de agendar.")
            self.form_tipo()
            return bool(self.tipos)
        return True

    def form_tipo(self):
        janela = self.dialogo("Novo tipo de atendimento", 480, 300)
        entradas = self.formulario(janela, [("nome", "Nome"), ("descricao", "Descrição")])

        def salvar():
            nome, descricao = self.valor(entradas, "nome"), self.valor(entradas, "descricao")
            if not nome or not descricao:
                messagebox.showwarning("Atenção", "Preencha nome e descrição.", parent=janela)
                return
            if any(t.nome.lower() == nome.lower() for t in self.tipos):
                messagebox.showwarning("Atenção", "Esse tipo já existe.", parent=janela)
                return
            self.tipos.append(TipoAtendimento(nome, descricao))
            self.salvar_dados()
            janela.destroy()
        self.botao(janela, "Salvar tipo", salvar).pack(fill="x", padx=25, pady=15)

    def pagina_atendimentos(self):
        self.cabecalho("Atendimentos", "Agende consultas e acompanhe os horários.")
        barra = tk.Frame(self.conteudo, bg=BG)
        barra.pack(fill="x", padx=27)
        self.botao(barra, "+ Agendar consulta", lambda: self.form_atendimento(atualizar)).pack(side="left")
        self.botao(barra, "Novo tipo de atendimento", self.form_tipo, "#64748B").pack(side="left", padx=8)
        tabela = self.criar_tabela(self.conteudo,
            ("paciente", "profissional", "clinica", "tipo", "data", "horario", "valor", "saldo"),
            ("Paciente", "Profissional", "Clínica", "Tipo", "Data", "Horário", "Valor", "Saldo"))

        def atualizar():
            tabela.delete(*tabela.get_children())
            for i, a in enumerate(self.atendimentos.listar()):
                tabela.insert("", "end", iid=str(i), values=(
                    a.paciente.nome, a.profissional.nome, a.clinica.nome,
                    a.tipo_atendimento.nome, a.data.strftime("%d/%m/%Y"),
                    f"{a.horario_inicio}-{a.horario_fim}",
                    f"R$ {a.valor:.2f}", f"R$ {a.valor_restante:.2f}"
                ))

        def excluir():
            sel = tabela.selection()
            if not sel:
                messagebox.showwarning("Atenção", "Selecione um atendimento.")
                return
            a = self.atendimentos.listar()[int(sel[0])]
            if messagebox.askyesno("Confirmar", "Excluir o atendimento selecionado?"):
                for proc in list(self.procedimentos.listar()):
                    if proc.atendimento is a:
                        self.procedimentos.excluir(proc)
                for pag in list(self.pagamentos.listar()):
                    if pag.atendimento is a:
                        self.pagamentos.excluir(pag)
                self.atendimentos.excluir(a)
                self.salvar_dados()
                atualizar()

        self.botao(barra, "Excluir selecionado", excluir, "#B94A48").pack(side="left")
        atualizar()

    def form_atendimento(self, atualizar):
        pacientes = [p for p in self.pessoas.listar() if isinstance(p, Paciente)]
        profissionais = [p for p in self.pessoas.listar() if isinstance(p, Profissional)]
        clinicas = self.clinicas.listar()
        if not pacientes or not profissionais or not clinicas:
            messagebox.showwarning("Cadastros necessários",
                "Cadastre pelo menos um paciente, um profissional e uma clínica antes de agendar.")
            return
        if not self.garantir_tipo():
            return

        janela = self.dialogo("Agendar consulta", 600, 600)
        self.label(janela, "Paciente").pack(anchor="w", padx=25, pady=(12, 3))
        cb_paciente = ttk.Combobox(janela, state="readonly",
                                   values=[f"{p.nome} | {p.cpf}" for p in pacientes])
        cb_paciente.pack(fill="x", padx=25)
        self.label(janela, "Profissional").pack(anchor="w", padx=25, pady=(10, 3))
        cb_prof = ttk.Combobox(janela, state="readonly",
                               values=[f"{p.nome} | {p.especialidade}" for p in profissionais])
        cb_prof.pack(fill="x", padx=25)
        self.label(janela, "Clínica").pack(anchor="w", padx=25, pady=(10, 3))
        cb_clinica = ttk.Combobox(janela, state="readonly",
                                  values=[f"{c.nome} | {c.cidade}" for c in clinicas])
        cb_clinica.pack(fill="x", padx=25)
        self.label(janela, "Tipo de atendimento").pack(anchor="w", padx=25, pady=(10, 3))
        cb_tipo = ttk.Combobox(janela, state="readonly", values=[t.nome for t in self.tipos])
        cb_tipo.pack(fill="x", padx=25)

        entradas = self.formulario(janela, [
            ("data", "Data (AAAA-MM-DD)"), ("inicio", "Horário inicial (HH:MM)"),
            ("fim", "Horário final (HH:MM)"), ("valor", "Valor (R$)")
        ])
        entradas["data"].insert(0, date.today().isoformat())
        entradas["inicio"].insert(0, "08:00")
        entradas["fim"].insert(0, "09:00")
        cb_paciente.current(0)
        cb_prof.current(0)
        cb_clinica.current(0)
        cb_tipo.current(0)

        def salvar():
            try:
                paciente = pacientes[cb_paciente.current()]
                profissional = profissionais[cb_prof.current()]
                clinica = clinicas[cb_clinica.current()]
                tipo = self.tipos[cb_tipo.current()]
                data_at = date.fromisoformat(self.valor(entradas, "data"))
                inicio, fim = self.valor(entradas, "inicio"), self.valor(entradas, "fim")
                datetime.strptime(inicio, "%H:%M")
                datetime.strptime(fim, "%H:%M")
                valor = float(self.valor(entradas, "valor").replace(",", "."))
                if not inicio < fim:
                    raise ValueError("O horário final deve ser posterior ao inicial.")
                if not (clinica.abertura <= inicio and fim <= clinica.fechamento):
                    raise ValueError("O horário precisa estar dentro do funcionamento da clínica.")
                conflito = any(
                    a.profissional is profissional and a.data == data_at
                    and inicio < a.horario_fim and fim > a.horario_inicio
                    for a in self.atendimentos.listar()
                )
                if conflito:
                    raise ValueError("Esse profissional já possui atendimento nesse horário.")
                atendimento = Atendimento(clinica, paciente, profissional, data_at,
                                           inicio, fim, tipo, valor)
                self.atendimentos.incluir(atendimento)
                self.salvar_dados()
                janela.destroy()
                atualizar()
            except (ValueError, TypeError, IndexError) as erro:
                messagebox.showerror("Não foi possível agendar", str(erro), parent=janela)

        self.botao(janela, "Confirmar agendamento", salvar).pack(fill="x", padx=25, pady=18)

    # -------------------- Procedimentos --------------------

    def pagina_procedimentos(self):
        self.cabecalho("Procedimentos", "Registre procedimentos realizados em atendimentos.")
        barra = tk.Frame(self.conteudo, bg=BG)
        barra.pack(fill="x", padx=27)
        self.botao(barra, "+ Registrar procedimento", lambda: self.form_procedimento(atualizar)).pack(side="left")
        tabela = self.criar_tabela(self.conteudo,
            ("descricao", "profissional", "paciente", "data", "custo"),
            ("Descrição", "Profissional", "Paciente", "Atendimento", "Custo"))

        def atualizar():
            tabela.delete(*tabela.get_children())
            for i, p in enumerate(self.procedimentos.listar()):
                tabela.insert("", "end", iid=str(i), values=(
                    p.descricao, p.profissional.nome, p.atendimento.paciente.nome,
                    p.atendimento.data.strftime("%d/%m/%Y"), f"R$ {p.custo:.2f}"))

        def excluir():
            sel = tabela.selection()
            if not sel:
                messagebox.showwarning("Atenção", "Selecione um procedimento.")
                return
            p = self.procedimentos.listar()[int(sel[0])]
            if messagebox.askyesno("Confirmar", "Excluir procedimento selecionado?"):
                self.procedimentos.excluir(p)
                self.salvar_dados()
                atualizar()

        self.botao(barra, "Excluir selecionado", excluir, "#B94A48").pack(side="left", padx=8)
        atualizar()

    def form_procedimento(self, atualizar):
        atendimentos = self.atendimentos.listar()
        profissionais = [p for p in self.pessoas.listar() if isinstance(p, Profissional)]
        if not atendimentos or not profissionais:
            messagebox.showwarning("Atenção", "Cadastre atendimentos e profissionais primeiro.")
            return
        janela = self.dialogo("Registrar procedimento", 560, 430)
        self.label(janela, "Atendimento").pack(anchor="w", padx=25, pady=(12, 3))
        cb_at = ttk.Combobox(janela, state="readonly",
            values=[f"{a.paciente.nome} | {a.data} | {a.clinica.nome}" for a in atendimentos])
        cb_at.current(0); cb_at.pack(fill="x", padx=25)
        self.label(janela, "Profissional responsável").pack(anchor="w", padx=25, pady=(10, 3))
        cb_prof = ttk.Combobox(janela, state="readonly",
            values=[f"{p.nome} | {p.especialidade}" for p in profissionais])
        cb_prof.current(0); cb_prof.pack(fill="x", padx=25)
        entradas = self.formulario(janela, [("descricao", "Descrição"), ("custo", "Custo (R$)")])

        def salvar():
            try:
                descricao = self.valor(entradas, "descricao")
                custo = float(self.valor(entradas, "custo").replace(",", "."))
                proc = Procedimento(descricao, custo, profissionais[cb_prof.current()])
                self.procedimentos.incluir(proc, atendimentos[cb_at.current()])
                self.salvar_dados()
                janela.destroy()
                atualizar()
            except (ValueError, TypeError) as erro:
                messagebox.showerror("Erro", str(erro), parent=janela)
        self.botao(janela, "Salvar procedimento", salvar).pack(fill="x", padx=25, pady=15)

    # -------------------- Pagamentos --------------------

    def pagina_pagamentos(self):
        self.cabecalho("Pagamentos", "Registre pagamentos e acompanhe os saldos dos atendimentos.")
        barra = tk.Frame(self.conteudo, bg=BG)
        barra.pack(fill="x", padx=27)
        self.botao(barra, "+ Registrar pagamento", lambda: self.form_pagamento(atualizar)).pack(side="left")
        tabela = self.criar_tabela(self.conteudo,
            ("paciente", "data", "modalidade", "valor", "saldo"),
            ("Paciente", "Data", "Modalidade", "Valor pago", "Saldo restante"))

        def atualizar():
            tabela.delete(*tabela.get_children())
            for i, p in enumerate(self.pagamentos.listar()):
                tabela.insert("", "end", iid=str(i), values=(
                    p.paciente.nome, p.data.strftime("%d/%m/%Y"), p.modalidade(),
                    f"R$ {p.valor_pago:.2f}", f"R$ {p.atendimento.valor_restante:.2f}"))

        def excluir():
            sel = tabela.selection()
            if not sel:
                messagebox.showwarning("Atenção", "Selecione um pagamento.")
                return
            p = self.pagamentos.listar()[int(sel[0])]
            if messagebox.askyesno("Confirmar", "Excluir pagamento selecionado?"):
                self.pagamentos.excluir(p)
                self.salvar_dados()
                atualizar()

        self.botao(barra, "Excluir selecionado", excluir, "#B94A48").pack(side="left", padx=8)
        atualizar()

    def form_pagamento(self, atualizar):
        atendimentos = [a for a in self.atendimentos.listar() if a.valor_restante > 0]
        if not atendimentos:
            messagebox.showwarning("Sem saldo", "Não há atendimentos com saldo pendente.")
            return
        janela = self.dialogo("Registrar pagamento", 560, 500)
        self.label(janela, "Atendimento").pack(anchor="w", padx=25, pady=(12, 3))
        cb = ttk.Combobox(janela, state="readonly",
            values=[f"{a.paciente.nome} | {a.data} | Saldo R$ {a.valor_restante:.2f}" for a in atendimentos])
        cb.current(0); cb.pack(fill="x", padx=25)
        entradas = self.formulario(janela, [("valor", "Valor pago (R$)")])
        self.label(janela, "Forma de pagamento").pack(anchor="w", padx=25, pady=(8, 3))
        modalidade = ttk.Combobox(janela, state="readonly",
                                  values=["Dinheiro", "PIX", "Cartão"])
        modalidade.current(0); modalidade.pack(fill="x", padx=25)
        extras = tk.Frame(janela, bg=WHITE)
        extras.pack(fill="x", padx=17, pady=5)
        extra_entries = {}

        def campos_extra(event=None):
            for w in extras.winfo_children():
                w.destroy()
            extra_entries.clear()
            tipo = modalidade.get()
            campos = [("cpf", "CPF do pagador")] if tipo == "PIX" else (
                [("numero", "Número do cartão"), ("bandeira", "Bandeira")] if tipo == "Cartão" else [])
            for chave, titulo in campos:
                self.label(extras, titulo).pack(anchor="w", pady=(5, 2))
                ent = ttk.Entry(extras)
                ent.pack(fill="x")
                extra_entries[chave] = ent

        modalidade.bind("<<ComboboxSelected>>", campos_extra)
        campos_extra()

        def salvar():
            try:
                atendimento = atendimentos[cb.current()]
                valor = float(self.valor(entradas, "valor").replace(",", "."))
                hoje = date.today()
                tipo = modalidade.get()
                if tipo == "Dinheiro":
                    pagamento = PagamentoDinheiro(hoje, atendimento, valor)
                elif tipo == "PIX":
                    pagamento = PagamentoPix(hoje, atendimento, valor,
                                              extra_entries["cpf"].get().strip())
                else:
                    pagamento = PagamentoCartao(hoje, atendimento, valor,
                        extra_entries["numero"].get().strip(),
                        extra_entries["bandeira"].get().strip())
                self.pagamentos.incluir(pagamento)
                self.salvar_dados()
                janela.destroy()
                atualizar()
            except (ValueError, TypeError, KeyError) as erro:
                messagebox.showerror("Não foi possível registrar", str(erro), parent=janela)
        self.botao(janela, "Confirmar pagamento", salvar).pack(fill="x", padx=25, pady=18)

    # -------------------- Relatórios e usuários --------------------

    def pagina_relatorios(self):
        self.cabecalho("Relatórios", "Resumo financeiro e operacional com base nos dados salvos.")
        total_recebido = sum(p.valor_pago for p in self.pagamentos.listar())
        saldo = sum(a.valor_restante for a in self.atendimentos.listar())
        total_procedimentos = sum(p.custo for p in self.procedimentos.listar())
        itens = [
            ("Pacientes", sum(isinstance(p, Paciente) for p in self.pessoas.listar())),
            ("Profissionais", sum(isinstance(p, Profissional) for p in self.pessoas.listar())),
            ("Atendimentos", len(self.atendimentos.listar())),
            ("Procedimentos", len(self.procedimentos.listar())),
            ("Total recebido", f"R$ {total_recebido:.2f}"),
            ("Saldo pendente", f"R$ {saldo:.2f}"),
            ("Custos de procedimentos", f"R$ {total_procedimentos:.2f}")
        ]
        area = tk.Frame(self.conteudo, bg=WHITE, padx=20, pady=15)
        area.pack(fill="x", padx=27, pady=10)
        for titulo, valor in itens:
            linha = tk.Frame(area, bg=WHITE)
            linha.pack(fill="x", pady=8)
            self.label(linha, titulo, fg=MUTED).pack(side="left")
            self.label(linha, str(valor), font=("Segoe UI", 11, "bold")).pack(side="right")

    def pagina_usuarios(self):
        if self.usuario_logado.get("perfil") != "Administrador":
            messagebox.showwarning(
                "Acesso restrito",
                "Somente o administrador pode gerenciar contas de acesso."
            )
            self.abrir_pagina("Dashboard")
            return
        self.cabecalho("Usuários do sistema", "Crie e remova contas de acesso ao Clínica dos Deuses.")
        area = tk.Frame(self.conteudo, bg=WHITE, padx=20, pady=18)
        area.pack(fill="x", padx=27, pady=10)
        self.label(area, "Gerencie quem pode entrar no sistema com usuário e senha.",
                   font=("Segoe UI", 11)).pack(anchor="w", pady=(0, 15))
        self.botao(area, "+ Criar usuário", self.criar_usuario).pack(side="left")
        self.botao(area, "Listar / excluir usuários", self.listar_usuarios,
                   "#64748B").pack(side="left", padx=8)


if __name__ == "__main__":
    root = tk.Tk()
    try:
        app = InterfaceClinica(root)
        root.mainloop()
    except Exception as erro:
        messagebox.showerror("Erro ao iniciar", str(erro))
        raise
