import re
import calendar
from datetime import datetime, date
import customtkinter as ctk


def formatar_moeda_brl(valor: float) -> str:
    negativo = valor < 0
    valor_abs = abs(round(float(valor), 2))
    inteiro, decimal = f"{valor_abs:.2f}".split(".")
    inteiro_formatado = f"{int(inteiro):,}".replace(",", ".")
    prefixo = "-R$ " if negativo else "R$ "
    return f"{prefixo}{inteiro_formatado},{decimal}"


def parse_moeda_brl(texto: str) -> float:
    if not texto:
        return 0.0
    negativo = "-" in str(texto)
    digitos = re.sub(r"\D", "", str(texto))
    if not digitos:
        return 0.0
    valor = int(digitos) / 100.0
    return -valor if negativo else valor


def validar_cpf(cpf: str) -> bool:
    numeros = re.sub(r"\D", "", cpf or "")
    if len(numeros) != 11 or numeros == numeros[0] * 11:
        return False
    soma1 = sum(int(numeros[i]) * (10 - i) for i in range(9))
    digito1 = (soma1 * 10) % 11
    if digito1 == 10:
        digito1 = 0
    if digito1 != int(numeros[9]):
        return False
    soma2 = sum(int(numeros[i]) * (11 - i) for i in range(10))
    digito2 = (soma2 * 10) % 11
    if digito2 == 10:
        digito2 = 0
    return digito2 == int(numeros[10])


def validar_cnpj(cnpj: str) -> bool:
    numeros = re.sub(r"\D", "", cnpj or "")
    if len(numeros) != 14 or numeros == numeros[0] * 14:
        return False
    pesos1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    soma1 = sum(int(numeros[i]) * pesos1[i] for i in range(12))
    resto1 = soma1 % 11
    digito1 = 0 if resto1 < 2 else 11 - resto1
    if digito1 != int(numeros[12]):
        return False
    pesos2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    soma2 = sum(int(numeros[i]) * pesos2[i] for i in range(13))
    resto2 = soma2 % 11
    digito2 = 0 if resto2 < 2 else 11 - resto2
    return digito2 == int(numeros[13])


def formatar_cpf_cnpj(texto: str) -> str:
    digitos = re.sub(r"\D", "", texto or "")[:14]
    if len(digitos) <= 11:
        if len(digitos) <= 3:
            return digitos
        if len(digitos) <= 6:
            return f"{digitos[:3]}.{digitos[3:]}"
        if len(digitos) <= 9:
            return f"{digitos[:3]}.{digitos[3:6]}.{digitos[6:]}"
        return f"{digitos[:3]}.{digitos[3:6]}.{digitos[6:9]}-{digitos[9:]}"
    else:
        if len(digitos) <= 12:
            return f"{digitos[:2]}.{digitos[2:5]}.{digitos[5:8]}/{digitos[8:]}"
        return f"{digitos[:2]}.{digitos[2:5]}.{digitos[5:8]}/{digitos[8:12]}-{digitos[12:]}"


class EntradaMoeda(ctk.CTkEntry):
    """Campo numérico que se comporta exatamente como célula moeda do Excel (R$ 0,00)."""

    def __init__(self, master, valor_inicial: float = 0.0, **kwargs):
        kwargs.setdefault("justify", "right")
        kwargs.setdefault("fg_color", "#F8FAFC")
        kwargs.setdefault("border_color", "#CBD5E1")
        kwargs.setdefault("text_color", "#0F172A")
        super().__init__(master, **kwargs)
        self._centavos = int(round(abs(valor_inicial) * 100))
        self._atualizar_texto()
        self.bind("<KeyPress>", self._ao_pressionar_tecla)
        self.bind("<FocusIn>", lambda e: self.icursor("end"))

    def _atualizar_texto(self):
        self.delete(0, "end")
        self.insert(0, formatar_moeda_brl(self._centavos / 100.0))
        self.icursor("end")

    def _ao_pressionar_tecla(self, event):
        if event.keysym in ("Tab", "ISO_Left_Tab", "Return", "Escape"):
            return
        if event.keysym == "BackSpace":
            self._centavos //= 10
            self._atualizar_texto()
            return "break"
        if event.keysym == "Delete":
            self._centavos = 0
            self._atualizar_texto()
            return "break"
        if event.char and event.char.isdigit():
            if self._centavos < 99999999999:
                self._centavos = (self._centavos * 10) + int(event.char)
                self._atualizar_texto()
            return "break"
        return "break"

    def obter_valor(self) -> float:
        return round(self._centavos / 100.0, 2)

    def definir_valor(self, valor: float):
        self._centavos = int(round(abs(float(valor or 0.0)) * 100))
        self._atualizar_texto()


