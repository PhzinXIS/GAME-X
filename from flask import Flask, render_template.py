import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from datetime import datetime
import re

class SistemaLojaGames:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Game-X - Sistema de Gerenciamento")
        self.root.geometry("1200x700")
        self.root.configure(bg='#2c3e50')
        
        # Cores
        self.cor_primaria = '#2c3e50'  # Cinza escuro
        self.cor_secundaria = '#e74c3c'  # Vermelho
        self.cor_terciaria = '#ecf0f1'  # Cinza claro
        
        # Conexão com banco de dados
        self.conexao = None
        self.usuario_logado = None
        self.tipo_usuario = None
        
        self.conectar_banco()
        self.criar_tela_login()
    
    def conectar_banco(self):
        try:
            self.conexao = mysql.connector.connect(
                host='localhost',
                user='root',
                password='',
                database='loja_games'
            )
        except mysql.connector.Error as err:
            messagebox.showerror("Erro", f"Erro ao conectar com o banco: {err}")
    
    def criar_tela_login(self):
        self.limpar_tela()
        
        # Frame principal
        frame = tk.Frame(self.root, bg=self.cor_primaria, padx=50, pady=50)
        frame.pack(expand=True, fill='both')
        
        # Logo
        lbl_logo = tk.Label(frame, text="🎮 GAME-X", font=('Arial', 24, 'bold'),
                           fg='white', bg=self.cor_primaria)
        lbl_logo.pack(pady=20)
        
        # Título
        lbl_titulo = tk.Label(frame, text="Olá, seja bem vindo!", font=('Arial', 16),
                             fg='white', bg=self.cor_primaria)
        lbl_titulo.pack(pady=10)
        
        # Frame do formulário
        form_frame = tk.Frame(frame, bg=self.cor_primaria)
        form_frame.pack(pady=30)
        
        # Login
        lbl_login = tk.Label(form_frame, text="Login (email):", font=('Arial', 12),
                            fg='white', bg=self.cor_primaria, anchor='w')
        lbl_login.grid(row=0, column=0, sticky='w', pady=5)
        self.entry_login = tk.Entry(form_frame, width=30, font=('Arial', 12))
        self.entry_login.grid(row=0, column=1, pady=5, padx=10)
        
        # Senha
        lbl_senha = tk.Label(form_frame, text="Senha:", font=('Arial', 12),
                            fg='white', bg=self.cor_primaria, anchor='w')
        lbl_senha.grid(row=1, column=0, sticky='w', pady=5)
        self.entry_senha = tk.Entry(form_frame, width=30, font=('Arial', 12), show='*')
        self.entry_senha.grid(row=1, column=1, pady=5, padx=10)
        
        # Botões
        btn_frame = tk.Frame(frame, bg=self.cor_primaria)
        btn_frame.pack(pady=20)
        
        btn_login = tk.Button(btn_frame, text="CONFIRMAR", font=('Arial', 12, 'bold'),
                             bg=self.cor_secundaria, fg='white', width=15,
                             command=self.fazer_login)
        btn_login.pack(side='left', padx=10)
        
        btn_cadastro = tk.Button(btn_frame, text="NÃO TEM CADASTRO?", 
                                font=('Arial', 12), bg=self.cor_terciaria,
                                command=self.criar_tela_cadastro)
        btn_cadastro.pack(side='left', padx=10)
    
    def fazer_login(self):
        email = self.entry_login.get()
        senha = self.entry_senha.get()
        
        if not email or not senha:
            messagebox.showerror("Erro", "Preencha todos os campos!")
            return
        
        try:
            cursor = self.conexao.cursor()
            cursor.execute("SELECT * FROM usuarios WHERE email = %s AND senha = %s", (email, senha))
            usuario = cursor.fetchone()
            
            if usuario:
                self.usuario_logado = usuario
                # Verifica se é funcionário pelo email
                if '@senacsp.edu.br' in email:
                    self.tipo_usuario = 'funcionario'
                    self.criar_tela_inicial_funcionario()
                else:
                    self.tipo_usuario = 'cliente'
                    self.criar_tela_inicial_cliente()
            else:
                messagebox.showerror("Erro", "Email ou senha incorretos!")
                
        except mysql.connector.Error as err:
            messagebox.showerror("Erro", f"Erro ao fazer login: {err}")
    
    def criar_tela_cadastro(self):
        self.limpar_tela()
        
        frame = tk.Frame(self.root, bg=self.cor_primaria, padx=50, pady=50)
        frame.pack(expand=True, fill='both')
        
        lbl_titulo = tk.Label(frame, text="CADASTRO CLIENTE", font=('Arial', 20, 'bold'),
                             fg='white', bg=self.cor_primaria)
        lbl_titulo.pack(pady=20)
        
        lbl_subtitulo = tk.Label(frame, text="SE CADASTRE", font=('Arial', 16),
                                fg='white', bg=self.cor_primaria)
        lbl_subtitulo.pack(pady=10)
        
        # Formulário
        form_frame = tk.Frame(frame, bg=self.cor_primaria)
        form_frame.pack(pady=30)
        
        campos = [
            ("Login (email):", "email"),
            ("Senha:", "senha"),
            ("Nome completo:", "nome"),
            ("Idade:", "idade"),
            ("Endereço:", "endereco")
        ]
        
        self.entries_cadastro = {}
        
        for i, (label, key) in enumerate(campos):
            lbl = tk.Label(form_frame, text=label, font=('Arial', 12),
                          fg='white', bg=self.cor_primaria, anchor='w')
            lbl.grid(row=i, column=0, sticky='w', pady=8)
            entry = tk.Entry(form_frame, width=30, font=('Arial', 12))
            entry.grid(row=i, column=1, pady=8, padx=10)
            self.entries_cadastro[key] = entry
        
        # Botões
        btn_frame = tk.Frame(frame, bg=self.cor_primaria)
        btn_frame.pack(pady=20)
        
        btn_confirmar = tk.Button(btn_frame, text="CONFIRMAR", font=('Arial', 12, 'bold'),
                                 bg=self.cor_secundaria, fg='white', width=15,
                                 command=self.cadastrar_usuario)
        btn_confirmar.pack(side='left', padx=10)
        
        btn_cancelar = tk.Button(btn_frame, text="CANCELAR", font=('Arial', 12),
                                bg=self.cor_terciaria, command=self.criar_tela_login)
        btn_cancelar.pack(side='left', padx=10)
    
    def cadastrar_usuario(self):
        dados = {key: entry.get() for key, entry in self.entries_cadastro.items()}
        
        # Validação
        for campo, valor in dados.items():
            if not valor:
                messagebox.showerror("Erro", f"Preencha o campo {campo}!")
                return
        
        if not re.match(r'[^@]+@[^@]+\.[^@]+', dados['email']):
            messagebox.showerror("Erro", "Email inválido!")
            return
        
        try:
            cursor = self.conexao.cursor()
            
            # Verifica se email já existe
            cursor.execute("SELECT id FROM usuarios WHERE email = %s", (dados['email'],))
            if cursor.fetchone():
                messagebox.showerror("Erro", "Email já cadastrado!")
                return
            
            # Insere usuário
            cursor.execute("""
                INSERT INTO usuarios (email, senha, nome, idade, endereco, tipo)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (dados['email'], dados['senha'], dados['nome'], 
                  dados['idade'], dados['endereco'], 'cliente'))
            
            self.conexao.commit()
            messagebox.showinfo("Sucesso", "Cadastro realizado com sucesso!")
            self.criar_tela_login()
            
        except mysql.connector.Error as err:
            messagebox.showerror("Erro", f"Erro ao cadastrar: {err}")

    def criar_cabecalho(self, titulo):
        # Frame do cabeçalho
        header_frame = tk.Frame(self.root, bg=self.cor_secundaria, height=80)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        # Botão Voltar ao Dashboard (apenas para funcionários)
        if self.tipo_usuario == 'funcionario' and titulo != "TELA INICIAL FUNCIONÁRIO":
            btn_voltar = tk.Button(header_frame, text="← VOLTAR AO DASHBOARD", 
                                  font=('Arial', 10, 'bold'), bg='white', 
                                  fg=self.cor_secundaria,
                                  command=self.criar_tela_inicial_funcionario)
            btn_voltar.pack(side='left', padx=10, pady=20)
        
        # Título
        lbl_titulo = tk.Label(header_frame, text=titulo, font=('Arial', 18, 'bold'),
                             fg='white', bg=self.cor_secundaria)
        lbl_titulo.pack(side='left', padx=20, pady=20)
        
        # Informações do usuário
        if self.usuario_logado:
            user_info = f"{self.usuario_logado[3]} ({self.tipo_usuario.upper()})"
            lbl_usuario = tk.Label(header_frame, text=user_info, font=('Arial', 12),
                                  fg='white', bg=self.cor_secundaria)
            lbl_usuario.pack(side='right', padx=20, pady=20)
            
            btn_logout = tk.Button(header_frame, text="SAIR", font=('Arial', 10, 'bold'),
                                  bg='white', fg=self.cor_secundaria,
                                  command=self.fazer_logout)
            btn_logout.pack(side='right', padx=10, pady=20)
    
    def criar_tela_inicial_funcionario(self):
        self.limpar_tela()
        self.criar_cabecalho("TELA INICIAL FUNCIONÁRIO")
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg=self.cor_primaria, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
        
        # Botões de funcionalidades
        botoes = [
            ("GERENCIAMENTO DE VENDAS", self.criar_tela_gerenciamento_vendas),
            ("GERENCIAMENTO DE ESTOQUE", self.criar_tela_gerenciamento_estoque),
            ("VALOR VENDIDO", self.criar_tela_valor_vendido),
            ("DESPESAS DA EMPRESA", self.criar_tela_despesas_empresa)
        ]
        
        for i, (texto, comando) in enumerate(botoes):
            btn = tk.Button(main_frame, text=texto, font=('Arial', 14, 'bold'),
                           bg=self.cor_secundaria, fg='white', width=25, height=3,
                           command=comando)
            btn.grid(row=i//2, column=i%2, padx=20, pady=20, sticky='nsew')
        
        # Configurar grid
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_columnconfigure(1, weight=1)
        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_rowconfigure(1, weight=1)
        
        # Footer com créditos e ajuda
        footer_frame = tk.Frame(self.root, bg=self.cor_primaria, height=40)
        footer_frame.pack(fill='x', side='bottom')
        footer_frame.pack_propagate(False)
        
        btn_ajuda = tk.Button(footer_frame, text="Ajuda", font=('Arial', 10),
                             bg=self.cor_primaria, fg='white', bd=0,
                             command=self.criar_tela_ajuda)
        btn_ajuda.pack(side='left', padx=20)
        
        btn_creditos = tk.Button(footer_frame, text="Créditos", font=('Arial', 10),
                                bg=self.cor_primaria, fg='white', bd=0,
                                command=self.criar_tela_creditos)
        btn_creditos.pack(side='left', padx=20)

    def criar_tela_inicial_cliente(self):
        self.limpar_tela()
        self.criar_cabecalho("🎮 GAME-X - LOJA ONLINE")
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg=self.cor_terciaria)
        main_frame.pack(expand=True, fill='both')
        
        # Banner promocional (simulado)
        banner_frame = tk.Frame(main_frame, bg=self.cor_secundaria, height=100)
        banner_frame.pack(fill='x', padx=20, pady=10)
        banner_frame.pack_propagate(False)
        
        lbl_banner = tk.Label(banner_frame, text="🎉 PROMOÇÃO ESPECIAL - ATÉ 50% OFF 🎉", 
                             font=('Arial', 20, 'bold'), fg='white', bg=self.cor_secundaria)
        lbl_banner.pack(expand=True)
        
        # Container dos produtos com scroll
        container = tk.Frame(main_frame, bg=self.cor_terciaria)
        container.pack(expand=True, fill='both', padx=20, pady=10)
        
        # Criar canvas e scrollbar
        canvas = tk.Canvas(container, bg=self.cor_terciaria, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.cor_terciaria)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Buscar produtos
        try:
            cursor = self.conexao.cursor()
            cursor.execute("SELECT * FROM produtos WHERE quantidade > 0")
            produtos = cursor.fetchall()
        except mysql.connector.Error as err:
            messagebox.showerror("Erro", f"Erro ao carregar produtos: {err}")
            produtos = []
        
        # Título da seção
        lbl_titulo_produtos = tk.Label(scrollable_frame, text="🎯 DESTAQUES DA SEMANA", 
                                      font=('Arial', 18, 'bold'), bg=self.cor_terciaria)
        lbl_titulo_produtos.grid(row=0, column=0, columnspan=4, pady=20, sticky='w')
        
        # Exibir produtos em grid 4xN
        if not produtos:
            lbl_sem_produtos = tk.Label(scrollable_frame, text="Nenhum produto disponível no momento", 
                                       font=('Arial', 14), bg=self.cor_terciaria)
            lbl_sem_produtos.grid(row=1, column=0, columnspan=4, pady=50)
        else:
            for i, produto in enumerate(produtos):
                row = (i // 4) + 1  # +1 por causa do título
                col = i % 4
                
                # Frame do produto
                prod_frame = tk.Frame(scrollable_frame, bg='white', relief='raised', bd=2, 
                                     width=250, height=300)
                prod_frame.grid(row=row, column=col, padx=10, pady=10, sticky='nsew')
                prod_frame.grid_propagate(False)
                
                # "Imagem" do produto
                img_frame = tk.Frame(prod_frame, bg='#f8f9fa', height=120)
                img_frame.pack(fill='x', pady=10)
                img_frame.pack_propagate(False)
                
                lbl_imagem = tk.Label(img_frame, text="🎮", font=('Arial', 40), bg='#f8f9fa')
                lbl_imagem.pack(expand=True)
                
                # Informações do produto
                info_frame = tk.Frame(prod_frame, bg='white')
                info_frame.pack(fill='both', expand=True, padx=10, pady=5)
                
                # Nome do produto (truncado se for muito longo)
                nome = produto[1]
                if len(nome) > 25:
                    nome = nome[:25] + "..."
                
                lbl_nome = tk.Label(info_frame, text=nome, font=('Arial', 12, 'bold'),
                                   bg='white', wraplength=200, justify='left')
                lbl_nome.pack(anchor='w', pady=2)
                
                lbl_autor = tk.Label(info_frame, text=f"por {produto[2]}", 
                                    font=('Arial', 9), fg='#666', bg='white')
                lbl_autor.pack(anchor='w', pady=2)
                
                # Preço
                preco_frame = tk.Frame(info_frame, bg='white')
                preco_frame.pack(fill='x', pady=5)
                
                lbl_preco = tk.Label(preco_frame, text=f"R$ {produto[4]:.2f}", 
                                    font=('Arial', 14, 'bold'), fg=self.cor_secundaria, bg='white')
                lbl_preco.pack(side='left')
                
                # Estoque
                lbl_estoque = tk.Label(preco_frame, text=f"({produto[5]} em estoque)", 
                                      font=('Arial', 8), fg='#666', bg='white')
                lbl_estoque.pack(side='right')
                
                # Botão de compra
                btn_comprar = tk.Button(info_frame, text="COMPRAR AGORA", 
                                       font=('Arial', 10, 'bold'), bg=self.cor_secundaria, 
                                       fg='white', width=20,
                                       command=lambda p=produto: self.criar_tela_produto(p))
                btn_comprar.pack(pady=10)
                
                # Configurar grid responsivo
                scrollable_frame.grid_columnconfigure(col, weight=1, uniform="equal")
        
        # Empacotar scroll
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Footer
        footer_frame = tk.Frame(main_frame, bg=self.cor_primaria, height=50)
        footer_frame.pack(fill='x', side='bottom')
        footer_frame.pack_propagate(False)
        
        lbl_footer = tk.Label(footer_frame, text="© 2024 Game-X - Todos os direitos reservados", 
                             font=('Arial', 10), fg='white', bg=self.cor_primaria)
        lbl_footer.pack(expand=True)

    def criar_tela_produto(self, produto):
        self.limpar_tela()
        self.criar_cabecalho("DETALHES DO PRODUTO")
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg=self.cor_terciaria)
        main_frame.pack(expand=True, fill='both', padx=20, pady=20)
        
        # Container do produto
        produto_frame = tk.Frame(main_frame, bg='white', relief='raised', bd=2)
        produto_frame.pack(expand=True, fill='both', padx=50, pady=30)
        
        # Grid para layout
        produto_frame.grid_columnconfigure(0, weight=1)
        produto_frame.grid_columnconfigure(1, weight=1)
        produto_frame.grid_rowconfigure(0, weight=1)
        
        # Coluna da imagem
        img_frame = tk.Frame(produto_frame, bg='#f8f9fa')
        img_frame.grid(row=0, column=0, padx=20, pady=20, sticky='nsew')
        
        lbl_imagem = tk.Label(img_frame, text="🎮", font=('Arial', 120), 
                             bg='#f8f9fa', fg=self.cor_primaria)
        lbl_imagem.pack(expand=True, pady=50)
        
        # Coluna das informações
        info_frame = tk.Frame(produto_frame, bg='white')
        info_frame.grid(row=0, column=1, padx=20, pady=20, sticky='nsew')
        
        # Nome do produto
        lbl_nome = tk.Label(info_frame, text=produto[1], font=('Arial', 24, 'bold'),
                           bg='white', fg=self.cor_primaria, wraplength=400, justify='left')
        lbl_nome.pack(anchor='w', pady=10)
        
        # Autor
        lbl_autor = tk.Label(info_frame, text=f"por {produto[2]}", font=('Arial', 14),
                            bg='white', fg='#666', justify='left')
        lbl_autor.pack(anchor='w', pady=5)
        
        # Preço
        lbl_preco = tk.Label(info_frame, text=f"R$ {produto[4]:.2f}", 
                            font=('Arial', 28, 'bold'), bg='white', fg=self.cor_secundaria)
        lbl_preco.pack(anchor='w', pady=20)
        
        # Estoque
        lbl_estoque = tk.Label(info_frame, text=f"✅ {produto[5]} unidades em estoque", 
                              font=('Arial', 12), bg='white', fg='#27ae60')
        lbl_estoque.pack(anchor='w', pady=5)
        
        # Descrição
        desc_frame = tk.Frame(info_frame, bg='white')
        desc_frame.pack(fill='x', pady=20)
        
        lbl_desc_titulo = tk.Label(desc_frame, text="📋 Descrição do Produto:", 
                                  font=('Arial', 14, 'bold'), bg='white', fg=self.cor_primaria)
        lbl_desc_titulo.pack(anchor='w')
        
        lbl_desc = tk.Label(desc_frame, text=produto[3], font=('Arial', 12),
                           bg='white', fg='#666', wraplength=400, justify='left')
        lbl_desc.pack(anchor='w', pady=10)
        
        # Botão de compra
        btn_frame = tk.Frame(info_frame, bg='white')
        btn_frame.pack(fill='x', pady=30)
        
        btn_comprar = tk.Button(btn_frame, text="🛒 COMPRAR AGORA", 
                               font=('Arial', 16, 'bold'), bg=self.cor_secundaria, 
                               fg='white', width=25, height=2,
                               command=lambda: self.criar_tela_opcoes_pagamento(produto))
        btn_comprar.pack(pady=10)
        
        btn_voltar = tk.Button(btn_frame, text="← Voltar para a Loja", 
                              font=('Arial', 12), bg=self.cor_terciaria,
                              command=self.criar_tela_inicial_cliente)
        btn_voltar.pack(pady=5)

    def criar_tela_opcoes_pagamento(self, produto):
        self.limpar_tela()
        self.criar_cabecalho("FORMA DE PAGAMENTO")
        
        frame = tk.Frame(self.root, bg=self.cor_primaria, padx=50, pady=50)
        frame.pack(expand=True, fill='both')
        
        # Resumo do pedido
        resumo_frame = tk.Frame(frame, bg=self.cor_terciaria, relief='raised', bd=2)
        resumo_frame.pack(fill='x', pady=20)
        
        lbl_resumo = tk.Label(resumo_frame, text="📦 RESUMO DO PEDIDO", 
                             font=('Arial', 16, 'bold'), bg=self.cor_terciaria)
        lbl_resumo.pack(pady=10)
        
        lbl_produto = tk.Label(resumo_frame, text=f"Produto: {produto[1]}", 
                              font=('Arial', 12), bg=self.cor_terciaria)
        lbl_produto.pack(pady=5)
        
        lbl_preco = tk.Label(resumo_frame, text=f"Preço: R$ {produto[4]:.2f}", 
                            font=('Arial', 14, 'bold'), bg=self.cor_terciaria,
                            fg=self.cor_secundaria)
        lbl_preco.pack(pady=5)
        
        # Opções de pagamento
        pagamento_frame = tk.Frame(frame, bg=self.cor_primaria)
        pagamento_frame.pack(pady=30)
        
        lbl_titulo = tk.Label(pagamento_frame, text="💳 SELECIONE A FORMA DE PAGAMENTO", 
                             font=('Arial', 18, 'bold'), fg='white', bg=self.cor_primaria)
        lbl_titulo.pack(pady=20)
        
        # Frame dos botões de pagamento
        botoes_frame = tk.Frame(pagamento_frame, bg=self.cor_primaria)
        botoes_frame.pack(pady=20)
        
        # Botão PIX
        btn_pix = tk.Button(botoes_frame, text="""📱 PIX
Pagamento instantâneo""", 
                           font=('Arial', 14), bg='#2ecc71', fg='white', 
                           width=20, height=4, justify='left',
                           command=lambda: self.criar_tela_pix(produto))
        btn_pix.grid(row=0, column=0, padx=20, pady=10)
        
        # Botão Cartão
        btn_cartao = tk.Button(botoes_frame, text="""💳 CARTÃO DE CRÉDITO
Parcelamento em até 12x""", 
                              font=('Arial', 14), bg='#3498db', fg='white', 
                              width=20, height=4, justify='left',
                              command=lambda: self.criar_tela_cartao(produto))
        btn_cartao.grid(row=0, column=1, padx=20, pady=10)
        
        # Botões de ação
        acao_frame = tk.Frame(frame, bg=self.cor_primaria)
        acao_frame.pack(pady=20)
        
        btn_voltar = tk.Button(acao_frame, text="← VOLTAR AO PRODUTO", 
                              font=('Arial', 12), bg=self.cor_terciaria,
                              command=lambda: self.criar_tela_produto(produto))
        btn_voltar.pack(side='left', padx=10)
        
        btn_cancelar = tk.Button(acao_frame, text="CANCELAR COMPRA", 
                                font=('Arial', 12), bg='#95a5a6', fg='white',
                                command=self.criar_tela_inicial_cliente)
        btn_cancelar.pack(side='left', padx=10)

    def criar_tela_pix(self, produto):
        self.limpar_tela()
        self.criar_cabecalho("PAGAMENTO VIA PIX")
        
        frame = tk.Frame(self.root, bg=self.cor_primaria, padx=50, pady=50)
        frame.pack(expand=True, fill='both')
        
        # Informações do pedido
        info_frame = tk.Frame(frame, bg=self.cor_terciaria, relief='raised', bd=2)
        info_frame.pack(fill='x', pady=10)
        
        lbl_pedido = tk.Label(info_frame, text=f"Pedido: {produto[1]}", 
                             font=('Arial', 12), bg=self.cor_terciaria)
        lbl_pedido.pack(pady=5)
        
        lbl_valor = tk.Label(info_frame, text=f"Valor: R$ {produto[4]:.2f}", 
                            font=('Arial', 14, 'bold'), bg=self.cor_terciaria,
                            fg=self.cor_secundaria)
        lbl_valor.pack(pady=5)
        
        # Instruções PIX
        lbl_instrucao = tk.Label(frame, text="""📱 PAGAMENTO VIA PIX
        
Escaneie o QR Code abaixo com o aplicativo do seu banco
ou use a chave PIX para realizar o pagamento.""",
                                font=('Arial', 14), fg='white', bg=self.cor_primaria,
                                justify='center')
        lbl_instrucao.pack(pady=20)
        
        # QR Code simulado
        qr_frame = tk.Frame(frame, bg='white', width=300, height=300, relief='solid', bd=2)
        qr_frame.pack(pady=20)
        qr_frame.pack_propagate(False)
        
        lbl_qr = tk.Label(qr_frame, text="""🔳 QR CODE PIX
        
╔══════════════╗
║ ■■■■■■■■■■■■ ║
║ ■■■■■■■■■■■■ ║
║ ■■■■■■■■■■■■ ║
║ ■■■■■■■■■■■■ ║
║ ■■■■■■■■■■■■ ║
╚══════════════╝

game.store@pix.com""",
                         font=('Arial', 12), bg='white', justify='center')
        lbl_qr.pack(expand=True)
        
        # Chave PIX
        chave_frame = tk.Frame(frame, bg=self.cor_primaria)
        chave_frame.pack(pady=10)
        
        lbl_chave = tk.Label(chave_frame, text="Chave PIX (copie e cole):", 
                            font=('Arial', 12, 'bold'), fg='white', bg=self.cor_primaria)
        lbl_chave.pack(pady=5)
        
        lbl_chave_valor = tk.Label(chave_frame, text="game.store@pix.com", 
                                  font=('Arial', 14), fg='#f39c12', bg=self.cor_primaria)
        lbl_chave_valor.pack(pady=5)
        
        # Botões
        btn_frame = tk.Frame(frame, bg=self.cor_primaria)
        btn_frame.pack(pady=20)
        
        btn_confirmar = tk.Button(btn_frame, text="✅ JÁ PAGUEI", 
                                 font=('Arial', 14, 'bold'), bg='#27ae60', fg='white',
                                 width=15, command=lambda: self.finalizar_compra(produto))
        btn_confirmar.pack(side='left', padx=10)
        
        btn_voltar_opcoes = tk.Button(btn_frame, text="← VOLTAR", 
                                     font=('Arial', 12), bg=self.cor_terciaria,
                                     command=lambda: self.criar_tela_opcoes_pagamento(produto))
        btn_voltar_opcoes.pack(side='left', padx=10)
        
        # NOVO BOTÃO: Voltar para a tela inicial de compra (loja)
        btn_voltar_loja = tk.Button(btn_frame, text="🏠 VOLTAR À LOJA", 
                                   font=('Arial', 12), bg='#95a5a6', fg='white',
                                   command=self.criar_tela_inicial_cliente)
        btn_voltar_loja.pack(side='left', padx=10)

    def criar_tela_cartao(self, produto):
        self.limpar_tela()
        self.criar_cabecalho("PAGAMENTO COM CARTÃO")
        
        frame = tk.Frame(self.root, bg=self.cor_primaria, padx=50, pady=50)
        frame.pack(expand=True, fill='both')
        
        # Informações do pedido
        info_frame = tk.Frame(frame, bg=self.cor_terciaria, relief='raised', bd=2)
        info_frame.pack(fill='x', pady=10)
        
        lbl_pedido = tk.Label(info_frame, text=f"Pedido: {produto[1]}", 
                             font=('Arial', 12), bg=self.cor_terciaria)
        lbl_pedido.pack(pady=5)
        
        lbl_valor = tk.Label(info_frame, text=f"Valor: R$ {produto[4]:.2f}", 
                            font=('Arial', 14, 'bold'), bg=self.cor_terciaria,
                            fg=self.cor_secundaria)
        lbl_valor.pack(pady=5)
        
        # Formulário do cartão
        form_frame = tk.Frame(frame, bg=self.cor_primaria)
        form_frame.pack(pady=30)
        
        campos = [
            ("NOME DO TITULAR", "nome_cartao"),
            ("NÚMERO DO CARTÃO", "numero_cartao"),
            ("VALIDADE (MM/AA)", "validade"),
            ("CVV", "cvv"),
            ("PARCELAS", "parcelas")
        ]
        
        self.entries_cartao = {}
        
        for i, (label, key) in enumerate(campos):
            lbl = tk.Label(form_frame, text=label, font=('Arial', 12, 'bold'),
                          fg='white', bg=self.cor_primaria, anchor='w')
            lbl.grid(row=i, column=0, sticky='w', pady=12)
            
            if key == "parcelas":
                # Combobox para parcelas
                parcelas_var = tk.StringVar(value="1x de R$ {:.2f}".format(produto[4]))
                combo_parcelas = ttk.Combobox(form_frame, textvariable=parcelas_var, 
                                             font=('Arial', 12), width=27)
                parcelas_opcoes = []
                for parc in range(1, 13):
                    valor_parc = produto[4] / parc
                    parcelas_opcoes.append(f"{parc}x de R$ {valor_parc:.2f}")
                combo_parcelas['values'] = parcelas_opcoes
                combo_parcelas.grid(row=i, column=1, pady=12, padx=10)
                self.entries_cartao[key] = combo_parcelas
            else:
                entry = tk.Entry(form_frame, width=30, font=('Arial', 12))
                entry.grid(row=i, column=1, pady=12, padx=10)
                self.entries_cartao[key] = entry
        
        # Botões
        btn_frame = tk.Frame(frame, bg=self.cor_primaria)
        btn_frame.pack(pady=20)
        
        btn_confirmar = tk.Button(btn_frame, text="💳 CONFIRMAR PAGAMENTO", 
                                 font=('Arial', 14, 'bold'), bg=self.cor_secundaria, 
                                 fg='white', width=20,
                                 command=lambda: self.validar_cartao(produto))
        btn_confirmar.pack(side='left', padx=10)
        
        btn_voltar = tk.Button(btn_frame, text="← VOLTAR", 
                              font=('Arial', 12), bg=self.cor_terciaria,
                              command=lambda: self.criar_tela_opcoes_pagamento(produto))
        btn_voltar.pack(side='left', padx=10)

    def validar_cartao(self, produto):
        dados = {}
        for key, entry in self.entries_cartao.items():
            if key == "parcelas":
                dados[key] = entry.get()
            else:
                dados[key] = entry.get()
        
        for campo, valor in dados.items():
            if not valor:
                messagebox.showerror("Erro", f"Preencha o campo {campo}!")
                return
        
        # Validação simples do cartão
        if len(dados['numero_cartao'].replace(' ', '')) != 16:
            messagebox.showerror("Erro", "Número do cartão inválido!")
            return
        
        if len(dados['cvv']) != 3:
            messagebox.showerror("Erro", "CVV inválido!")
            return
        
        self.finalizar_compra(produto)
    
    def finalizar_compra(self, produto):
        try:
            cursor = self.conexao.cursor()
            
            # Registrar venda
            cursor.execute("""
                INSERT INTO vendas (produto_id, cliente_id, quantidade, valor_total, data_venda)
                VALUES (%s, %s, %s, %s, %s)
            """, (produto[0], self.usuario_logado[0], 1, produto[4], datetime.now()))
            
            # Atualizar estoque
            cursor.execute("""
                UPDATE produtos SET quantidade = quantidade - 1 WHERE id = %s
            """, (produto[0],))
            
            self.conexao.commit()
            self.criar_tela_compra_sucesso()
            
        except mysql.connector.Error as err:
            messagebox.showerror("Erro", f"Erro ao processar compra: {err}")
    
    def criar_tela_compra_sucesso(self):
        self.limpar_tela()
        self.criar_cabecalho("COMPRA REALIZADA")
        
        frame = tk.Frame(self.root, bg=self.cor_primaria, padx=50, pady=50)
        frame.pack(expand=True, fill='both')
        
        lbl_sucesso = tk.Label(frame, text="SUA COMPRA FOI FEITA COM SUCESSO! 🎉", 
                              font=('Arial', 24, 'bold'), fg=self.cor_secundaria,
                              bg=self.cor_primaria)
        lbl_sucesso.pack(expand=True)
        
        btn_voltar = tk.Button(frame, text="Voltar à Loja", font=('Arial', 14),
                              bg=self.cor_secundaria, fg='white',
                              command=self.criar_tela_inicial_cliente)
        btn_voltar.pack(pady=20)
    
    def criar_tela_gerenciamento_estoque(self):
        self.limpar_tela()
        self.criar_cabecalho("GERENCIAMENTO DE ESTOQUE")
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg=self.cor_primaria)
        main_frame.pack(expand=True, fill='both', padx=20, pady=20)
        
        # Frame do formulário
        form_frame = tk.Frame(main_frame, bg=self.cor_primaria)
        form_frame.pack(fill='x', pady=10)
        
        campos = [
            ("Nome do Game:", "nome"),
            ("Autor:", "autor"),
            ("Quantidade:", "quantidade"),
            ("Preço:", "preco"),
            ("Descrição:", "descricao")
        ]
        
        self.entries_estoque = {}
        
        for i, (label, key) in enumerate(campos):
            lbl = tk.Label(form_frame, text=label, font=('Arial', 10),
                          fg='white', bg=self.cor_primaria)
            lbl.grid(row=i//3, column=(i%3)*2, sticky='w', pady=5, padx=5)
            entry = tk.Entry(form_frame, width=20, font=('Arial', 10))
            entry.grid(row=i//3, column=(i%3)*2+1, pady=5, padx=5)
            self.entries_estoque[key] = entry
        
        btn_adicionar = tk.Button(form_frame, text="ADICIONAR", font=('Arial', 10, 'bold'),
                                 bg=self.cor_secundaria, fg='white',
                                 command=self.adicionar_produto)
        btn_adicionar.grid(row=2, column=6, padx=10)
        
        # Treeview para exibir produtos
        tree_frame = tk.Frame(main_frame, bg=self.cor_primaria)
        tree_frame.pack(expand=True, fill='both', pady=10)
        
        columns = ('ID', 'Nome', 'Autor', 'Quantidade', 'Preço')
        self.tree_estoque = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.tree_estoque.heading(col, text=col)
            self.tree_estoque.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.tree_estoque.yview)
        self.tree_estoque.configure(yscrollcommand=scrollbar.set)
        
        self.tree_estoque.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Botões de ação
        btn_frame = tk.Frame(main_frame, bg=self.cor_primaria)
        btn_frame.pack(pady=10)
        
        btn_excluir = tk.Button(btn_frame, text="EXCLUIR", font=('Arial', 10, 'bold'),
                               bg='#c0392b', fg='white', command=self.excluir_produto)
        btn_excluir.pack(side='left', padx=10)
        
        btn_editar = tk.Button(btn_frame, text="EDITAR", font=('Arial', 10, 'bold'),
                              bg='#f39c12', fg='white', command=self.editar_produto)
        btn_editar.pack(side='left', padx=10)
        
        self.carregar_produtos_estoque()
    
    def carregar_produtos_estoque(self):
        try:
            cursor = self.conexao.cursor()
            cursor.execute("SELECT id, nome, autor, quantidade, preco FROM produtos")
            produtos = cursor.fetchall()
            
            # Limpar treeview
            for item in self.tree_estoque.get_children():
                self.tree_estoque.delete(item)
            
            # Adicionar produtos
            for produto in produtos:
                self.tree_estoque.insert('', 'end', values=produto)
                
        except mysql.connector.Error as err:
            messagebox.showerror("Erro", f"Erro ao carregar produtos: {err}")
    
    def adicionar_produto(self):
        dados = {key: entry.get() for key, entry in self.entries_estoque.items()}
        
        # Validação
        for campo, valor in dados.items():
            if not valor and campo != 'descricao':
                messagebox.showerror("Erro", f"Preencha o campo {campo}!")
                return
        
        try:
            cursor = self.conexao.cursor()
            cursor.execute("""
                INSERT INTO produtos (nome, autor, quantidade, preco, descricao)
                VALUES (%s, %s, %s, %s, %s)
            """, (dados['nome'], dados['autor'], int(dados['quantidade']),
                  float(dados['preco']), dados['descricao']))
            
            self.conexao.commit()
            
            # Limpar campos
            for entry in self.entries_estoque.values():
                entry.delete(0, 'end')
            
            self.carregar_produtos_estoque()
            messagebox.showinfo("Sucesso", "Produto adicionado com sucesso!")
            
        except (ValueError, mysql.connector.Error) as err:
            messagebox.showerror("Erro", f"Erro ao adicionar produto: {err}")
    
    def excluir_produto(self):
        selected = self.tree_estoque.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecione um produto para excluir!")
            return
        
        produto_id = self.tree_estoque.item(selected[0])['values'][0]
        
        try:
            cursor = self.conexao.cursor()
            cursor.execute("DELETE FROM produtos WHERE id = %s", (produto_id,))
            self.conexao.commit()
            
            self.carregar_produtos_estoque()
            messagebox.showinfo("Sucesso", "Produto excluído com sucesso!")
            
        except mysql.connector.Error as err:
            messagebox.showerror("Erro", f"Erro ao excluir produto: {err}")
    
    def editar_produto(self):
        selected = self.tree_estoque.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecione um produto para editar!")
            return
        
        # Implementar edição similar à adição
        messagebox.showinfo("Info", "Funcionalidade de edição em desenvolvimento")
    
    def criar_tela_gerenciamento_vendas(self):
        self.limpar_tela()
        self.criar_cabecalho("GERENCIAMENTO DE VENDAS")
        
        main_frame = tk.Frame(self.root, bg=self.cor_primaria)
        main_frame.pack(expand=True, fill='both', padx=20, pady=20)
        
        # Treeview para vendas
        tree_frame = tk.Frame(main_frame, bg=self.cor_primaria)
        tree_frame.pack(expand=True, fill='both')
        
        columns = ('ID', 'Cliente', 'Produto', 'Quantidade', 'Valor Total', 'Data')
        tree_vendas = ttk.Treeview(tree_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            tree_vendas.heading(col, text=col)
            tree_vendas.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree_vendas.yview)
        tree_vendas.configure(yscrollcommand=scrollbar.set)
        
        tree_vendas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Carregar vendas
        try:
            cursor = self.conexao.cursor()
            cursor.execute("""
                SELECT v.id, u.nome, p.nome, v.quantidade, v.valor_total, v.data_venda
                FROM vendas v
                JOIN usuarios u ON v.cliente_id = u.id
                JOIN produtos p ON v.produto_id = p.id
                ORDER BY v.data_venda DESC
            """)
            vendas = cursor.fetchall()
            
            for venda in vendas:
                tree_vendas.insert('', 'end', values=venda)
                
        except mysql.connector.Error as err:
            messagebox.showerror("Erro", f"Erro ao carregar vendas: {err}")
    
    def criar_tela_valor_vendido(self):
        self.limpar_tela()
        self.criar_cabecalho("VALOR VENDIDO")
        
        main_frame = tk.Frame(self.root, bg=self.cor_primaria, padx=50, pady=50)
        main_frame.pack(expand=True, fill='both')
        
        try:
            cursor = self.conexao.cursor()
            
            # Total vendido
            cursor.execute("SELECT SUM(valor_total) FROM vendas")
            total_vendido = cursor.fetchone()[0] or 0
            
            # Vendas por mês
            cursor.execute("""
                SELECT DATE_FORMAT(data_venda, '%Y-%m'), SUM(valor_total)
                FROM vendas
                GROUP BY DATE_FORMAT(data_venda, '%Y-%m')
                ORDER BY DATE_FORMAT(data_venda, '%Y-%m') DESC
                LIMIT 6
            """)
            vendas_mensais = cursor.fetchall()
            
        except mysql.connector.Error as err:
            messagebox.showerror("Erro", f"Erro ao carregar dados: {err}")
            return
        
        # Exibir total
        lbl_total = tk.Label(main_frame, text=f"TOTAL VENDIDO: R$ {total_vendido:,.2f}", 
                            font=('Arial', 24, 'bold'), fg=self.cor_secundaria,
                            bg=self.cor_primaria)
        lbl_total.pack(pady=20)
        
        # Exibir vendas mensais
        lbl_mensal = tk.Label(main_frame, text="VENDAS MENSAL:", font=('Arial', 16, 'bold'),
                             fg='white', bg=self.cor_primaria)
        lbl_mensal.pack(pady=20)
        
        for mes, valor in vendas_mensais:
            lbl_mes = tk.Label(main_frame, text=f"{mes}: R$ {valor:,.2f}", 
                              font=('Arial', 14), fg='white', bg=self.cor_primaria)
            lbl_mes.pack(pady=5)
    
    def criar_tela_despesas_empresa(self):
        self.limpar_tela()
        self.criar_cabecalho("DESPESAS DA EMPRESA")
        
        main_frame = tk.Frame(self.root, bg=self.cor_primaria, padx=50, pady=50)
        main_frame.pack(expand=True, fill='both')
        
        # Formulário para adicionar despesas
        form_frame = tk.Frame(main_frame, bg=self.cor_primaria)
        form_frame.pack(fill='x', pady=20)
        
        lbl_descricao = tk.Label(form_frame, text="Descrição:", font=('Arial', 12),
                                fg='white', bg=self.cor_primaria)
        lbl_descricao.grid(row=0, column=0, sticky='w', pady=5)
        self.entry_desc_despesa = tk.Entry(form_frame, width=30, font=('Arial', 12))
        self.entry_desc_despesa.grid(row=0, column=1, pady=5, padx=10)
        
        lbl_valor = tk.Label(form_frame, text="Valor:", font=('Arial', 12),
                           fg='white', bg=self.cor_primaria)
        lbl_valor.grid(row=1, column=0, sticky='w', pady=5)
        self.entry_valor_despesa = tk.Entry(form_frame, width=30, font=('Arial', 12))
        self.entry_valor_despesa.grid(row=1, column=1, pady=5, padx=10)
        
        btn_adicionar = tk.Button(form_frame, text="ADICIONAR DESPESA", 
                                 font=('Arial', 12, 'bold'), bg=self.cor_secundaria,
                                 fg='white', command=self.adicionar_despesa)
        btn_adicionar.grid(row=0, column=2, rowspan=2, padx=20)
        
        # Lista de despesas
        tree_frame = tk.Frame(main_frame, bg=self.cor_primaria)
        tree_frame.pack(expand=True, fill='both', pady=20)
        
        columns = ('ID', 'Descrição', 'Valor', 'Data')
        self.tree_despesas = ttk.Treeview(tree_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.tree_despesas.heading(col, text=col)
            self.tree_despesas.column(col, width=150)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.tree_despesas.yview)
        self.tree_despesas.configure(yscrollcommand=scrollbar.set)
        
        self.tree_despesas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Botão excluir
        btn_excluir = tk.Button(main_frame, text="EXCLUIR DESPESA", 
                               font=('Arial', 12, 'bold'), bg='#c0392b', fg='white',
                               command=self.excluir_despesa)
        btn_excluir.pack(pady=10)
        
        self.carregar_despesas()
    
    def adicionar_despesa(self):
        descricao = self.entry_desc_despesa.get()
        valor = self.entry_valor_despesa.get()
        
        if not descricao or not valor:
            messagebox.showerror("Erro", "Preencha todos os campos!")
            return
        
        try:
            cursor = self.conexao.cursor()
            cursor.execute("""
                INSERT INTO despesas (descricao, valor, data_despesa)
                VALUES (%s, %s, %s)
            """, (descricao, float(valor), datetime.now()))
            
            self.conexao.commit()
            
            self.entry_desc_despesa.delete(0, 'end')
            self.entry_valor_despesa.delete(0, 'end')
            
            self.carregar_despesas()
            messagebox.showinfo("Sucesso", "Despesa adicionada com sucesso!")
            
        except (ValueError, mysql.connector.Error) as err:
            messagebox.showerror("Erro", f"Erro ao adicionar despesa: {err}")
    
    def excluir_despesa(self):
        selected = self.tree_despesas.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecione uma despesa para excluir!")
            return
        
        despesa_id = self.tree_despesas.item(selected[0])['values'][0]
        
        try:
            cursor = self.conexao.cursor()
            cursor.execute("DELETE FROM despesas WHERE id = %s", (despesa_id,))
            self.conexao.commit()
            
            self.carregar_despesas()
            messagebox.showinfo("Sucesso", "Despesa excluída com sucesso!")
            
        except mysql.connector.Error as err:
            messagebox.showerror("Erro", f"Erro ao excluir despesa: {err}")
    
    def carregar_despesas(self):
        try:
            cursor = self.conexao.cursor()
            cursor.execute("SELECT id, descricao, valor, data_despesa FROM despesas ORDER BY data_despesa DESC")
            despesas = cursor.fetchall()
            
            # Limpar treeview
            for item in self.tree_despesas.get_children():
                self.tree_despesas.delete(item)
            
            # Adicionar despesas
            for despesa in despesas:
                self.tree_despesas.insert('', 'end', values=despesa)
                
        except mysql.connector.Error as err:
            messagebox.showerror("Erro", f"Erro ao carregar despesas: {err}")

    def criar_tela_ajuda(self):
        self.limpar_tela()
        self.criar_cabecalho("TELA DE AJUDA")
        
        frame = tk.Frame(self.root, bg=self.cor_primaria, padx=50, pady=50)
        frame.pack(expand=True, fill='both')
        
        lbl_titulo = tk.Label(frame, text="Bem-vindo à tela de ajuda do sistema!", 
                             font=('Arial', 18, 'bold'), fg='white', bg=self.cor_primaria)
        lbl_titulo.pack(pady=20)
        
        lbl_texto = tk.Label(frame, 
                            text="""Te ajudaremos com o seu problema!\n\n
📞 Entre em contato conosco:\n
• Telefone: (11) 9999-9999\n
• E-mail: suporte@gamestore.com\n
• Loja física: Rua dos Games, 123 - São Paulo\n\n
🕒 Horário de atendimento:\nSegunda a Sexta: 9h às 18h\nSábado: 9h às 13h""",
                            font=('Arial', 14), fg='white', bg=self.cor_primaria,
                            justify='left')
        lbl_texto.pack(pady=20)
        
        btn_voltar = tk.Button(frame, text="VOLTAR", font=('Arial', 12, 'bold'),
                              bg=self.cor_secundaria, fg='white',
                              command=self.criar_tela_inicial_funcionario)
        btn_voltar.pack(pady=20)

    def criar_tela_creditos(self):
        self.limpar_tela()
        self.criar_cabecalho("TELA DE CRÉDITOS")
        
        frame = tk.Frame(self.root, bg=self.cor_primaria, padx=50, pady=50)
        frame.pack(expand=True, fill='both')
        
        lbl_titulo = tk.Label(frame, text="Créditos do Sistema", 
                             font=('Arial', 20, 'bold'), fg='white', bg=self.cor_primaria)
        lbl_titulo.pack(pady=20)
        
        lbl_projeto = tk.Label(frame, text="GAME-X - Sistema de Gerenciamento", 
                              font=('Arial', 16), fg=self.cor_secundaria, bg=self.cor_primaria)
        lbl_projeto.pack(pady=10)
        
        lbl_integrantes = tk.Label(frame, 
                                  text="Desenvolvido por:\n\nPaulo Henrique Souza Ferreira\nThierry Souza Matos Santos",
                                  font=('Arial', 14), fg='white', bg=self.cor_primaria)
        lbl_integrantes.pack(pady=20)
        
        lbl_turma = tk.Label(frame, text="Turma: TI 06", 
                            font=('Arial', 12), fg='white', bg=self.cor_primaria)
        lbl_turma.pack(pady=10)
        
        btn_voltar = tk.Button(frame, text="VOLTAR", font=('Arial', 12, 'bold'),
                              bg=self.cor_secundaria, fg='white',
                              command=self.criar_tela_inicial_funcionario)
        btn_voltar.pack(pady=20)
    
    def fazer_logout(self):
        self.usuario_logado = None
        self.tipo_usuario = None
        self.criar_tela_login()
    
    def limpar_tela(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def executar(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = SistemaLojaGames()
    app.executar()