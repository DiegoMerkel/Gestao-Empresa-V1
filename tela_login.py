import os
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk

from config import (
    NOME_SISTEMA,
    VERSAO,
    CENTROS_CUSTO,
    carregar_pasta_compartilhada,
    salvar_pasta_compartilhada,
)
from auth_db import cadastrar_usuario, autenticar_usuario


class TelaLoginFrame(ctk.CTkFrame):
    def __init__(self, master, ao_iniciar_sistema):
        super().__init__(master, fg_color="#F8FAFC")
        self.ao_iniciar_sistema = ao_iniciar_sistema
        self.usuario_logado = None
        self.pasta_atual = carregar_pasta_compartilhada()

        self._construir_interface()

    def _construir_interface(self):
        # =====================================================================
        # PAINEL ESQUERDO (260px - Identidade Institucional Escura #0F172A)
        # =====================================================================
        painel_esquerdo = ctk.CTkFrame(
            self,
            width=260,
            corner_radius=0,
            fg_color="#0F172A",
        )
        painel_esquerdo.pack(side="left", fill="y")
        painel_esquerdo.pack_propagate(False)

        conteudo_esq = ctk.CTkFrame(painel_esquerdo, fg_color="transparent")
        conteudo_esq.place(relx=0.5, rely=0.46, anchor="center", relwidth=0.82)

        badge = ctk.CTkFrame(
            conteudo_esq,
            fg_color="#1E293B",
            corner_radius=20,
            border_width=1,
            border_color="#334155",
        )
        badge.pack(anchor="w", pady=(0, 14))

        ctk.CTkLabel(
            badge,
            text="●  SISTEMA INTEGRADO",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#93C5FD",
        ).pack(padx=12, pady=4)

        ctk.CTkLabel(
            conteudo_esq,
            text="Gestão\nEmpresarial",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#F8FAFC",
            justify="left",
        ).pack(anchor="w", pady=(0, 10))

        ctk.CTkLabel(
            conteudo_esq,
            text="Controle financeiro, orçamentos e manutenção de máquinas unificados por centro de custo.",
            font=ctk.CTkFont(size=12),
            text_color="#94A3B8",
            wraplength=210,
            justify="left",
        ).pack(anchor="w", pady=(0, 22))

        for cc_nome in ("SP Lasercut", "Movile"):
            item = ctk.CTkFrame(conteudo_esq, fg_color="transparent")
            item.pack(anchor="w", pady=3)
            ctk.CTkLabel(
                item,
                text="✦",
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color="#60A5FA",
            ).pack(side="left", padx=(0, 8))
            ctk.CTkLabel(
                item,
                text=cc_nome,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="#E2E8F0",
            ).pack(side="left")

        ctk.CTkLabel(
            painel_esquerdo,
            text=f"v{VERSAO} • Sincronização Segura OneDrive",
            font=ctk.CTkFont(size=10),
            text_color="#64748B",
        ).pack(side="bottom", anchor="w", padx=22, pady=16)

        # =====================================================================
        # ÁREA DIREITA (Fundo Claro #F8FAFC + Cartão Central)
        # =====================================================================
        painel_direito = ctk.CTkFrame(self, fg_color="#F8FAFC", corner_radius=0)
        painel_direito.pack(side="right", fill="both", expand=True)

        # Barra superior com status e botão da pasta compartilhada
        top_bar = ctk.CTkFrame(painel_direito, fg_color="transparent")
        top_bar.pack(fill="x", padx=28, pady=(18, 0))

        self.lbl_caminho_pasta = ctk.CTkLabel(
            top_bar,
            text=self._texto_status_pasta(),
            font=ctk.CTkFont(size=12),
            text_color="#475569",
        )
        self.lbl_caminho_pasta.pack(side="left")

        self.btn_pasta = ctk.CTkButton(
            top_bar,
            text="📁 Pasta Compartilhada",
            width=180,
            height=34,
            corner_radius=8,
            fg_color="#FFFFFF",
            hover_color="#E2E8F0",
            border_width=1,
            border_color="#CBD5E1",
            text_color="#0F172A",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._escolher_pasta_compartilhada,
        )
        self.btn_pasta.pack(side="right")

        # Cartão central
        area_central = ctk.CTkFrame(painel_direito, fg_color="transparent")
        area_central.pack(expand=True, fill="both")

        self.card = ctk.CTkFrame(
            area_central,
            width=420,
            corner_radius=16,
            fg_color="#FFFFFF",
            border_width=1,
            border_color="#E2E8F0",
        )
        self.card.place(relx=0.5, rely=0.48, anchor="center")

        self.conteudo_card = ctk.CTkFrame(self.card, fg_color="transparent")
        self.conteudo_card.pack(fill="both", expand=True, padx=32, pady=28)

        self._mostrar_formulario_auth()

    def _limpar_conteudo_card(self):
        for widget in self.conteudo_card.winfo_children():
            widget.destroy()

    def _mostrar_formulario_auth(self):
        self._limpar_conteudo_card()

        ctk.CTkLabel(
            self.conteudo_card,
            text="Acesso ao Sistema",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="#0F172A",
        ).pack(anchor="w", pady=(0, 4))

        ctk.CTkLabel(
            self.conteudo_card,
            text="Entre com suas credenciais ou cadastre um usuário.",
            font=ctk.CTkFont(size=12),
            text_color="#64748B",
        ).pack(anchor="w", pady=(0, 16))

        # Abas compactas estilo pílula exatamente como na imagem aprovada
        self.seletor_aba = ctk.CTkSegmentedButton(
            self.conteudo_card,
            values=["Entrar", "Cadastrar"],
            height=34,
            corner_radius=8,
            fg_color="#E2E8F0",
            selected_color="#0F172A",
            selected_hover_color="#1E293B",
            unselected_color="#E2E8F0",
            unselected_hover_color="#CBD5E1",
            text_color=("#0F172A", "#0F172A"),
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._alternar_aba_auth,
        )
        self.seletor_aba.pack(anchor="center", pady=(0, 18))
        self.seletor_aba.set("Entrar")
        self._atualizar_cores_texto_abas("Entrar")

        self.frame_campos_auth = ctk.CTkFrame(self.conteudo_card, fg_color="transparent")
        self.frame_campos_auth.pack(fill="both", expand=True)

        self._renderizar_aba_entrar()

    def _atualizar_cores_texto_abas(self, aba_ativa):
        try:
            for valor, botao in self.seletor_aba._buttons_dict.items():
                if valor == aba_ativa:
                    botao.configure(text_color="#FFFFFF")
                else:
                    botao.configure(text_color="#0F172A")
        except Exception:
            pass

    def _alternar_aba_auth(self, valor):
        self._atualizar_cores_texto_abas(valor)
        for widget in self.frame_campos_auth.winfo_children():
            widget.destroy()

        if valor == "Entrar":
            self._renderizar_aba_entrar()
        else:
            self._renderizar_aba_cadastrar()

    def _renderizar_aba_entrar(self):
        ctk.CTkLabel(
            self.frame_campos_auth,
            text="Usuário",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#334155",
        ).pack(anchor="w", pady=(0, 4))

        self.entry_login_usuario = ctk.CTkEntry(
            self.frame_campos_auth,
            placeholder_text="Digite seu usuário",
            width=356,
            height=40,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color="#CBD5E1",
            text_color="#0F172A",
        )
        self.entry_login_usuario.pack(fill="x")

        ctk.CTkLabel(
            self.frame_campos_auth,
            text="Senha",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#334155",
        ).pack(anchor="w", pady=(12, 4))

        self.entry_login_senha = ctk.CTkEntry(
            self.frame_campos_auth,
            placeholder_text="Digite sua senha",
            show="*",
            width=356,
            height=40,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color="#CBD5E1",
            text_color="#0F172A",
        )
        self.entry_login_senha.pack(fill="x")
        self.entry_login_senha.bind("<Return>", lambda event: self._fazer_login())

        ctk.CTkButton(
            self.frame_campos_auth,
            text="Entrar no Sistema",
            width=356,
            height=42,
            corner_radius=8,
            fg_color="#0F172A",
            hover_color="#1E293B",
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._fazer_login,
        ).pack(fill="x", pady=(20, 0))

    def _renderizar_aba_cadastrar(self):
        ctk.CTkLabel(
            self.frame_campos_auth,
            text="Nome Completo",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#334155",
        ).pack(anchor="w", pady=(0, 4))

        self.entry_cad_nome = ctk.CTkEntry(
            self.frame_campos_auth,
            placeholder_text="Ex: João Silva",
            width=356,
            height=38,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color="#CBD5E1",
            text_color="#0F172A",
        )
        self.entry_cad_nome.pack(fill="x")

        ctk.CTkLabel(
            self.frame_campos_auth,
            text="Usuário de Acesso",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#334155",
        ).pack(anchor="w", pady=(10, 4))

        self.entry_cad_usuario = ctk.CTkEntry(
            self.frame_campos_auth,
            placeholder_text="Ex: joao.silva",
            width=356,
            height=38,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color="#CBD5E1",
            text_color="#0F172A",
        )
        self.entry_cad_usuario.pack(fill="x")

        ctk.CTkLabel(
            self.frame_campos_auth,
            text="Senha",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#334155",
        ).pack(anchor="w", pady=(10, 4))

        self.entry_cad_senha = ctk.CTkEntry(
            self.frame_campos_auth,
            placeholder_text="Crie uma senha",
            show="*",
            width=356,
            height=38,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color="#CBD5E1",
            text_color="#0F172A",
        )
        self.entry_cad_senha.pack(fill="x")

        ctk.CTkButton(
            self.frame_campos_auth,
            text="Salvar Novo Usuário",
            width=356,
            height=42,
            corner_radius=8,
            fg_color="#0F172A",
            hover_color="#1E293B",
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._registrar_usuario,
        ).pack(fill="x", pady=(18, 0))

    def _mostrar_selecao_centro_custo(self):
        self._limpar_conteudo_card()

        nome_exibicao = self.usuario_logado.get("nome", "Usuário")

        ctk.CTkLabel(
            self.conteudo_card,
            text=f"Olá, {nome_exibicao}!",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="#0F172A",
        ).pack(anchor="w", pady=(0, 4))

        ctk.CTkLabel(
            self.conteudo_card,
            text="Escolha o Centro de Custo que deseja gerenciar agora:",
            font=ctk.CTkFont(size=12),
            text_color="#64748B",
        ).pack(anchor="w", pady=(0, 20))

        # Botão SP Lasercut
        ctk.CTkButton(
            self.conteudo_card,
            text=f"🏢   {CENTROS_CUSTO['CC_01']['nome']}",
            width=356,
            height=48,
            corner_radius=10,
            fg_color="#FFFFFF",
            hover_color="#EFF6FF",
            border_width=2,
            border_color="#1D4ED8",
            text_color="#1E3A8A",
            font=ctk.CTkFont(size=14, weight="bold"),
            command=lambda: self._selecionar_cc("CC_01"),
        ).pack(fill="x", pady=(0, 12))

        # Botão Movile
        ctk.CTkButton(
            self.conteudo_card,
            text=f"🏭   {CENTROS_CUSTO['CC_02']['nome']}",
            width=356,
            height=48,
            corner_radius=10,
            fg_color="#FFFFFF",
            hover_color="#F0FDFA",
            border_width=2,
            border_color="#0F766E",
            text_color="#115E59",
            font=ctk.CTkFont(size=14, weight="bold"),
            command=lambda: self._selecionar_cc("CC_02"),
        ).pack(fill="x", pady=(0, 20))

        # Rodapé de links: Trocar Usuário e Sair da Conta
        frame_links = ctk.CTkFrame(self.conteudo_card, fg_color="transparent")
        frame_links.pack(fill="x")

        lbl_trocar = tk.Label(
            frame_links,
            text="⇄ Trocar Usuário",
            font=("Segoe UI", 9, "underline"),
            fg="#475569",
            bg="#FFFFFF",
            cursor="hand2",
        )
        lbl_trocar.pack(side="left")
        lbl_trocar.bind("<Button-1>", lambda e: self._trocar_usuario())

        lbl_deslogar = tk.Label(
            frame_links,
            text="Sair da conta",
            font=("Segoe UI", 9, "underline"),
            fg="#DC2626",
            bg="#FFFFFF",
            cursor="hand2",
        )
        lbl_deslogar.pack(side="right")
        lbl_deslogar.bind("<Button-1>", lambda e: self._deslogar())

    def _texto_status_pasta(self):
        if self.pasta_atual and os.path.isdir(self.pasta_atual):
            nome_pasta = os.path.basename(self.pasta_atual) or self.pasta_atual
            return f"📂 {nome_pasta.upper()}"
        return "⚠️ Pasta compartilhada não selecionada"

    def _escolher_pasta_compartilhada(self):
        pasta = filedialog.askdirectory(title="Selecione a Pasta Compartilhada no OneDrive")
        if pasta:
            salvar_pasta_compartilhada(pasta)
            self.pasta_atual = pasta
            self.lbl_caminho_pasta.configure(text=self._texto_status_pasta())
            messagebox.showinfo(
                "Pasta Configurada",
                f"Pasta compartilhada configurada com sucesso:\n{pasta}",
            )

    def _fazer_login(self):
        if not self.pasta_atual or not os.path.isdir(self.pasta_atual):
            messagebox.showwarning(
                "Pasta não definida",
                "Selecione primeiro a pasta compartilhada no canto superior direito.",
            )
            return

        usuario = self.entry_login_usuario.get().strip()
        senha = self.entry_login_senha.get().strip()

        if not usuario or not senha:
            messagebox.showwarning("Campos obrigatórios", "Informe usuário e senha.")
            return

        sucesso, mensagem, dados_usuario = autenticar_usuario(usuario, senha)
        if sucesso:
            self.usuario_logado = dados_usuario
            self._mostrar_selecao_centro_custo()
        else:
            messagebox.showerror("Falha no Login", mensagem)

    def _registrar_usuario(self):
        if not self.pasta_atual or not os.path.isdir(self.pasta_atual):
            messagebox.showwarning(
                "Pasta não definida",
                "Selecione primeiro a pasta compartilhada no canto superior direito para salvar o cadastro.",
            )
            return

        nome = self.entry_cad_nome.get().strip()
        usuario = self.entry_cad_usuario.get().strip()
        senha = self.entry_cad_senha.get().strip()

        if not nome or not usuario or not senha:
            messagebox.showwarning("Campos obrigatórios", "Preencha nome, usuário e senha.")
            return

        sucesso, mensagem = cadastrar_usuario(nome, usuario, senha)
        if sucesso:
            messagebox.showinfo("Cadastro Concluído", mensagem)
            self.entry_cad_nome.delete(0, "end")
            self.entry_cad_usuario.delete(0, "end")
            self.entry_cad_senha.delete(0, "end")
            self.seletor_aba.set("Entrar")
            self._alternar_aba_auth("Entrar")
            self.entry_login_usuario.delete(0, "end")
            self.entry_login_usuario.insert(0, usuario)
            self.entry_login_senha.focus()
        else:
            messagebox.showerror("Erro no Cadastro", mensagem)

    def _selecionar_cc(self, codigo_cc):
        if not self.pasta_atual or not os.path.isdir(self.pasta_atual):
            messagebox.showwarning(
                "Pasta não definida",
                "Selecione a pasta compartilhada antes de abrir o sistema.",
            )
            return

        if self.usuario_logado:
            self.ao_iniciar_sistema(self.usuario_logado, codigo_cc)

    def _trocar_usuario(self):
        self.usuario_logado = None
        self._mostrar_formulario_auth()
        self.entry_login_usuario.focus()

    def _deslogar(self):
        self.usuario_logado = None
        self._mostrar_formulario_auth()
        messagebox.showinfo("Sessão Encerrada", "Você saiu da sua conta com segurança.")