class SeletorCalendarioPopup(ctk.CTkToplevel):
    """Janela flutuante de calendário para seleção rápida de data."""

    MESES_PT = [
        "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
        "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
    ]

    def __init__(self, master, data_inicial: date, ao_selecionar, cor_destaque: str = "#1D4ED8"):
        super().__init__(master)
        self.ao_selecionar = ao_selecionar
        self.cor_destaque = cor_destaque
        self.ano = data_inicial.year
        self.mes = data_inicial.month
        self.data_selecionada = data_inicial

        self.title("Selecionar Data")
        self.geometry("290x310")
        self.resizable(False, False)
        self.configure(fg_color="#FFFFFF")
        self.transient(master.winfo_toplevel())
        self.grab_set()

        try:
            x = master.winfo_rootx()
            y = master.winfo_rooty() + master.winfo_height() + 4
            self.geometry(f"+{x}+{y}")
        except Exception:
            pass

        self._construir_ui()

    def _construir_ui(self):
        topo = ctk.CTkFrame(self, fg_color="#0F172A", corner_radius=0, height=44)
        topo.pack(fill="x")
        topo.pack_propagate(False)

        ctk.CTkButton(
            topo, text="◀", width=32, height=28, fg_color="#1E293B",
            hover_color="#334155", text_color="#FFFFFF", command=self._mes_anterior
        ).pack(side="left", padx=8)

        self.lbl_mes_ano = ctk.CTkLabel(
            topo, text="", font=ctk.CTkFont(size=13, weight="bold"), text_color="#FFFFFF"
        )
        self.lbl_mes_ano.pack(side="left", expand=True)

        ctk.CTkButton(
            topo, text="▶", width=32, height=28, fg_color="#1E293B",
            hover_color="#334155", text_color="#FFFFFF", command=self._proximo_mes
        ).pack(side="right", padx=8)

        self.grade = ctk.CTkFrame(self, fg_color="#FFFFFF")
        self.grade.pack(fill="both", expand=True, padx=10, pady=8)

        rodape = ctk.CTkFrame(self, fg_color="#F8FAFC", height=36)
        rodape.pack(fill="x")
        ctk.CTkButton(
            rodape, text="Hoje", width=80, height=26, fg_color=self.cor_destaque,
            text_color="#FFFFFF", font=ctk.CTkFont(size=11, weight="bold"),
            command=self._selecionar_hoje
        ).pack(pady=5)

        self._renderizar_dias()

    def _renderizar_dias(self):
        for w in self.grade.winfo_children():
            w.destroy()

        self.lbl_mes_ano.configure(text=f"{self.MESES_PT[self.mes - 1]} {self.ano}")

        dias_semana = ["Dom", "Seg", "Ter", "Qua", "Qui", "Sex", "Sáb"]
        for col, nome in enumerate(dias_semana):
            ctk.CTkLabel(
                self.grade, text=nome, font=ctk.CTkFont(size=11, weight="bold"),
                text_color="#64748B", width=34
            ).grid(row=0, column=col, pady=(0, 4))

        cal = calendar.Calendar(firstweekday=6)
        semanas = cal.monthdayscalendar(self.ano, self.mes)
        hoje = date.today()

        for linha, semana in enumerate(semanas, start=1):
            for col, dia in enumerate(semana):
                if dia == 0:
                    ctk.CTkLabel(self.grade, text="", width=34, height=28).grid(row=linha, column=col)
                else:
                    data_btn = date(self.ano, self.mes, dia)
                    eh_sel = data_btn == self.data_selecionada
                    eh_hoje = data_btn == hoje
                    cor_fg = self.cor_destaque if eh_sel else ("#E2E8F0" if eh_hoje else "transparent")
                    cor_txt = "#FFFFFF" if eh_sel else "#0F172A"
                    ctk.CTkButton(
                        self.grade,
                        text=str(dia),
                        width=34,
                        height=28,
                        corner_radius=6,
                        fg_color=cor_fg,
                        hover_color="#CBD5E1",
                        text_color=cor_txt,
                        font=ctk.CTkFont(size=11, weight="bold" if (eh_sel or eh_hoje) else "normal"),
                        command=lambda d=data_btn: self._confirmar(d),
                    ).grid(row=linha, column=col, padx=1, pady=1)

    def _mes_anterior(self):
        if self.mes == 1:
            self.mes = 12
            self.ano -= 1
        else:
            self.mes -= 1
        self._renderizar_dias()

    def _proximo_mes(self):
        if self.mes == 12:
            self.mes = 1
            self.ano += 1
        else:
            self.mes += 1
        self._renderizar_dias()

    def _selecionar_hoje(self):
        self._confirmar(date.today())

    def _confirmar(self, data_escolhida: date):
        self.ao_selecionar(data_escolhida)
        self.destroy()


