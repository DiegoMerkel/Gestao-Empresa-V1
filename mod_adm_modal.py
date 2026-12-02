import tkinter as tk
from tkinter import messagebox
from datetime import date
import customtkinter as ctk

from componentes_ui import EntradaData, EntradaMoeda, formatar_moeda_brl
from database import (
    listar_parceiros,
    salvar_lancamento,
    listar_orcamentos_aprovados,
    faturar_orcamento_aprovado,
)
from lock_manager import ErroConcorrenciaOneDrive


class ModalLancamentoFinanceiro(ctk.CTkToplevel):
    """Janela modal para criar ou editar lançamentos financeiros."""

    CATEGORIAS_RECEITA = ["Vendas / Serviços", "Orçamento Faturado", "Outras Receitas"]
    CATEGORIAS_DESPESA = ["Matéria-Prima", "Manutenção", "Folha / Encargos", "Impostos", "Operacional", "Outros"]
    FORMAS_PAGAMENTO = ["PIX", "Boleto", "Transferência", "Cartão Crédito", "Cartão Débito", "Dinheiro"]

    def __init__(self, master, codigo_cc: str, cor_cc: str, usuario_nome: str, ao_salvar, item_edicao: dict | None = None):
        super().__init__(master)
        self.codigo_cc = codigo_cc
        self.cor_cc = cor_cc
        self.usuario_nome = usuario_nome
        self.ao_salvar = ao_salvar
        self.item_edicao = item_edicao

        self.title("Editar Lançamento" if item_edicao else "Novo Lançamento Financeiro")
        self.geometry("540x510")
        self.resizable(False, False)
        self.configure(fg_color="#FFFFFF")
        self.transient(master.winfo_toplevel())
        self.grab_set()

        self._construir_ui()
        if item_edicao:
            self._preencher_edicao()

    def _construir_ui(self):
        topo = ctk.CTkFrame(self, fg_color="#0F172A", corner_radius=0, height=50)
        topo.pack(fill="x")
        topo.pack_propagate(False)
        titulo = "Editar Lançamento" if self.item_edicao else "Novo Lançamento Financeiro"
        ctk.CTkLabel(topo, text=titulo, font=ctk.CTkFont(size=15, weight="bold"), text_color="#FFFFFF").pack(side="left", padx=20)

        corpo = ctk.CTkFrame(self, fg_color="transparent")
        corpo.pack(fill="both", expand=True, padx=22, pady=16)

        l1 = ctk.CTkFrame(corpo, fg_color="transparent")
        l1.pack(fill="x", pady=(0, 10))

        c_tipo = ctk.CTkFrame(l1, fg_color="transparent")
        c_tipo.pack(side="left", padx=(0, 12))
        ctk.CTkLabel(c_tipo, text="Tipo *", font=ctk.CTkFont(size=11, weight="bold"), text_color="#334155").pack(anchor="w")
        self.combo_tipo = ctk.CTkComboBox(
            c_tipo, values=["Receita", "Despesa"], width=140, height=36,
            fg_color="#F8FAFC", border_color="#CBD5E1", text_color="#0F172A",
            state="readonly", command=self._atualizar_categorias
        )
        self.combo_tipo.set("Receita")
        self.combo_tipo.pack()

        c_data = ctk.CTkFrame(l1, fg_color="transparent")
        c_data.pack(side="left", padx=(0, 12))
        ctk.CTkLabel(c_data, text="Data *", font=ctk.CTkFont(size=11, weight="bold"), text_color="#334155").pack(anchor="w")
        self.entry_data = EntradaData(c_data, data_inicial=date.today(), cor_destaque=self.cor_cc, width=155, height=36)
        self.entry_data.pack()

        c_valor = ctk.CTkFrame(l1, fg_color="transparent")
        c_valor.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(c_valor, text="Valor *", font=ctk.CTkFont(size=11, weight="bold"), text_color="#334155").pack(anchor="w")
        self.entry_valor = EntradaMoeda(c_valor, height=36)
        self.entry_valor.pack(fill="x")

        l2 = ctk.CTkFrame(corpo, fg_color="transparent")
        l2.pack(fill="x", pady=(0, 10))

        c_cat = ctk.CTkFrame(l2, fg_color="transparent")
        c_cat.pack(side="left", padx=(0, 12))
        ctk.CTkLabel(c_cat, text="Categoria *", font=ctk.CTkFont(size=11, weight="bold"), text_color="#334155").pack(anchor="w")
        self.combo_categoria = ctk.CTkComboBox(
            c_cat, values=self.CATEGORIAS_RECEITA, width=210, height=36,
            fg_color="#F8FAFC", border_color="#CBD5E1", text_color="#0F172A"
        )
        self.combo_categoria.set(self.CATEGORIAS_RECEITA[0])
        self.combo_categoria.pack()

        c_parc = ctk.CTkFrame(l2, fg_color="transparent")
        c_parc.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(c_parc, text="Cliente / Fornecedor", font=ctk.CTkFont(size=11, weight="bold"), text_color="#334155").pack(anchor="w")
        nomes_parceiros = [""] + [p["nome"] for p in listar_parceiros(self.codigo_cc)]
        self.combo_parceiro = ctk.CTkComboBox(
            c_parc, values=nomes_parceiros, height=36,
            fg_color="#F8FAFC", border_color="#CBD5E1", text_color="#0F172A"
        )
        self.combo_parceiro.set("")
        self.combo_parceiro.pack(fill="x")

        ctk.CTkLabel(corpo, text="Descrição *", font=ctk.CTkFont(size=11, weight="bold"), text_color="#334155").pack(anchor="w")
        self.entry_descricao = ctk.CTkEntry(
            corpo, placeholder_text="Ex: Corte a laser lote #42", height=36,
            fg_color="#F8FAFC", border_color="#CBD5E1", text_color="#0F172A"
        )
        self.entry_descricao.pack(fill="x", pady=(0, 10))

        l3 = ctk.CTkFrame(corpo, fg_color="transparent")
        l3.pack(fill="x", pady=(0, 10))

        c_pag = ctk.CTkFrame(l3, fg_color="transparent")
        c_pag.pack(side="left", padx=(0, 12))
        ctk.CTkLabel(c_pag, text="Forma de Pagamento", font=ctk.CTkFont(size=11, weight="bold"), text_color="#334155").pack(anchor="w")
        self.combo_pagamento = ctk.CTkComboBox(
            c_pag, values=self.FORMAS_PAGAMENTO, width=220, height=36,
            fg_color="#F8FAFC", border_color="#CBD5E1", text_color="#0F172A"
        )
        self.combo_pagamento.set("PIX")
        self.combo_pagamento.pack()

        c_st = ctk.CTkFrame(l3, fg_color="transparent")
        c_st.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(c_st, text="Status *", font=ctk.CTkFont(size=11, weight="bold"), text_color="#334155").pack(anchor="w")
        self.combo_status = ctk.CTkComboBox(
            c_st, values=["Pago", "Pendente"], height=36,
            fg_color="#F8FAFC", border_color="#CBD5E1", text_color="#0F172A", state="readonly"
        )
        self.combo_status.set("Pago")
        self.combo_status.pack(fill="x")

        ctk.CTkLabel(corpo, text="Observações", font=ctk.CTkFont(size=11, weight="bold"), text_color="#334155").pack(anchor="w")
        self.entry_obs = ctk.CTkEntry(
            corpo, placeholder_text="Opcional...", height=36,
            fg_color="#F8FAFC", border_color="#CBD5E1", text_color="#0F172A"
        )
        self.entry_obs.pack(fill="x", pady=(0, 16))

        rodape = ctk.CTkFrame(corpo, fg_color="transparent")
        rodape.pack(fill="x", side="bottom")
        ctk.CTkButton(rodape, text="Cancelar", width=110, height=38, fg_color="#E2E8F0", hover_color="#CBD5E1", text_color="#0F172A", command=self.destroy).pack(side="left")
        ctk.CTkButton(rodape, text="Salvar Lançamento", width=180, height=38, fg_color=self.cor_cc, text_color="#FFFFFF", font=ctk.CTkFont(size=12, weight="bold"), command=self._confirmar).pack(side="right")

    def _atualizar_categorias(self, tipo: str):
        lista = self.CATEGORIAS_RECEITA if tipo == "Receita" else self.CATEGORIAS_DESPESA
        self.combo_categoria.configure(values=lista)
        self.combo_categoria.set(lista[0])

    def _preencher_edicao(self):
        it = self.item_edicao
        self.combo_tipo.set(it["tipo"])
        self._atualizar_categorias(it["tipo"])
        self.entry_data.definir_data(it["data_lancamento"])
        self.entry_valor.definir_valor(it["valor"])
        self.combo_categoria.set(it["categoria"])
        self.combo_parceiro.set(it.get("parceiro_nome", ""))
        self.entry_descricao.insert(0, it["descricao"])
        self.combo_pagamento.set(it.get("forma_pagamento", "PIX"))
        self.combo_status.set(it["status"])
        self.entry_obs.insert(0, it.get("observacoes", ""))

    def _confirmar(self):
        data_br = self.entry_data.obter_texto()
        if not self.entry_data.obter_data():
            messagebox.showwarning("Data Inválida", "Informe uma data válida no formato DD/MM/AAAA.", parent=self)
            return
        valor = self.entry_valor.obter_valor()
        if valor <= 0:
            messagebox.showwarning("Valor Inválido", "Informe um valor maior que zero.", parent=self)
            return
        desc = self.entry_descricao.get().strip()
        if not desc:
            messagebox.showwarning("Campo Obrigatório", "Informe a descrição do lançamento.", parent=self)
            return

        dados = {
            "data_lancamento": data_br,
            "tipo": self.combo_tipo.get(),
            "categoria": self.combo_categoria.get().strip(),
            "descricao": desc,
            "parceiro_nome": self.combo_parceiro.get().strip(),
            "valor": valor,
            "forma_pagamento": self.combo_pagamento.get().strip(),
            "status": self.combo_status.get(),
            "observacoes": self.entry_obs.get().strip(),
            "usuario_registro": self.usuario_nome,
        }
        try:
            lid = self.item_edicao["id"] if self.item_edicao else None
            salvar_lancamento(self.codigo_cc, dados, lancamento_id=lid)
            self.ao_salvar()
            self.destroy()
        except ErroConcorrenciaOneDrive as e:
            messagebox.showwarning("Banco Ocupado", str(e), parent=self)
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao salvar lançamento: {e}", parent=self)


