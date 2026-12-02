import os
from datetime import datetime

EXTENSOES_PERMITIDAS = {".py", ".md"}
PASTAS_IGNORADAS = {".git", "__pycache__", ".venv", "venv", "env", ".idea", ".vscode"}
ARQUIVOS_IGNORADOS = {"empacotar_contexto.py", "contexto_projeto.txt"}
ARQUIVO_SAIDA = "contexto_projeto.txt"


def gerar_pacote_contexto():
    diretorio_raiz = os.path.dirname(os.path.abspath(__file__))
    arquivos_coletados = []

    for raiz, pastas, arquivos in os.walk(diretorio_raiz):
        pastas[:] = sorted([p for p in pastas if p not in PASTAS_IGNORADAS])
        for nome_arquivo in sorted(arquivos):
            if nome_arquivo in ARQUIVOS_IGNORADOS:
                continue
            ext = os.path.splitext(nome_arquivo)[1].lower()
            if ext in EXTENSOES_PERMITIDAS:
                caminho_completo = os.path.join(raiz, nome_arquivo)
                caminho_relativo = os.path.relpath(caminho_completo, diretorio_raiz)
                arquivos_coletados.append((caminho_relativo, caminho_completo))

    data_hora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    linhas_saida = [
        "=" * 80,
        f"CONTEXTO COMPLETO DO PROJETO - GERADO EM {data_hora}",
        f"TOTAL DE ARQUIVOS INCLUÍDOS: {len(arquivos_coletados)}",
        "=" * 80,
        "",
    ]

    for caminho_relativo, caminho_completo in arquivos_coletados:
        linhas_saida.append("=" * 80)
        linhas_saida.append(f"ARQUIVO: {caminho_relativo}")
        linhas_saida.append("=" * 80)
        try:
            with open(caminho_completo, "r", encoding="utf-8") as f:
                conteudo = f.read()
        except UnicodeDecodeError:
            with open(caminho_completo, "r", encoding="latin-1") as f:
                conteudo = f.read()

        linhas_saida.append(conteudo.rstrip())
        linhas_saida.append("")
        linhas_saida.append("")

    caminho_saida = os.path.join(diretorio_raiz, ARQUIVO_SAIDA)
    with open(caminho_saida, "w", encoding="utf-8") as f_out:
        f_out.write("\n".join(linhas_saida))

    print(f"Arquivo '{ARQUIVO_SAIDA}' gerado com sucesso!")
    print(f"Total de arquivos empacotados: {len(arquivos_coletados)}")
    for rel, _ in arquivos_coletados:
        print(f" - {rel}")


if __name__ == "__main__":
    gerar_pacote_contexto()
