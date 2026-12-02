import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

from config import CENTROS_CUSTO
from componentes_ui import EntradaData, formatar_moeda_brl
from database import (
    listar_lancamentos,
    alternar_status_lancamento,
    excluir_lancamento,
    obter_resumo_financeiro,
)
from mod_adm_modal import ModalLancamentoFinanceiro, ModalImportarOrcamento
from mod_adm_parceiros import AbaParceirosFrame
from gerador_pdf import gerar_relatorio_administrativo_pdf
from lock_manager import ErroConcorrenciaOneDrive


class ModuloAdministrativoFrame(ctk.CTkFrame):
    """Módulo principal de Gestão Administrativa e Financeira por Centro de Custo."""

    def __init__(self, master, usuario: dict, codigo_cc: str):
        super().__init__(master, fg_color="transparent")
        self.usuario = usuario or {}
        self.codigo_cc = codigo_cc
        self.nome_cc = CENTROS_CUSTO.get(codigo_cc, {}).get("nome", codigo_cc)
        self.cor_cc = "#1D4ED8" if codigo_cc == "CC_01" else "#0F766E"
        self.aba_atual = "financeiro"
        self.lancamentos_cache = []
        self.resumo_cache = {}
        self.cards_resumo = {}

        self._construir_ui()

    def _construir_ui(self):
        barra_abas = ctk.CTkFrame(self, fg_color="transparent")
        barra_abas.pack(fill="x", pady=(0, 12))

        self.btn_aba_fin = ctk.CTkButton(
            barra_abas,
            text="💰  Fluxo Financeiro",
            height=36,
            corner_radius=8,
            font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda: self._alternar_aba("financeiro"),
        )
        self.btn_aba_fin.pack(side="left", padx=(0, 8))

        self.btn_aba_parc = ctk.CTkButton(
            barra_abas,
            text="🤝  Clientes & Fornecedores",
            height=36,
            corner_radius=8,
            font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda: self._alternar_aba("parceiros"),
        )
        self.btn_aba_parc.pack(side="left")

        self.container_conteudo = ctk.CTkFrame(self, fg_color="transparent")
        self.container_conteudo.pack(fill="both", expand=True)

        self._alternar_aba("financeiro")

    def _alternar_aba(self, aba: str):
        self.aba_atual = aba
        if aba == "financeiro":
            self.btn_aba_fin.configure(fg_color=self.cor_cc, text_color="#FFFFFF")
            self.btn_aba_parc.configure(fg_color="#E2E8F0", text_color="#0F172A")
        else:
            self.btn_aba_fin.configure(fg_color="#E2E8F0", text_color="#0F172A")
            self.btn_aba_parc.configure(fg_color=self.cor_cc, text_color="#FFFFFF")

        for w in self.container_conteudo.winfo_children():
            w.destroy()

        if aba == "financeiro":
            self._construir_aba_financeiro()
            self.recarregar_dados()
        else:
            aba_parc = AbaParceirosFrame(
                self.container_conteudo,
                codigo_cc=self.codigo_cc,
                cor_cc=self.cor_cc,
            )
            aba_parc.pack(fill="both", expand=True)

    def _construir_aba_financeiro(self):
        # Cards de Resumo
        grid_cards = ctk.CTkFrame(self.container_conteudo, fg_color="transparent")
        grid_cards.pack(fill="x", pady=(0, 12))

        definicoes = [
            ("entradas", "ENTRADAS (PAGAS)", "#15803D"),
            ("saidas", "SAÍDAS (PAGAS)", "#B91C1C"),
            ("saldo", "SALDO REALIZADO", "#0F172A"),
            ("a_receber", "A RECEBER", "#1D4ED8"),
            ("a_pagar", "A PAGAR", "#B45309"),
        ]
        for idx, (chave, titulo, cor_val) in enumerate(definicoes):
            card = ctk.CTkFrame(
                grid_cards,
                fg_color="#FFFFFF",
                corner_radius=10,
                border_width=1,
                border_color="#E2E8F0",
            )
            card.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 6, 0))
            grid_cards.grid_columnconfigure(idx, weight=1)

            ctk.CTkLabel(
                card,
                text=titulo,
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color="#64748B",
            ).pack(anchor="w", padx=14, pady=(10, 2))

            lbl_val = ctk.CTkLabel(
                card,
                text="R$ 0,00",
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color=cor_val,
            )
            lbl_val.pack(anchor="w", padx=14, pady=(0, 10))
            self.cards_resumo[chave] = lbl_val

        # Barra de Ações e Filtros
        card_filtros = ctk.CTkFrame(
            self.container_conteudo,
            fg_color="#FFFFFF",
            corner_radius=10,
            border_width=1,
            border_color="#E2E8F0",
        )
        card_filtros.pack(fill="x", pady=(0, 12))

        linha_acoes = ctk.CTkFrame(card_filtros, fg_color="transparent")
        linha_acoes.pack(fill="x", padx=14, pady=(12, 8))

        ctk.CTkButton(
            linha_acoes,
            text="+ Novo Lançamento",
            height=34,
            corner_radius=8,
            fg_color=self.cor_cc,
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda: self._abrir_modal_lancamento(None),
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            linha_acoes,
            text="📥 Importar Orçamento Aprovado",
            height=34,
            corner_radius=8,
            fg_color="#0F172A",
            hover_color="#1E293B",
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._abrir_modal_importar,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            linha_acoes,
            text="📄 Exportar PDF",
            height=34,
            corner_radius=8,
            fg_color="#E2E8F0",
            hover_color="#CBD5E1",
            text_color="#0F172A",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._exportar_pdf,
        ).pack(side="right")

        linha_filtros = ctk.CTkFrame(card_filtros, fg_color="transparent")
        linha_filtros.pack(fill="x", padx=14, pady=(0, 12))

        ctk.CTkLabel(linha_filtros, text="De:", font=ctk.CTkFont(size=11, weight="bold"), text_color="#475569").pack(side="left", padx=(0, 4))
        self.filtro_inicio = EntradaData(linha_filtros, cor_destaque=self.cor_cc, width=135, height=32)
        self.filtro_inicio.pack(side="left", padx=(0, 8))

        ctk.CTkLabel(linha_filtros, text="Até:", font=ctk.CTkFont(size=11, weight="bold"), text_color="#475569").pack(side="left", padx=(0, 4))
        self.filtro_fim = EntradaData(linha_filtros, cor_destaque=self.cor_cc, width=135, height=32)
        self.filtro_fim.pack(side="left", padx=(0, 8))

        self.combo_tipo = ctk.CTkComboBox(
            linha_filtros,
            values=["Todos", "Receita", "Despesa"],
            width=115,
            height=32,
            state="readonly",
            command=lambda _: self.recarregar_dados(),
        )
        self.combo_tipo.set("Todos")
        self.combo_tipo.pack(side="left", padx=(0, 8))

        self.combo_status = ctk.CTkComboBox(
            linha_filtros,
            values=["Todos", "Pago", "Pendente"],
            width=115,
            height=32,
            state="readonly",
            command=lambda _: self.recarregar_dados(),
        )
        self.combo_status.set("Todos")
        self.combo_status.pack(side="left", padx=(0, 8))

        self.entry_busca = ctk.CTkEntry(
            linha_filtros,
            placeholder_text="Buscar descrição, categoria ou parceiro...",
            height=32,
            fg_color="#F8FAFC",
            border_color="#CBD5E1",
        )
        self.entry_busca.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.entry_busca.bind("<Return>", lambda _: self.recarregar_dados())

        ctk.CTkButton(
            linha_filtros,
            text="Filtrar",
            width=80,
            height=32,
            fg_color=self.cor_cc,
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self.recarregar_dados,
        ).pack(side="left")

        # Listagem de Lançamentos
        card_tabela = ctk.CTkFrame(
            self.container_conteudo,
            fg_color="#FFFFFF",
            corner_radius=10,
            border_width=1,
            border_color="#E2E8F0",
        )
        card_tabela.pack(fill="both", expand=True)

        cabecalho = ctk.CTkFrame(card_tabela, fg_color="#F1F5F9", corner_radius=6, height=32)
        cabecalho.pack(fill="x", padx=14, pady=(12, 4))
        cabecalho.pack_propagate(False)

        colunas = [
            ("DATA", 85),
            ("TIPO", 75),
            ("DESCRIÇÃO / CATEGORIA", 240),
            ("PARCEIRO", 160),
            ("VALOR", 110),
            ("STATUS", 85),
            ("AÇÕES", 115),
        ]
        for titulo, largura in colunas:
            ctk.CTkLabel(
                cabecalho,
                text=titulo,
                width=largura,
                anchor="w",
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color="#475569",
            ).pack(side="left", padx=5)

        self.scroll_lancamentos = ctk.CTkScrollableFrame(card_tabela, fg_color="transparent")
        self.scroll_lancamentos.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def recarregar_dados(self):
        if self.aba_atual != "financeiro":
            return

        for w in self.scroll_lancamentos.winfo_children():
            w.destroy()

        try:
            self.lancamentos_cache = listar_lancamentos(
                self.codigo_cc,
                data_inicio_br=self.filtro_inicio.obter_texto(),
                data_fim_br=self.filtro_fim.obter_texto(),
                filtro_tipo=self.combo_tipo.get(),
                filtro_status=self.combo_status.get(),
                busca=self.entry_busca.get().strip(),
            )
            self.resumo_cache = obter_resumo_financeiro(self.lancamentos_cache)
        except Exception as e:
            ctk.CTkLabel(self.scroll_lancamentos, text=f"Erro ao carregar: {e}", text_color="#DC2626").pack(pady=20)
            return

        self.cards_resumo["entradas"].configure(text=formatar_moeda_brl(self.resumo_cache.get("entradas_pagas", 0.0)))
        self.cards_resumo["saidas"].configure(text=formatar_moeda_brl(self.resumo_cache.get("saidas_pagas", 0.0)))
        self.cards_resumo["saldo"].configure(text=formatar_moeda_brl(self.resumo_cache.get("saldo_realizado", 0.0)))
        self.cards_resumo["a_receber"].configure(text=formatar_moeda_brl(self.resumo_cache.get("a_receber", 0.0)))
        self.cards_resumo["a_pagar"].configure(text=formatar_moeda_brl(self.resumo_cache.get("a_pagar", 0.0)))

        if not self.lancamentos_cache:
            ctk.CTkLabel(
                self.scroll_lancamentos,
                text="Nenhum lançamento encontrado para os filtros selecionados.",
                font=ctk.CTkFont(size=12),
                text_color="#64748B",
            ).pack(pady=28)
            return

        for idx, item in enumerate(self.lancamentos_cache):
            bg = "#FFFFFF" if idx % 2 == 0 else "#F8FAFC"
            linha = ctk.CTkFrame(self.scroll_lancamentos, fg_color=bg, corner_radius=6, height=38)
            linha.pack(fill="x", pady=2)
            linha.pack_propagate(False)

            ctk.CTkLabel(linha, text=item["data_lancamento"], width=85, anchor="w", font=ctk.CTkFont(size=11), text_color="#334155").pack(side="left", padx=5)

            eh_rec = item["tipo"] == "Receita"
            cor_tipo = "#15803D" if eh_rec else "#B91C1C"
            ctk.CTkLabel(linha, text=item["tipo"], width=75, anchor="w", font=ctk.CTkFont(size=11, weight="bold"), text_color=cor_tipo).pack(side="left", padx=5)

            desc_txt = f"{item['descricao']} ({item['categoria']})"
            ctk.CTkLabel(linha, text=desc_txt, width=240, anchor="w", font=ctk.CTkFont(size=11, weight="bold"), text_color="#0F172A").pack(side="left", padx=5)

            ctk.CTkLabel(linha, text=item["parceiro_nome"] or "—", width=160, anchor="w", font=ctk.CTkFont(size=11), text_color="#475569").pack(side="left", padx=5)

            ctk.CTkLabel(linha, text=formatar_moeda_brl(item["valor"]), width=110, anchor="w", font=ctk.CTkFont(size=11, weight="bold"), text_color=cor_tipo).pack(side="left", padx=5)

            eh_pago = item["status"] == "Pago"
            cor_st = "#15803D" if eh_pago else "#D97706"
            ctk.CTkLabel(linha, text=item["status"], width=85, anchor="w", font=ctk.CTkFont(size=11, weight="bold"), text_color=cor_st).pack(side="left", padx=5)

            box_acoes = ctk.CTkFrame(linha, width=115, fg_color="transparent")
            box_acoes.pack(side="left", padx=5)

            ctk.CTkButton(
                box_acoes,
                text="✔" if not eh_pago else "↺",
                width=30,
                height=26,
                corner_radius=6,
                fg_color="#DCFCE7" if not eh_pago else "#FEF3C7",
                hover_color="#BBF7D0" if not eh_pago else "#FDE68A",
                text_color="#166534" if not eh_pago else "#92400E",
                command=lambda r=item: self._alternar_status(r),
            ).pack(side="left", padx=(0, 4))

            ctk.CTkButton(
                box_acoes,
                text="✏️",
                width=30,
                height=26,
                corner_radius=6,
                fg_color="#E2E8F0",
                hover_color="#CBD5E1",
                text_color="#0F172A",
                command=lambda r=item: self._abrir_modal_lancamento(r),
            ).pack(side="left", padx=(0, 4))

            ctk.CTkButton(
                box_acoes,
                text="🗑️",
                width=30,
                height=26,
                corner_radius=6,
                fg_color="#FEE2E2",
                hover_color="#FECACA",
                text_color="#B91C1C",
                command=lambda r=item: self._excluir(r),
            ).pack(side="left")

    def _abrir_modal_lancamento(self, item: dict | None):
        usuario_nome = self.usuario.get("nome_completo") or self.usuario.get("usuario") or ""
        ModalLancamentoFinanceiro(
            self,
            codigo_cc=self.codigo_cc,
            cor_cc=self.cor_cc,
            usuario_nome=usuario_nome,
            ao_salvar=self.recarregar_dados,
            lancamento=item,
        )

    def _abrir_modal_importar(self):
        usuario_nome = self.usuario.get("nome_completo") or self.usuario.get("usuario") or ""
        ModalImportarOrcamento(
            self,
            codigo_cc=self.codigo_cc,
            cor_cc=self.cor_cc,
            usuario_nome=usuario_nome,
            ao_importar=self.recarregar_dados,
        )

    def _alternar_status(self, item: dict):
        novo_status = "Pendente" if item["status"] == "Pago" else "Pago"
        try:
            ok, msg = alternar_status_lancamento(self.codigo_cc, item["id"], novo_status)
            if ok:
                self.recarregar_dados()
            else:
                messagebox.showwarning("Aviso", msg)
        except ErroConcorrenciaOneDrive as e:
            messagebox.showwarning("Banco Ocupado", str(e))

    def _excluir(self, item: dict):
        if not messagebox.askyesno("Confirmar Exclusão", f"Excluir o lançamento '{item['descricao']}'?"):
            return
        try:
            ok, msg = excluir_lancamento(self.codigo_cc, item["id"])
            if ok:
                self.recarregar_dados()
            else:
                messagebox.showwarning("Aviso", msg)
        except ErroConcorrenciaOneDrive as e:
            messagebox.showwarning("Banco Ocupado", str(e))

    def _exportar_pdf(self):
        usuario_nome = self.usuario.get("nome_completo") or self.usuario.get("usuario") or "Operador"
        resumo_pdf = {
            "entradas": self.resumo_cache.get("entradas_pagas", 0.0),
            "saidas": self.resumo_cache.get("saidas_pagas", 0.0),
            "saldo": self.resumo_cache.get("saldo_realizado", 0.0),
            "pendentes_receber": self.resumo_cache.get("a_receber", 0.0),
            "pendentes_pagar": self.resumo_cache.get("a_pagar", 0.0),
        }
        filtros_pdf = {
            "data_inicio": self.filtro_inicio.obter_texto(),
            "data_fim": self.filtro_fim.obter_texto(),
            "tipo": self.combo_tipo.get(),
            "status": self.combo_status.get(),
            "busca": self.entry_busca.get().strip(),
        }
        try:
            caminho = gerar_relatorio_administrativo_pdf(
                codigo_cc=self.codigo_cc,
                usuario_nome=usuario_nome,
                lancamentos=self.lancamentos_cache,
                resumo=resumo_pdf,
                filtros=filtros_pdf,
                abrir_automaticamente=True,
            )
            messagebox.showinfo("PDF Gerado", f"Relatório salvo em:\n{caminho}")
        except Exception as e:
            messagebox.showerror("Erro ao Gerar PDF", f"Não foi possível gerar o PDF:\n{e}")
