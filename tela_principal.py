import customtkinter as ctk
from mod_administrativo import ModuloAdministrativoFrame


class TelaPrincipalFrame(ctk.CTkFrame):
    def __init__(self, master, usuario, codigo_cc, ao_voltar_login):
        super().__init__(master, fg_color="#F8FAFC")
        self.usuario = usuario or {}
        self.codigo_cc = codigo_cc
        self.ao_voltar_login = ao_voltar_login

        self.modulo_ativo = None
        self.botoes_menu = {}

        if self.codigo_cc == "CC_01":
            self.nome_cc = "SP Lasercut"
            self.cor_cc = "#1D4ED8"
            self.cor_cc_fundo = "#EFF6FF"
            self.cor_cc_borda = "#BFDBFE"
        else:
            self.nome_cc = "Movile"
            self.cor_cc = "#0F766E"
            self.cor_cc_fundo = "#F0FDFA"
            self.cor_cc_borda = "#99F6E4"

        self._construir_interface()
        self.selecionar_modulo("administrativo")

    def _construir_interface(self):
        self.sidebar = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color="#0F172A")
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        box_topo = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        box_topo.pack(fill="x", padx=20, pady=(24, 16))

        badge = ctk.CTkFrame(box_topo, fg_color="#1E293B", corner_radius=12, height=24)
        badge.pack(anchor="w", pady=(0, 8))
        ctk.CTkLabel(
            badge,
            text="●  SISTEMA INTEGRADO",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#60A5FA",
        ).pack(padx=10, pady=2)

        ctk.CTkLabel(
            box_topo,
            text="Gestão Empresarial",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#FFFFFF",
        ).pack(anchor="w")

        card_cc = ctk.CTkFrame(
            self.sidebar, fg_color="#1E293B", corner_radius=10, border_width=1, border_color="#334155"
        )
        card_cc.pack(fill="x", padx=16, pady=(0, 20))

        ctk.CTkLabel(
            card_cc,
            text="CENTRO DE CUSTO ATIVO",
            font=ctk.CTkFont(size=9, weight="bold"),
            text_color="#94A3B8",
        ).pack(anchor="w", padx=12, pady=(8, 2))

        linha_cc = ctk.CTkFrame(card_cc, fg_color="transparent")
        linha_cc.pack(fill="x", padx=12, pady=(0, 8))

        ponto = ctk.CTkFrame(linha_cc, width=10, height=10, corner_radius=5, fg_color=self.cor_cc)
        ponto.pack(side="left", padx=(0, 8))

        ctk.CTkLabel(
            linha_cc,
            text=self.nome_cc,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#FFFFFF",
        ).pack(side="left")

        ctk.CTkLabel(
            self.sidebar,
            text="MÓDULOS DO SISTEMA",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#64748B",
        ).pack(anchor="w", padx=20, pady=(0, 6))

        itens = [
            ("administrativo", "📊   Gestão Administrativa"),
            ("orcamento", "📄   Orçamentos"),
            ("maquinas", "⚙️   Gestão de Máquinas"),
        ]
        for chave, texto in itens:
            btn = ctk.CTkButton(
                self.sidebar,
                text=texto,
                height=40,
                corner_radius=8,
                anchor="w",
                fg_color="transparent",
                hover_color="#1E293B",
                text_color="#CBD5E1",
                font=ctk.CTkFont(size=13, weight="bold"),
                command=lambda c=chave: self.selecionar_modulo(c),
            )
            btn.pack(fill="x", padx=14, pady=3)
            self.botoes_menu[chave] = btn

        rodape = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        rodape.pack(side="bottom", fill="x", padx=16, pady=18)

        ctk.CTkFrame(rodape, height=1, fg_color="#1E293B").pack(fill="x", pady=(0, 12))

        nome_op = self.usuario.get("nome_completo") or self.usuario.get("nome") or "Operador"
        ctk.CTkLabel(
            rodape,
            text=f"Operador: {nome_op}",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#E2E8F0",
        ).pack(anchor="w", padx=4, pady=(0, 8))

        ctk.CTkButton(
            rodape,
            text="⇄  Trocar Centro de Custo / Sair",
            height=36,
            corner_radius=8,
            fg_color="#1E293B",
            hover_color="#334155",
            text_color="#CBD5E1",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.ao_voltar_login,
        ).pack(fill="x")

        self.area_direita = ctk.CTkFrame(self, fg_color="#F8FAFC", corner_radius=0)
        self.area_direita.pack(side="right", fill="both", expand=True)

        self.header = ctk.CTkFrame(
            self.area_direita, height=62, corner_radius=0, fg_color="#FFFFFF", border_width=1, border_color="#E2E8F0"
        )
        self.header.pack(fill="x")
        self.header.pack_propagate(False)

        self.lbl_titulo_modulo = ctk.CTkLabel(
            self.header,
            text="Gestão Administrativa",
            font=ctk.CTkFont(size=19, weight="bold"),
            text_color="#0F172A",
        )
        self.lbl_titulo_modulo.pack(side="left", padx=24)

        pill_cc = ctk.CTkFrame(
            self.header,
            fg_color=self.cor_cc_fundo,
            border_width=1,
            border_color=self.cor_cc_borda,
            corner_radius=14,
        )
        pill_cc.pack(side="right", padx=24)

        ctk.CTkLabel(
            pill_cc,
            text=f"Unidade: {self.nome_cc}",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.cor_cc,
        ).pack(padx=14, pady=4)

        self.container_modulo = ctk.CTkFrame(self.area_direita, fg_color="transparent")
        self.container_modulo.pack(fill="both", expand=True, padx=22, pady=18)

    def selecionar_modulo(self, chave_modulo: str):
        if self.modulo_ativo == chave_modulo:
            return
        self.modulo_ativo = chave_modulo

        for chave, btn in self.botoes_menu.items():
            if chave == chave_modulo:
                btn.configure(fg_color=self.cor_cc, text_color="#FFFFFF")
            else:
                btn.configure(fg_color="transparent", text_color="#CBD5E1")

        for widget in self.container_modulo.winfo_children():
            widget.destroy()

        if chave_modulo == "administrativo":
            self.lbl_titulo_modulo.configure(text="Gestão Administrativa")
            mod = ModuloAdministrativoFrame(
                self.container_modulo,
                usuario=self.usuario,
                codigo_cc=self.codigo_cc,
            )
            mod.pack(fill="both", expand=True)
        elif chave_modulo == "orcamento":
            self.lbl_titulo_modulo.configure(text="Orçamentos")
            self._renderizar_placeholder("Módulo de Orçamentos em preparação (Etapa 2).")
        elif chave_modulo == "maquinas":
            self.lbl_titulo_modulo.configure(text="Gestão de Máquinas")
            self._renderizar_placeholder("Módulo de Gestão de Máquinas em preparação (Etapa 3).")

    def _renderizar_placeholder(self, mensagem: str):
        card = ctk.CTkFrame(
            self.container_modulo, fg_color="#FFFFFF", corner_radius=12, border_width=1, border_color="#E2E8F0"
        )
        card.pack(fill="both", expand=True)
        ctk.CTkLabel(
            card,
            text=mensagem,
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#475569",
        ).place(relx=0.5, rely=0.5, anchor="center")