class EntradaData(ctk.CTkFrame):
    """Campo de data DD/MM/AAAA com máscara automática e botão de calendário."""

    def __init__(self, master, data_inicial: date | None = None, cor_destaque: str = "#1D4ED8", height: int = 36, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.cor_destaque = cor_destaque

        self.entry = ctk.CTkEntry(
            self,
            placeholder_text="DD/MM/AAAA",
            height=height,
            fg_color="#F8FAFC",
            border_color="#CBD5E1",
            text_color="#0F172A",
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 4))
        self.entry.bind("<KeyRelease>", self._ao_digitar)

        self.btn_cal = ctk.CTkButton(
            self,
            text="📅",
            width=36,
            height=height,
            corner_radius=8,
            fg_color="#E2E8F0",
            hover_color="#CBD5E1",
            text_color="#0F172A",
            font=ctk.CTkFont(size=14),
            command=self._abrir_calendario,
        )
        self.btn_cal.pack(side="right")

        if data_inicial is not None:
            self.definir_data(data_inicial)

    def _ao_digitar(self, event):
        if event.keysym in ("BackSpace", "Delete", "Left", "Right", "Tab"):
            return
        digitos = re.sub(r"\D", "", self.entry.get())[:8]
        formatado = ""
        if len(digitos) <= 2:
            formatado = digitos
        elif len(digitos) <= 4:
            formatado = f"{digitos[:2]}/{digitos[2:]}"
        else:
            formatado = f"{digitos[:2]}/{digitos[2:4]}/{digitos[4:]}"
        if self.entry.get() != formatado:
            self.entry.delete(0, "end")
            self.entry.insert(0, formatado)

    def _abrir_calendario(self):
        data_atual = self.obter_data() or date.today()
        SeletorCalendarioPopup(
            self,
            data_inicial=data_atual,
            ao_selecionar=self.definir_data,
            cor_destaque=self.cor_destaque,
        )

    def definir_data(self, data_obj: date | str):
        self.entry.delete(0, "end")
        if isinstance(data_obj, date):
            self.entry.insert(0, data_obj.strftime("%d/%m/%Y"))
        elif isinstance(data_obj, str) and data_obj.strip():
            txt = data_obj.strip()
            if "-" in txt and len(txt) >= 10:
                try:
                    dt = datetime.strptime(txt[:10], "%Y-%m-%d").date()
                    self.entry.insert(0, dt.strftime("%d/%m/%Y"))
                    return
                except ValueError:
                    pass
            self.entry.insert(0, txt)

    def obter_data(self) -> date | None:
        txt = self.entry.get().strip()
        if not txt:
            return None
        try:
            return datetime.strptime(txt, "%d/%m/%Y").date()
        except ValueError:
            return None

    def obter_texto(self) -> str:
        return self.entry.get().strip()

    def obter_iso(self) -> str:
        dt = self.obter_data()
        return dt.strftime("%Y-%m-%d") if dt else ""


class EntradaCpfCnpj(ctk.CTkFrame):
    """Campo de CPF/CNPJ com pontuação automática e validação matemática em tempo real."""

    def __init__(self, master, height: int = 36, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        self.entry = ctk.CTkEntry(
            self,
            placeholder_text="CPF ou CNPJ",
            height=height,
            fg_color="#F8FAFC",
            border_color="#CBD5E1",
            text_color="#0F172A",
        )
        self.entry.pack(fill="x", expand=True)
        self.entry.bind("<KeyRelease>", self._ao_digitar)

        self.lbl_status = ctk.CTkLabel(
            self,
            text="",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#64748B",
            height=14,
        )
        self.lbl_status.pack(anchor="w", pady=(2, 0))

    def _ao_digitar(self, event=None):
        texto_atual = self.entry.get()
        formatado = formatar_cpf_cnpj(texto_atual)
        if texto_atual != formatado:
            self.entry.delete(0, "end")
            self.entry.insert(0, formatado)
        self.validar()

    def validar(self) -> tuple[bool, str]:
        digitos = re.sub(r"\D", "", self.entry.get())
        if not digitos:
            self.entry.configure(border_color="#CBD5E1")
            self.lbl_status.configure(text="", text_color="#64748B")
            return True, "Vazio"

        if len(digitos) == 11:
            if validar_cpf(digitos):
                self.entry.configure(border_color="#16A34A")
                self.lbl_status.configure(text="✓ CPF válido", text_color="#16A34A")
                return True, "CPF"
            else:
                self.entry.configure(border_color="#DC2626")
                self.lbl_status.configure(text="✕ CPF inválido", text_color="#DC2626")
                return False, "CPF inválido"

        if len(digitos) == 14:
            if validar_cnpj(digitos):
                self.entry.configure(border_color="#16A34A")
                self.lbl_status.configure(text="✓ CNPJ válido", text_color="#16A34A")
                return True, "CNPJ"
            else:
                self.entry.configure(border_color="#DC2626")
                self.lbl_status.configure(text="✕ CNPJ inválido", text_color="#DC2626")
                return False, "CNPJ inválido"

        self.entry.configure(border_color="#F59E0B")
        self.lbl_status.configure(text="Documento incompleto (11 ou 14 dígitos)", text_color="#D97706")
        return False, "Incompleto"

    def obter_texto(self) -> str:
        return self.entry.get().strip()

    def definir_texto(self, valor: str):
        self.entry.delete(0, "end")
        if valor:
            self.entry.insert(0, formatar_cpf_cnpj(valor))
        self.validar()