class ModalImportarOrcamento(ctk.CTkToplevel):
    """Modal para importar orçamentos aprovados para Contas a Receber."""

    def __init__(self, master, codigo_cc: str, cor_cc: str, usuario_nome: str, ao_importar):
        super().__init__(master)
        self.codigo_cc = codigo_cc
        self.cor_cc = cor_cc
        self.usuario_nome = usuario_nome
        self.ao_importar = ao_importar

        self.title("Importar Orçamento Aprovado")
        self.geometry("620x420")
        self.resizable(False, False)
        self.configure(fg_color="#FFFFFF")
        self.transient(master.winfo_toplevel())
        self.grab_set()

        self._construir_ui()

    def _construir_ui(self):
        topo = ctk.CTkFrame(self, fg_color="#0F172A", corner_radius=0, height=50)
        topo.pack(fill="x")
        topo.pack_propagate(False)
        ctk.CTkLabel(topo, text="Orçamentos Aprovados Disponíveis", font=ctk.CTkFont(size=15, weight="bold"), text_color="#FFFFFF").pack(side="left", padx=20)

        lista_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        lista_frame.pack(fill="both", expand=True, padx=18, pady=14)

        orcamentos = listar_orcamentos_aprovados(self.codigo_cc)
        if not orcamentos:
            ctk.CTkLabel(
                lista_frame,
                text="Nenhum orçamento com status 'Aprovado' aguardando faturamento.",
                font=ctk.CTkFont(size=13),
                text_color="#64748B",
            ).pack(pady=60)
            return

        for orc in orcamentos:
            card = ctk.CTkFrame(lista_frame, fg_color="#F8FAFC", corner_radius=8, border_width=1, border_color="#CBD5E1")
            card.pack(fill="x", pady=5)

            info = f"Orçamento #{orc['id']} • {orc['cliente_nome']} ({orc['data_emissao']})"
            ctk.CTkLabel(card, text=info, font=ctk.CTkFont(size=12, weight="bold"), text_color="#0F172A").pack(side="left", padx=12, pady=12)

            ctk.CTkButton(
                card,
                text=f"Faturar {formatar_moeda_brl(orc['valor_total'])}",
                width=165,
                height=32,
                fg_color=self.cor_cc,
                text_color="#FFFFFF",
                font=ctk.CTkFont(size=11, weight="bold"),
                command=lambda o=orc: self._faturar(o),
            ).pack(side="right", padx=12)

    def _faturar(self, orc: dict):
        if not messagebox.askyesno("Confirmar Importação", f"Gerar receita a receber para o Orçamento #{orc['id']}?", parent=self):
            return
        try:
            faturar_orcamento_aprovado(self.codigo_cc, orc["id"], self.usuario_nome)
            self.ao_importar()
            messagebox.showinfo("Sucesso", f"Orçamento #{orc['id']} importado para Contas a Receber!", parent=self)
            self.destroy()
        except ErroConcorrenciaOneDrive as e:
            messagebox.showwarning("Banco Ocupado", str(e), parent=self)
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao faturar orçamento: {e}", parent=self)
