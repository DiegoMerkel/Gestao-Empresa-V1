import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

from componentes_ui import EntradaData, formatar_moeda_brl
from database import (
    listar_lancamentos,
    alternar_status_lancamento,
    excluir_lancamento,
    obter_resumo_financeiro,
)
from gerador_pdf import gerar_relatorio_administrativo_pdf
from mod_adm_modal import ModalLancamentoFinanceiro, ModalImportarOrcamento
from mod_adm_parceiros import AbaParceirosFrame
from lock_manager import ErroConcorrenciaOneDrive


class ModuloAdministrativoFrame(ctk.CTkFrame):
    def __init__(self, master, usuario: dict, codigo_cc: str):
        super().__init__(master, fg_color="transparent")
        self.usuario = usuario or {}
        self.codigo_cc = codigo_cc

        if self.codigo_cc == "CC_01":
            self.cor_cc = "#1D4ED8"
            self.cor_cc_hover = "#1E40AF"
        else:
            self.cor_cc = "#0F766E"
            self.cor_cc_hover = "#115E59"

        self.aba_atual = "financeiro"
        self.lancamentos_cache = []
        self.resumo_cache = {}

        self._construir_ui()
        self.recarregar_dados()

    def _construir_ui(self):
        # Barra de abas superiores
        barra_abas = ctk.CTkFrame(self, fg_color="transparent")
        barra_abas.pack(fill="x", pady=(0, 14))

        self.btn_aba_fin = ctk.CTkButton(
            barra_abas,
            text="💰  Fluxo Financeiro",
            height=36,
            corner_radius=8,
            fg_color=self.cor_cc,
            hover_color=self.cor_cc_hover,
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda: self._alternar_aba("financeiro"),
        )
        self.btn_aba_fin.pack(side="left", padx=(0, 8))

        self.btn_aba_parc = ctk.CTkButton(
            barra_abas,
            text="🤝  Clientes & Fornecedores",
            height=36,
            corner_radius=8,
            fg_color="#E2E8F0",
            hover_color="#CBD5E1",
            text_color="#334155",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda: self._alternar_aba("parceiros"),
        )
        self.btn_aba_parc.pack(side="left")

        # Container principal das abas
        self.container_aba = ctk.CTkFrame(self, fg_color="transparent")
        self.container_aba.pack(fill="both", expand=True)

        self.frame_financeiro = ctk.CTkFrame(self.container_aba, fg_color="transparent")
        self.frame_financeiro.pack(fill="both", expand=True)

        self.frame_parceiros = AbaParceirosFrame(
            self.frame_financeiro.master,
            codigo_cc=self.codigo_cc,
            cor_cc=self.cor_cc,
        )

        self._construir_aba_financeira()

    def _alternar_aba(self, aba: str):
        if self.aba_atual == aba:
            return
        self.aba_atual = aba

        if aba == "financeiro":
            self.btn_aba_fin.configure(fg_color=self.cor_cc, hover_color=self.cor_cc_hover, text_color="#FFFFFF")
            self.btn_aba_parc.configure(fg_color="#E2E8F0", hover_color="#CBD5E1", text_color="#334155")
            self.frame_parceiros.pack_forget()
            self.frame_financeiro.pack(fill="both", expand=True)
            self.recarregar_dados()
        else:
            self.btn_aba_parc.configure(fg_color=self.cor_cc, hover_color=self.cor_cc_hover, text_color="#FFFFFF")
            self.btn_aba_fin.configure(fg_color="#E2E8F0", hover_color="#CBD5E1", text_color="#334155")
            self.frame_financeiro.pack_forget()
            self.frame_parceiros.pack(fill="both", expand=True)
            self.frame_parceiros.recarregar_lista()

    def _construir_aba_financeira(self):
        # Cards de resumo
        grid_cards = ctk.CTkFrame(self.frame_financeiro, fg_color="transparent")
        grid_cards.pack(fill="x", pady=(0, 14))

        self.lbl_cards = {}
        cards_info = [
            ("entradas_pagas", "ENTRADAS (PAGAS)", "#16A34A"),
            ("saidas_pagas", "SAÍDAS (PAGAS)", "#DC2626"),
            ("saldo_realizado", "SALDO REALIZADO", "#0F172A"),
            ("a_receber", "A RECEBER", "#2563EB"),
            ("a_pagar", "A PAGAR", "#D97706"),
        ]

        for idx, (chave, titulo, cor_val) in enumerate(cards_info):
            card = ctk.CTkFrame(
                grid_cards,
                fg_color="#FFFFFF",
                corner_radius=10,
                border_width=1,
                border_color="#E2E8F0",
                height=76,
            )
            card.pack(side="left", fill="x", expand=True, padx=(0 if idx == 0 else 8, 0))
            card.pack_propagate(False)

            ctk.CTkLabel(
                card,
                text=titulo,
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color="#64748B",
            ).pack(anchor="w", padx=14, pady=(12, 2))

            lbl_val = ctk.CTkLabel(
                card,
                text="R$ 0,00",
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color=cor_val,
            )
            lbl_val.pack(anchor="w", padx=14)
            self.lbl_cards[chave] = lbl_val

        # Card de Ações e Filtros
        card_acoes = ctk.CTkFrame(
            self.frame_financeiro,
            fg_color="#FFFFFF",
            corner_radius=10,
            border_width=1,
            border_color="#E2E8F0",
        )
        card_acoes.pack(fill="x", pady=(0, 12))

        linha_botoes = ctk.CTkFrame(card_acoes, fg_color="transparent")
        linha_botoes.pack(fill="x", padx=16, pady=(12, 8))

        ctk.CTkButton(
            linha_botoes,
            text="+  Novo Lançamento",
            height=34,
            corner_radius=8,
            fg_color=self.cor_cc,
            hover_color=self.cor_cc_hover,
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._abrir_modal_novo,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            linha_botoes,
            text="📥  Importar Orçamento Aprovado",
            height=34,
            corner_radius=8,
            fg_color="#0F172A",
            hover_color="#1E293B",
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._abrir_modal_importar_orcamento,
        ).pack(side="left")

        ctk.CTkButton(
            linha_botoes,
            text="📄  Exportar PDF",
            height=34,
            corner_radius=8,
            fg_color="#FFFFFF",
            hover_color="#F1F5F9",
            border_width=1,
            border_color="#CBD5E1",
            text_color="#0F172A",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._exportar_pdf,
        ).pack(side="right")

        # Linha de filtros
        linha_filtros = ctk.CTkFrame(card_acoes, fg_color="transparent")
        linha_filtros.pack(fill="x", padx=16, pady=(0, 12))

        ctk.CTkLabel(linha_filtros, text="De:", font=ctk.CTkFont(size=11, weight="bold"), text_color="#475569").pack(side="left", padx=(0, 4))
        self.filtro_data_ini = EntradaData(linha_filtros, cor_destaque=self.cor_cc, width=135, height=32)
        self.filtro_data_ini.pack(side="left", padx=(0, 10))

        ctk.CTkLabel(linha_filtros, text="Até:", font=ctk.CTkFont(size=11, weight="bold"), text_color="#475569").pack(side="left", padx=(0, 4))
        self.filtro_data_fim = EntradaData(linha_filtros, cor_destaque=self.cor_cc, width=135, height=32)
        self.filtro_data_fim.pack(side="left", padx=(0, 10))

        self.filtro_tipo = ctk.CTkComboBox(
            linha_filtros,
            values=["Todos", "Receita", "Despesa"],
            width=110,
            height=32,
            fg_color="#F8FAFC",
            border_color="#CBD5E1",
            text_color="#0F172A",
            state="readonly",
            command=lambda _: self.recarregar_dados(),
        )
        self.filtro_tipo.set("Todos")
        self.filtro_tipo.pack(side="left", padx=(0, 8))

        self.filtro_status = ctk.CTkComboBox(
            linha_filtros,
            values=["Todos", "Pago", "Pendente"],
            width=110,
            height=32,
            fg_color="#F8FAFC",
            border_color="#CBD5E1",
            text_color="#0F172A",
            state="readonly",
            command=lambda _: self.recarregar_dados(),
        )
        self.filtro_status.set("Todos")
        self.filtro_status.pack(side="left", padx=(0, 8))

        self.filtro_busca = ctk.CTkEntry(
            linha_filtros,
            placeholder_text="Buscar descrição, categoria ou parceiro...",
            height=32,
            fg_color="#F8FAFC",
            border_color="#CBD5E1",
            text_color="#0F172A",
        )
        self.filtro_busca.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.filtro_busca.bind("<Return>", lambda _: self.recarregar_dados())

        ctk.CTkButton(
            linha_filtros,
            text="Filtrar",
            width=80,
            height=32,
            corner_radius=8,
            fg_color=self.cor_cc,
            hover_color=self.cor_cc_hover,
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.recarregar_dados,
        ).pack(side="right")

        # Tabela de lançamentos
        card_tabela = ctk.CTkFrame(
            self.frame_financeiro,
            fg_color="#FFFFFF",
            corner_radius=10,
            border_width=1,
            border_color="#E2E8F0",
        )
        card_tabela.pack(fill="both", expand=True)

        cab = ctk.CTkFrame(card_tabela, fg_color="#F1F5F9", corner_radius=6, height=34)
        cab.pack(fill="x", padx=14, pady=(12, 4))
        cab.pack_propagate(False)

        colunas = [
            ("DATA", 90),
            ("TIPO", 85),
            ("DESCRIÇÃO / CATEGORIA", 240),
            ("PARCEIRO", 160),
            ("VALOR", 115),
            ("STATUS", 95),
            ("AÇÕES", 115),
        ]
        for titulo, larg in colunas:
            ctk.CTkLabel(
                cab,
                text=titulo,
                width=larg,
                anchor="w",
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color="#475569",
            ).pack(side="left", padx=6)

        self.scroll_lancamentos = ctk.CTkScrollableFrame(card_tabela, fg_color="transparent")
        self.scroll_lancamentos.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def recarregar_dados(self):
        for w in self.scroll_lancamentos.winfo_children():
            w.destroy()

        try:
            self.lancamentos_cache = listar_lancamentos(
                self.codigo_cc,
                data_inicio=self.filtro_data_ini.obter_texto(),
                data_fim=self.filtro_data_fim.obter_texto(),
                filtro_tipo=self.filtro_tipo.get(),
                filtro_status=self.filtro_status.get(),
                termo_busca=self.filtro_busca.get().strip(),
            )
        except Exception as e:
            ctk.CTkLabel(
                self.scroll_lancamentos,
                text=f"Erro ao carregar: {e}",
                text_color="#DC2626",
            ).pack(pady=24)
            return

        self.resumo_cache = obter_resumo_financeiro(self.lancamentos_cache)
        for chave, lbl in self.lbl_cards.items():
            lbl.configure(text=formatar_moeda_brl(self.resumo_cache.get(chave, 0.0)))

        if not self.lancamentos_cache:
            ctk.CTkLabel(
                self.scroll_lancamentos,
                text="Nenhum lançamento financeiro encontrado para os filtros selecionados.",
                font=ctk.CTkFont(size=12),
                text_color="#64748B",
            ).pack(pady=30)
            return

        for idx, item in enumerate(self.lancamentos_cache):
            bg = "#FFFFFF" if idx % 2 == 0 else "#F8FAFC"
            row = ctk.CTkFrame(self.scroll_lancamentos, fg_color=bg, corner_radius=6, height=40)
            row.pack(fill="x", pady=2)
            row.pack_propagate(False)

            ctk.CTkLabel(row, text=item["data_lancamento"], width=90, anchor="w", font=ctk.CTkFont(size=11), text_color="#334155").pack(side="left", padx=6)

            eh_rec = item["tipo"] == "Receita"
            cor_tipo = "#15803D" if eh_rec else "#B91C1C"
            ctk.CTkLabel(row, text=item["tipo"], width=85, anchor="w", font=ctk.CTkFont(size=11, weight="bold"), text_color=cor_tipo).pack(side="left", padx=6)

            desc_txt = f"{item['descricao']} ({item['categoria']})"
            ctk.CTkLabel(row, text=desc_txt, width=240, anchor="w", font=ctk.CTkFont(size=11, weight="bold"), text_color="#0F172A").pack(side="left", padx=6)

            ctk.CTkLabel(row, text=item.get("parceiro_nome") or "—", width=160, anchor="w", font=ctk.CTkFont(size=11), text_color="#475569").pack(side="left", padx=6)

            ctk.CTkLabel(row, text=formatar_moeda_brl(item["valor"]), width=115, anchor="w", font=ctk.CTkFont(size=11, weight="bold"), text_color=cor_tipo).pack(side="left", padx=6)

            eh_pago = item["status"] == "Pago"
            cor_st = "#16A34A" if eh_pago else "#D97706"
            ctk.CTkLabel(row, text=item["status"], width=95, anchor="w", font=ctk.CTkFont(size=11, weight="bold"), text_color=cor_st).pack(side="left", padx=6)

            box_ac = ctk.CTkFrame(row, width=115, fg_color="transparent")
            box_ac.pack(side="left", padx=6)

            ctk.CTkButton(
                box_ac,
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
                box_ac,
                text="✏️",
                width=30,
                height=26,
                corner_radius=6,
                fg_color="#E2E8F0",
                hover_color="#CBD5E1",
                text_color="#0F172A",
                command=lambda r=item: self._abrir_modal_editar(r),
            ).pack(side="left", padx=(0, 4))

            ctk.CTkButton(
                box_ac,
                text="🗑️",
                width=30,
                height=26,
                corner_radius=6,
                fg_color="#FEE2E2",
                hover_color="#FECACA",
                text_color="#B91C1C",
                command=lambda r=item: self._excluir(r),
            ).pack(side="left")

    def _abrir_modal_novo(self):
        ModalLancamentoFinanceiro(
            self,
            codigo_cc=self.codigo_cc,
            usuario=self.usuario,
            cor_cc=self.cor_cc,
            ao_salvar=self.recarregar_dados,
        )

    def _abrir_modal_editar(self, item: dict):
        ModalLancamentoFinanceiro(
            self,
            codigo_cc=self.codigo_cc,
            usuario=self.usuario,
            cor_cc=self.cor_cc,
            ao_salvar=self.recarregar_dados,
            lancamento_editar=item,
        )

    def _abrir_modal_importar_orcamento(self):
        ModalImportarOrcamento(
            self,
            codigo_cc=self.codigo_cc,
            usuario=self.usuario,
            cor_cc=self.cor_cc,
            ao_importar=self.recarregar_dados,
        )

    def _alternar_status(self, item: dict):
        novo = "Pendente" if item["status"] == "Pago" else "Pago"
        try:
            alternar_status_lancamento(self.codigo_cc, item["id"], novo)
            self.recarregar_dados()
        except ErroConcorrenciaOneDrive as e:
            messagebox.showwarning("Banco Ocupado", str(e))
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível alterar o status: {e}")

    def _excluir(self, item: dict):
        if not messagebox.askyesno("Confirmar Exclusão", f"Excluir o lançamento '{item['descricao']}'?"):
            return
        try:
            excluir_lancamento(self.codigo_cc, item["id"])
            self.recarregar_dados()
        except ErroConcorrenciaOneDrive as e:
            messagebox.showwarning("Banco Ocupado", str(e))
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível excluir: {e}")

    def _exportar_pdf(self):
        try:
            nome_op = self.usuario.get("nome_completo") or self.usuario.get("usuario") or "Operador"
            resumo_pdf = {
                "entradas": self.resumo_cache.get("entradas_pagas", 0.0),
                "saidas": self.resumo_cache.get("saidas_pagas", 0.0),
                "saldo": self.resumo_cache.get("saldo_realizado", 0.0),
                "pendentes_receber": self.resumo_cache.get("a_receber", 0.0),
                "pendentes_pagar": self.resumo_cache.get("a_pagar", 0.0),
            }
            filtros = {
                "data_inicio": self.filtro_data_ini.obter_texto(),
                "data_fim": self.filtro_data_fim.obter_texto(),
                "tipo": self.filtro_tipo.get(),
                "status": self.filtro_status.get(),
                "busca": self.filtro_busca.get().strip(),
            }
            caminho = gerar_relatorio_administrativo_pdf(
                codigo_cc=self.codigo_cc,
                usuario_nome=nome_op,
                lancamentos=self.lancamentos_cache,
                resumo=resumo_pdf,
                filtros=filtros,
                abrir_automaticamente=True,
            )
            messagebox.showinfo("PDF Gerado", f"Relatório salvo em:\n{caminho}")
        except Exception as e:
            messagebox.showerror("Erro ao Gerar PDF", f"Falha ao gerar relatório: {e}")
