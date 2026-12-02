import os
import time
import socket
from config import (
    obter_caminho_lock,
    TEMPO_ESPERA_TENTATIVA,
    MAX_TENTATIVAS_LOCK,
    TEMPO_EXPIRACAO_LOCK,
    ATRASO_POS_GRAVACAO
)

class ErroConcorrenciaOneDrive(Exception):
    """Exceção disparada quando o banco permanece ocupado por outro usuário."""
    pass


class TravaOneDrive:
    """
    Gerenciador de contexto (usado com 'with') para garantir exclusividade
    de escrita no banco de dados SQLite dentro da pasta do OneDrive.
    """
    def __init__(self, codigo_cc: str):
        self.codigo_cc = codigo_cc
        self.caminho_lock = obter_caminho_lock(codigo_cc)
        self.nome_maquina = socket.gethostname()
        self.trava_adquirida = False

    def _trava_expirada(self) -> bool:
        """Verifica se o arquivo de trava é antigo (provável travamento de outro PC)."""
        try:
            tempo_modificacao = os.path.getmtime(self.caminho_lock)
            idade_arquivo = time.time() - tempo_modificacao
            return idade_arquivo > TEMPO_EXPIRACAO_LOCK
        except FileNotFoundError:
            return True

    def adquirir(self):
        """Tenta criar o arquivo de trava com atraso entre tentativas."""
        tentativas = 0

        while tentativas < MAX_TENTATIVAS_LOCK:
            if os.path.exists(self.caminho_lock):
                if self._trava_expirada():
                    try:
                        os.remove(self.caminho_lock)
                    except OSError:
                        pass
                else:
                    tentativas += 1
                    time.sleep(TEMPO_ESPERA_TENTATIVA)
                    continue

            try:
                with open(self.caminho_lock, "x", encoding="utf-8") as f:
                    f.write(f"USUARIO_PC={self.nome_maquina}\n")
                    f.write(f"TIMESTAMP={time.time()}\n")
                self.trava_adquirida = True
                return True
            except FileExistsError:
                tentativas += 1
                time.sleep(TEMPO_ESPERA_TENTATIVA)

        raise ErroConcorrenciaOneDrive(
            "O banco de dados está ocupado por outro computador no momento. "
            "Aguarde alguns segundos para a sincronização do OneDrive e tente novamente."
        )

    def liberar(self):
        """Aguarda um breve atraso para sincronização e remove o arquivo de trava."""
        if self.trava_adquirida:
            time.sleep(ATRASO_POS_GRAVACAO)
            try:
                if os.path.exists(self.caminho_lock):
                    os.remove(self.caminho_lock)
            except OSError:
                pass
            finally:
                self.trava_adquirida = False

    def __enter__(self):
        self.adquirir()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.liberar()
