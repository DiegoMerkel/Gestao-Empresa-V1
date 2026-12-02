import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

from componentes_ui import EntradaCpfCnpj
from database import (
    listar_parceiros,
    salvar_parceiro,
    excluir_parceiro,
)
from lock_manager import ErroConcorrenciaOneDrive


class AbaParceirosFrame(ctk.CTkFrame):
    """Submódulo de cadastro e gestão de Clientes e Fornecedores."""

    def __init__(self, master, codigo_cc: str, cor_cc: str, ao_atualizar_parceiros=None):
        super().__init__(master, fg_color="transparent")
        self.codigo_cc = codigo_cc
        self.cor_cc = cor_cc
        self.ao_atualizar_parceiros = ao_atualizar_parceiros
        self.id_em_edicao = None
        self.registros_cache = []

        self._construir_interface()
        self.recarregar_lista()

    def _construir_interface(self):
        # =====================================================================
        # CARD SUPERIOR: FORMULÁRIO DE CADASTRO / EDIÇÃO
        # =====================================================================
        card_form = ctk.CTkFrame(
            self,
            fg_color="#FFFFFF",
            corner_radius=12,
            border_width=1,
            border_color="#E2E8F0",
        )
        card_form.pack(fill="x", pady=(0, 14))

        topo_form = ctk.CTkFrame(card_form, fg_color="transparent")
        topo_form.pack(fill="x", padx=20, pady=(14, 8))

        self.lbl_titulo_form = ctk.CTkLabel(
            topo_form,
            text="Novo Cliente / Fornecedor",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#0F172A",
        )
        self.lbl_titulo_form.pack(side="left")

        self.btn_cancelar_edicao = ctk.CTkButton(
            topo_form,
            text="Cancelar Edição",
            width=130,
            height=28,
            corner_radius=6,
            fg_color="#E2E8F0",
            hover_color="#CBD5E1",
            text_color="#0F172A",
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self._limpar_formulario,
        )

        # Linha 1 de campos
        linha1 = ctk.CTkFrame(card_form, fg_color="transparent")
        linha1.pack(fill="x", padx=20, pady=(4, 8))

        # Tipo
        col_tipo = ctk.CTkFrame(linha1, fg_color="transparent")
        col_tipo.pack(side="left", padx=(0, 12))
        ctk.CTkLabel(
            col_tipo, text="Tipo *", font=ctk.CTkFont(size=11, weight="bold"), text_color="#334155"
        ).pack(anchor="w", pady=(0, 3))
        self.combo_tipo = ctk.CTkComboBox(
            col_tipo,
            values=["Cliente", "Fornecedor", "Ambos"],
            width=140,
            height=36,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color="#CBD5E1",
            text_color="#0F172A",
            state="readonly",
        )
        self.combo_tipo.set("Cliente")
        self.combo_tipo.pack()

        # Nome / Razão Social
        col_nome = ctk.CTkFrame(linha1, fg_color="transparent")
        col_nome.pack(side="left", fill="x", expand=True, padx=(0, 12))
        ctk.CTkLabel(
            col_nome, text="Nome / Razão Social *", font=ctk.CTkFont(size=11, weight="bold"), text_color="#334155"
        ).pack(anchor="w", pady=(0, 3))
        self.entry_nome = ctk.CTkEntry(
            col_nome,
            placeholder_text="Ex: Metalúrgica Alfa Ltda",
            height=36,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color="#CBD5E1",
            text_color="#0F172A",
        )
        self.entry_nome.pack(fill="x")

        # CPF / CNPJ com pontuação e validação automática
        col_doc = ctk.CTkFrame(linha1, fg_color="transparent")
        col_doc.pack(side="left")
        ctk.CTkLabel(
            col_doc, text="CPF / CNPJ (Validação Automática)", font=ctk.CTkFont(size=11, weight="bold"), text_color="#334155"
        ).pack(anchor="w", pady=(0, 3))
        self.entry_documento = EntradaCpfCnpj(col_doc, width=210, height=36)
        self.entry_documento.pack()

        # Linha 2 de campos
        linha2 = ctk.CTkFrame(card_form, fg_color="transparent")
        linha2.pack(fill="x", padx=20, pady=(0, 16))

        # Telefone
        col_tel = ctk.CTkFrame(linha2, fg_color="transparent")
        col_tel.pack(side="left", padx=(0, 12))
        ctk.CTkLabel(
            col_tel, text="Telefone / WhatsApp", font=ctk.CTkFont(size=11, weight="bold"), text_color="#334155"
        ).pack(anchor="w", pady=(0, 3))
        self.entry_telefone = ctk.CTkEntry(
            col_tel,
            placeholder_text="(00) 00000-0000",
            width=165,
            height=36,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color="#CBD5E1",
            text_color="#0F172A",
        )
        self.entry_telefone.pack()

        # E-mail
        col_email = ctk.CTkFrame(linha2, fg_color="transparent")
        col_email.pack(side="left", padx=(0, 12))
        ctk.CTkLabel(
            col_email, text="E-mail", font=ctk.CTkFont(size=11, weight="bold"), text_color="#334155"
        ).pack(anchor="w", pady=(0, 3))
        self.entry_email = ctk.CTkEntry(
            col_email,
            placeholder_text="contato@empresa.com.br",
            width=220,
            height=36,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color="#CBD5E1",
            text_color="#0F172A",
        )
        self.entry_email.pack()

        # Observações
        col_obs = ctk.CTkFrame(linha2, fg_color="transparent")
        col_obs.pack(side="left", fill="x", expand=True, padx=(0, 12))
        ctk.CTkLabel(
            col_obs, text="Observações / Endereço", font=ctk.CTkFont(size=11, weight="bold"), text_color="#334155"
        ).pack(anchor="w", pady=(0, 3))
        self.entry_obs = ctk.CTkEntry(
            col_obs,
            placeholder_text="Cidade, contato principal, condições...",
            height=36,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color="#CBD5E1",
            text_color="#0F172A",
        )
        self.entry_obs.pack(fill="x")

        # Botão Salvar
        col_btn = ctk.CTkFrame(linha2, fg_color="transparent")
        col_btn.pack(side="right")
        ctk.CTkLabel(col_btn, text=" ", font=ctk.CTkFont(size=11)).pack(pady=(0, 3))
        self.btn_salvar = ctk.CTkButton(
            col_btn,
            text="💾  Salvar Cadastro",
            width=155,
            height=36,
            corner_radius=8,
            fg_color=self.cor_cc,
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._salvar,
        )
        self.btn_salvar.pack()

        # =====================================================================
        # CARD INFERIOR: BUSCA E LISTAGEM
        # =====================================================================
        card_lista = ctk.CTkFrame(
            self,
            fg_color="#FFFFFF",
            corner_radius=12,
            border_width=1,
            border_color="#E2E8F0",
        )
        card_lista.pack(fill="both", expand=True)

        barra_busca = ctk.CTkFrame(card_lista, fg_color="transparent")
        barra_busca.pack(fill="x", padx=20, pady=(14, 10))

        ctk.CTkLabel(
            barra_busca,
            text="Parceiros Cadastrados",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#0F172A",
        ).pack(side="left")

        self.combo_filtro_tipo = ctk.CTkComboBox(
            barra_busca,
            values=["Todos", "Cliente", "Fornecedor", "Ambos"],
            width=130,
            height=34,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color="#CBD5E1",
            text_color="#0F172A",
            state="readonly",
            command=lambda _: self.recarregar_lista(),
        )
        self.combo_filtro_tipo.set("Todos")
        self.combo_filtro_tipo.pack(side="right", padx=(8, 0))

        self.entry_busca = ctk.CTkEntry(
            barra_busca,
            placeholder_text="🔍 Filtrar por nome ou CPF/CNPJ...",
            width=260,
            height=34,
            corner_radius=8,
            fg_color="#F8FAFC",
            border_color="#CBD5E1",
            text_color="#0F172A",
        )
        self.entry_busca.pack(side="right")
        self.entry_busca.bind("<KeyRelease>", lambda _: self.recarregar_lista())

        # Cabeçalho da tabela
        cabecalho = ctk.CTkFrame(card_lista, fg_color="#F1F5F9", corner_radius=6, height=34)
        cabecalho.pack(fill="x", padx=20, pady=(0, 4))
        cabecalho.pack_propagate(False)

        colunas = [
            ("TIPO", 100),
            ("NOME / RAZÃO SOCIAL", 240),
            ("CPF / CNPJ", 155),
            ("TELEFONE", 130),
            ("E-MAIL", 180),
            ("AÇÕES", 110),
        ]
        for titulo, largura in colunas:
            lbl = ctk.CTkLabel(
                cabecalho,
                text=titulo,
                width=largura,
                anchor="w",
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color="#475569",
            )
            lbl.pack(side="left", padx=6)

        self.scroll_lista = ctk.CTkScrollableFrame(card_lista, fg_color="transparent")
        self.scroll_lista.pack(fill="both", expand=True, padx=14, pady=(0, 12))

    def _limpar_formulario(self):
        self.id_em_edicao = None
        self.lbl_titulo_form.configure(text="Novo Cliente / Fornecedor")
        self.btn_salvar.configure(text="💾  Salvar Cadastro")
        self.btn_cancelar_edicao.pack_forget()

        self.combo_tipo.set("Cliente")
        self.entry_nome.delete(0, "end")
        self.entry_documento.definir_texto("")
        self.entry_telefone.delete(0, "end")
        self.entry_email.delete(0, "end")
        self.entry_obs.delete(0, "end")

    def _carregar_para_edicao(self, item: dict):
        self.id_em_edicao = item["id"]
        self.lbl_titulo_form.configure(text=f"Editando Cadastro #{item['id']}")
        self.btn_salvar.configure(text="✔  Atualizar Cadastro")
        self.btn_cancelar_edicao.pack(side="right")

        self.combo_tipo.set(item.get("tipo") or "Cliente")
        self.entry_nome.delete(0, "end")
        self.entry_nome.insert(0, item.get("nome") or "")
        self.entry_documento.definir_texto(item.get("documento") or "")
        self.entry_telefone.delete(0, "end")
        self.entry_telefone.insert(0, item.get("telefone") or "")
        self.entry_email.delete(0, "end")
        self.entry_email.insert(0, item.get("email") or "")
        self.entry_obs.delete(0, "end")
        self.entry_obs.insert(0, item.get("observacoes") or "")

    def _salvar(self):
        nome = self.entry_nome.get().strip()
        if not nome:
            messagebox.showwarning("Campo Obrigatório", "Informe o Nome ou Razão Social.")
            self.entry_nome.focus()
            return

        doc_valido, msg_doc = self.entry_documento.validar()
        if not doc_valido:
            messagebox.showwarning("Documento Inválido", msg_doc)
            self.entry_documento.focus()
            return

        dados = {
            "tipo": self.combo_tipo.get(),
            "nome": nome,
            "documento": self.entry_documento.obter_texto(),
            "telefone": self.entry_telefone.get().strip(),
            "email": self.entry_email.get().strip(),
            "observacoes": self.entry_obs.get().strip(),
        }

        try:
            salvar_parceiro(self.codigo_cc, dados, parceiro_id=self.id_em_edicao)
            msg = "Cadastro atualizado com sucesso!" if self.id_em_edicao else "Cadastro salvo com sucesso!"
            self._limpar_formulario()
            self.recarregar_lista()
            if self.ao_atualizar_parceiros:
                self.ao_atualizar_parceiros()
            messagebox.showinfo("Sucesso", msg)
        except ErroConcorrenciaOneDrive as e:
            messagebox.showwarning("Banco Ocupado", str(e))
        except Exception as e:
            messagebox.showerror("Erro ao Salvar", f"Não foi possível salvar o cadastro:\n{e}")

    def _excluir(self, item: dict):
        confirmar = messagebox.askyesno(
            "Confirmar Exclusão",
            f"Deseja realmente excluir o cadastro de '{item['nome']}'?",
        )
        if not confirmar:
            return

        try:
            excluir_parceiro(self.codigo_cc, item["id"])
            if self.id_em_edicao == item["id"]:
                self._limpar_formulario()
            self.recarregar_lista()
            if self.ao_atualizar_parceiros:
                self.ao_atualizar_parceiros()
        except ErroConcorrenciaOneDrive as e:
            messagebox.showwarning("Banco Ocupado", str(e))
        except Exception as e:
            messagebox.showerror("Erro ao Excluir", f"Falha ao excluir registro:\n{e}")

    def recarregar_lista(self):
        for widget in self.scroll_lista.winfo_children():
            widget.destroy()

        filtro_tipo = self.combo_filtro_tipo.get()
        termo = self.entry_busca.get().strip()

        try:
            self.registros_cache = listar_parceiros(self.codigo_cc, filtro_tipo=filtro_tipo, termo_busca=termo)
        except Exception as e:
            ctk.CTkLabel(
                self.scroll_lista, text=f"Erro ao carregar dados: {e}", text_color="#DC2626"
            ).pack(pady=20)
            return

        if not self.registros_cache:
            ctk.CTkLabel(
                self.scroll_lista,
                text="Nenhum cliente ou fornecedor encontrado para os filtros informados.",
                font=ctk.CTkFont(size=12),
                text_color="#64748B",
            ).pack(pady=28)
            return

        for idx, item in enumerate(self.registros_cache):
            bg = "#FFFFFF" if idx % 2 == 0 else "#F8FAFC"
            linha = ctk.CTkFrame(self.scroll_lista, fg_color=bg, corner_radius=6, height=38)
            linha.pack(fill="x", pady=2)
            linha.pack_propagate(False)

            tipo = item.get("tipo", "Cliente")
            cor_badge = "#DBEAFE" if tipo == "Cliente" else ("#FEF3C7" if tipo == "Fornecedor" else "#E0E7FF")
            cor_txt = "#1E40AF" if tipo == "Cliente" else ("#92400E" if tipo == "Fornecedor" else "#3730A3")

            box_tipo = ctk.CTkFrame(linha, width=100, height=24, fg_color="transparent")
            box_tipo.pack(side="left", padx=6)
            box_tipo.pack_propagate(False)

            pill = ctk.CTkFrame(box_tipo, fg_color=cor_badge, corner_radius=6)
            pill.pack(anchor="w", pady=1)
            ctk.CTkLabel(
                pill, text=tipo, font=ctk.CTkFont(size=10, weight="bold"), text_color=cor_txt
            ).pack(padx=8, pady=1)

            ctk.CTkLabel(
                linha,
                text=item.get("nome", ""),
                width=240,
                anchor="w",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="#0F172A",
            ).pack(side="left", padx=6)

            ctk.CTkLabel(
                linha,
                text=item.get("documento") or "—",
                width=155,
                anchor="w",
                font=ctk.CTkFont(size=11),
                text_color="#334155",
            ).pack(side="left", padx=6)

            ctk.CTkLabel(
                linha,
                text=item.get("telefone") or "—",
                width=130,
                anchor="w",
                font=ctk.CTkFont(size=11),
                text_color="#334155",
            ).pack(side="left", padx=6)

            ctk.CTkLabel(
                linha,
                text=item.get("email") or "—",
                width=180,
                anchor="w",
                font=ctk.CTkFont(size=11),
                text_color="#475569",
            ).pack(side="left", padx=6)

            box_acoes = ctk.CTkFrame(linha, width=110, fg_color="transparent")
            box_acoes.pack(side="left", padx=6)

            ctk.CTkButton(
                box_acoes,
                text="✏️",
                width=34,
                height=26,
                corner_radius=6,
                fg_color="#E2E8F0",
                hover_color="#CBD5E1",
                text_color="#0F172A",
                command=lambda r=item: self._carregar_para_edicao(r),
            ).pack(side="left", padx=(0, 6))

            ctk.CTkButton(
                box_acoes,
                text="🗑️",
                width=34,
                height=26,
                corner_radius=6,
                fg_color="#FEE2E2",
                hover_color="#FECACA",
                text_color="#B91C1C",
                command=lambda r=item: self._excluir(r),
            ).pack(side="left")
