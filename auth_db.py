import os
import sqlite3
import hashlib
import time
import socket
from config import obter_caminho_db_usuarios

TEMPO_ESPERA_TENTATIVA = 1.5
MAX_TENTATIVAS_LOCK = 15
TEMPO_EXPIRACAO_LOCK = 35.0
ATRASO_POS_GRAVACAO = 1.0


class TravaUsuarios:
    """Gerencia trava exclusiva para o banco de usuários no OneDrive."""

    def __init__(self, caminho_db: str):
        pasta = os.path.dirname(caminho_db)
        os.makedirs(pasta, exist_ok=True)
        self.caminho_lock = os.path.join(pasta, "trava_usuarios.lock")
        self.nome_maquina = socket.gethostname()
        self.trava_adquirida = False

    def _trava_expirada(self) -> bool:
        try:
            idade = time.time() - os.path.getmtime(self.caminho_lock)
            return idade > TEMPO_EXPIRACAO_LOCK
        except FileNotFoundError:
            return True

    def __enter__(self):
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
                    f.write(f"PC={self.nome_maquina}\nTIME={time.time()}\n")
                self.trava_adquirida = True
                return self
            except FileExistsError:
                tentativas += 1
                time.sleep(TEMPO_ESPERA_TENTATIVA)

        raise TimeoutError("Banco de usuários ocupado por outro computador. Tente novamente em instantes.")

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.trava_adquirida:
            time.sleep(ATRASO_POS_GRAVACAO)
            try:
                if os.path.exists(self.caminho_lock):
                    os.remove(self.caminho_lock)
            except OSError:
                pass
            finally:
                self.trava_adquirida = False


def _gerar_hash_senha(senha: str) -> str:
    return hashlib.sha256(senha.encode("utf-8")).hexdigest()


def inicializar_banco_usuarios():
    caminho_db = obter_caminho_db_usuarios()
    os.makedirs(os.path.dirname(caminho_db), exist_ok=True)
    with sqlite3.connect(caminho_db) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome_completo TEXT NOT NULL,
                usuario TEXT NOT NULL UNIQUE,
                senha_hash TEXT NOT NULL,
                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()


def cadastrar_usuario(nome_completo: str, usuario: str, senha: str) -> tuple[bool, str]:
    nome_completo = nome_completo.strip()
    usuario = usuario.strip().lower()
    senha = senha.strip()

    if not nome_completo or not usuario or not senha:
        return False, "Preencha todos os campos obrigatórios."

    if len(senha) < 4:
        return False, "A senha deve ter pelo menos 4 caracteres."

    try:
        caminho_db = obter_caminho_db_usuarios()
        with TravaUsuarios(caminho_db):
            inicializar_banco_usuarios()
            senha_hash = _gerar_hash_senha(senha)
            with sqlite3.connect(caminho_db) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO usuarios (nome_completo, usuario, senha_hash) VALUES (?, ?, ?)",
                    (nome_completo, usuario, senha_hash)
                )
                conn.commit()
        return True, "Usuário cadastrado com sucesso!"
    except sqlite3.IntegrityError:
        return False, "Este nome de usuário já está em uso."
    except Exception as e:
        return False, f"Erro ao cadastrar usuário: {str(e)}"


def autenticar_usuario(usuario: str, senha: str) -> tuple[bool, str, dict | None]:
    usuario = usuario.strip().lower()
    senha = senha.strip()

    if not usuario or not senha:
        return False, "Informe usuário e senha.", None

    try:
        caminho_db = obter_caminho_db_usuarios()
        if not os.path.exists(caminho_db):
            inicializar_banco_usuarios()

        senha_hash = _gerar_hash_senha(senha)
        with sqlite3.connect(caminho_db) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, nome_completo, usuario FROM usuarios WHERE usuario = ? AND senha_hash = ?",
                (usuario, senha_hash)
            )
            registro = cursor.fetchone()

        if registro:
            dados = {
                "id": registro[0],
                "nome_completo": registro[1],
                "usuario": registro[2]
            }
            return True, f"Bem-vindo(a), {registro[1]}!", dados
        else:
            return False, "Usuário ou senha inválidos.", None
    except Exception as e:
        return False, f"Erro ao autenticar: {str(e)}", None
