import customtkinter as ctk
from tela_login import TelaLoginFrame
from tela_principal import TelaPrincipalFrame


class AppGestao(ctk.CTk):
    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("Light")
        ctk.set_default_color_theme("blue")

        self.title("Sistema de Gestão Integrada")
        self.geometry("1150x700")
        self.minsize(950, 600)

        self.usuario_logado = None
        self.codigo_cc_atual = None
        self.tela_atual = None

        self.mostrar_tela_login()

    def limpar_tela(self):
        if self.tela_atual is not None:
            self.tela_atual.destroy()
            self.tela_atual = None

    def mostrar_tela_login(self):
        self.limpar_tela()
        self.usuario_logado = None
        self.codigo_cc_atual = None
        self.tela_atual = TelaLoginFrame(self, ao_iniciar_sistema=self.abrir_tela_principal)
        self.tela_atual.pack(fill="both", expand=True)

    def abrir_tela_principal(self, usuario: dict, codigo_cc: str):
        self.limpar_tela()
        self.usuario_logado = usuario
        self.codigo_cc_atual = codigo_cc
        self.tela_atual = TelaPrincipalFrame(
            self,
            usuario=usuario,
            codigo_cc=codigo_cc,
            ao_voltar_login=self.mostrar_tela_login
        )
        self.tela_atual.pack(fill="both", expand=True)


if __name__ == "__main__":
    app = AppGestao()
    app.mainloop()
