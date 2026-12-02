import os
import json

NOME_SISTEMA = "Sistema de Gestão Integrada"
VERSAO = "1.0.0"

CENTROS_CUSTO = {
    "CC_01": {
        "nome": "SP Lasercut",
        "arquivo_db": "dados_sp_lasercut.db",
        "arquivo_lock": "trava_sp_lasercut.lock"
    },
    "CC_02": {
        "nome": "Movile",
        "arquivo_db": "dados_movile.db",
        "arquivo_lock": "trava_movile.lock"
    }
}

ARQUIVO_CONFIG_LOCAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config_local.json")
PASTA_RELATORIOS_TEMP = os.path.join(os.path.expanduser("~"), "Documents", "Relatorios_Gestao")

TEMPO_ESPERA_TENTATIVA = 2.0
MAX_TENTATIVAS_LOCK = 15
TEMPO_EXPIRACAO_LOCK = 35.0
ATRASO_POS_GRAVACAO = 1.5


def salvar_pasta_compartilhada(caminho: str):
    dados = {"pasta_compartilhada": caminho}
    with open(ARQUIVO_CONFIG_LOCAL, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=4)


def carregar_pasta_compartilhada() -> str:
    if os.path.exists(ARQUIVO_CONFIG_LOCAL):
        try:
            with open(ARQUIVO_CONFIG_LOCAL, "r", encoding="utf-8") as f:
                dados = json.load(f)
                caminho = dados.get("pasta_compartilhada", "")
                if caminho and os.path.exists(caminho):
                    return caminho
        except Exception:
            pass
    onedrive_padrao = os.environ.get("OneDrive", os.path.expanduser("~\\OneDrive"))
    if os.path.exists(onedrive_padrao):
        pasta_padrao = os.path.join(onedrive_padrao, "Gestao_Empresarial_BD")
        os.makedirs(pasta_padrao, exist_ok=True)
        return pasta_padrao
    return ""


def garantir_pastas():
    pasta = carregar_pasta_compartilhada()
    if pasta:
        os.makedirs(pasta, exist_ok=True)
    os.makedirs(PASTA_RELATORIOS_TEMP, exist_ok=True)


def obter_caminho_db(codigo_cc: str) -> str:
    garantir_pastas()
    pasta = carregar_pasta_compartilhada()
    nome_arquivo = CENTROS_CUSTO[codigo_cc]["arquivo_db"]
    return os.path.join(pasta, nome_arquivo)


def obter_caminho_lock(codigo_cc: str) -> str:
    garantir_pastas()
    pasta = carregar_pasta_compartilhada()
    nome_arquivo = CENTROS_CUSTO[codigo_cc]["arquivo_lock"]
    return os.path.join(pasta, nome_arquivo)


def obter_caminho_db_usuarios() -> str:
    garantir_pastas()
    pasta = carregar_pasta_compartilhada()
    return os.path.join(pasta, "usuarios_sistema.db")


def obter_caminho_lock_usuarios() -> str:
    garantir_pastas()
    pasta = carregar_pasta_compartilhada()
    return os.path.join(pasta, "trava_usuarios.lock")
