import sqlite3
from datetime import datetime
from config import obter_caminho_db
from lock_manager import TravaOneDrive


def _iso(data_br: str) -> str:
    try:
        return datetime.strptime(data_br.strip(), "%d/%m/%Y").strftime("%Y-%m-%d")
    except ValueError:
        return datetime.now().strftime("%Y-%m-%d")


def inicializar_banco_cc(codigo_cc: str):
    with sqlite3.connect(obter_caminho_db(codigo_cc)) as conn:
        c = conn.cursor()
        c.execute("""CREATE TABLE IF NOT EXISTS parceiros (
            id INTEGER PRIMARY KEY AUTOINCREMENT, tipo_parceiro TEXT NOT NULL, nome_razao TEXT NOT NULL,
            cpf_cnpj TEXT, telefone TEXT, email TEXT, cidade_uf TEXT, observacoes TEXT, criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        c.execute("""CREATE TABLE IF NOT EXISTS lancamentos_financeiros (
            id INTEGER PRIMARY KEY AUTOINCREMENT, data_lancamento TEXT NOT NULL, data_iso TEXT NOT NULL,
            tipo TEXT NOT NULL, categoria TEXT NOT NULL, descricao TEXT NOT NULL, parceiro_nome TEXT,
            valor REAL NOT NULL, forma_pagamento TEXT NOT NULL, status TEXT NOT NULL, observacoes TEXT,
            usuario_registro TEXT, orcamento_id INTEGER, criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        try:
            c.execute("ALTER TABLE lancamentos_financeiros ADD COLUMN orcamento_id INTEGER")
        except sqlite3.OperationalError:
            pass
        c.execute("""CREATE TABLE IF NOT EXISTS orcamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT, numero TEXT NOT NULL, data_emissao TEXT NOT NULL,
            data_iso TEXT NOT NULL, validade TEXT, cliente_nome TEXT NOT NULL, cliente_doc TEXT,
            valor_total REAL NOT NULL, status TEXT NOT NULL DEFAULT 'Aguardando Aprovação',
            observacoes TEXT, usuario_registro TEXT, criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        c.execute("""CREATE TABLE IF NOT EXISTS orcamento_itens (
            id INTEGER PRIMARY KEY AUTOINCREMENT, orcamento_id INTEGER NOT NULL, descricao TEXT NOT NULL,
            quantidade REAL NOT NULL, valor_unitario REAL NOT NULL, subtotal REAL NOT NULL)""")
        conn.commit()


def salvar_parceiro(codigo_cc: str, dados: dict, parceiro_id: int | None = None):
    with TravaOneDrive(codigo_cc):
        inicializar_banco_cc(codigo_cc)
        with sqlite3.connect(obter_caminho_db(codigo_cc)) as conn:
            vals = (dados.get("tipo", "Cliente"), dados.get("nome", "").strip(), dados.get("documento", ""),
                    dados.get("telefone", ""), dados.get("email", ""), dados.get("cidade_uf", ""), dados.get("observacoes", ""))
            if parceiro_id is None:
                conn.execute("INSERT INTO parceiros (tipo_parceiro, nome_razao, cpf_cnpj, telefone, email, cidade_uf, observacoes) VALUES (?,?,?,?,?,?,?)", vals)
            else:
                conn.execute("UPDATE parceiros SET tipo_parceiro=?, nome_razao=?, cpf_cnpj=?, telefone=?, email=?, cidade_uf=?, observacoes=? WHERE id=?", (*vals, parceiro_id))
            conn.commit()


def listar_parceiros(codigo_cc: str, filtro_tipo: str = "Todos", termo_busca: str = "") -> list[dict]:
    inicializar_banco_cc(codigo_cc)
    q = "SELECT id, tipo_parceiro, nome_razao, cpf_cnpj, telefone, email, observacoes FROM parceiros WHERE 1=1"
    p = []
    if filtro_tipo and filtro_tipo != "Todos":
        q += " AND (tipo_parceiro = ? OR tipo_parceiro = 'Ambos')"
        p.append(filtro_tipo)
    if termo_busca.strip():
        t = f"%{termo_busca.strip()}%"
        q += " AND (nome_razao LIKE ? OR cpf_cnpj LIKE ?)"
        p.extend([t, t])
    with sqlite3.connect(obter_caminho_db(codigo_cc)) as conn:
        rows = conn.execute(q + " ORDER BY nome_razao ASC", p).fetchall()
    return [{"id": r[0], "tipo": r[1], "nome": r[2], "documento": r[3] or "", "telefone": r[4] or "", "email": r[5] or "", "observacoes": r[6] or ""} for r in rows]


def excluir_parceiro(codigo_cc: str, parceiro_id: int):
    with TravaOneDrive(codigo_cc):
        with sqlite3.connect(obter_caminho_db(codigo_cc)) as conn:
            conn.execute("DELETE FROM parceiros WHERE id = ?", (parceiro_id,))
            conn.commit()


def salvar_lancamento(codigo_cc: str, dados: dict, lancamento_id: int | None = None):
    with TravaOneDrive(codigo_cc):
        inicializar_banco_cc(codigo_cc)
        dt = dados["data_lancamento"].strip()
        vals = (dt, _iso(dt), dados["tipo"], dados["categoria"], dados["descricao"].strip(), dados.get("parceiro_nome", ""),
                float(dados["valor"]), dados["forma_pagamento"], dados["status"], dados.get("observacoes", ""), dados.get("usuario_registro", ""), dados.get("orcamento_id"))
        with sqlite3.connect(obter_caminho_db(codigo_cc)) as conn:
            if lancamento_id is None:
                conn.execute("INSERT INTO lancamentos_financeiros (data_lancamento, data_iso, tipo, categoria, descricao, parceiro_nome, valor, forma_pagamento, status, observacoes, usuario_registro, orcamento_id) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", vals)
            else:
                conn.execute("UPDATE lancamentos_financeiros SET data_lancamento=?, data_iso=?, tipo=?, categoria=?, descricao=?, parceiro_nome=?, valor=?, forma_pagamento=?, status=?, observacoes=?, usuario_registro=?, orcamento_id=? WHERE id=?", (*vals, lancamento_id))
            conn.commit()


def listar_lancamentos(codigo_cc: str, data_ini: str = "", data_fim: str = "", tipo: str = "Todos", status: str = "Todos", busca: str = "") -> list[dict]:
    inicializar_banco_cc(codigo_cc)
    q = "SELECT id, data_lancamento, tipo, categoria, descricao, parceiro_nome, valor, forma_pagamento, status, observacoes, orcamento_id FROM lancamentos_financeiros WHERE 1=1"
    p = []
    if data_ini.strip(): q += " AND data_iso >= ?"; p.append(_iso(data_ini))
    if data_fim.strip(): q += " AND data_iso <= ?"; p.append(_iso(data_fim))
    if tipo != "Todos": q += " AND tipo = ?"; p.append(tipo)
    if status != "Todos": q += " AND status = ?"; p.append(status)
    if busca.strip():
        t = f"%{busca.strip()}%"
        q += " AND (descricao LIKE ? OR categoria LIKE ? OR parceiro_nome LIKE ?)"
        p.extend([t, t, t])
    with sqlite3.connect(obter_caminho_db(codigo_cc)) as conn:
        rows = conn.execute(q + " ORDER BY data_iso DESC, id DESC", p).fetchall()
    return [{"id": r[0], "data_lancamento": r[1], "tipo": r[2], "categoria": r[3], "descricao": r[4], "parceiro_nome": r[5] or "", "valor": float(r[6]), "forma_pagamento": r[7], "status": r[8], "observacoes": r[9] or "", "orcamento_id": r[10]} for r in rows]


def alternar_status_lancamento(codigo_cc: str, lancamento_id: int, novo_status: str):
    with TravaOneDrive(codigo_cc):
        with sqlite3.connect(obter_caminho_db(codigo_cc)) as conn:
            conn.execute("UPDATE lancamentos_financeiros SET status = ? WHERE id = ?", (novo_status, lancamento_id))
            conn.commit()


def excluir_lancamento(codigo_cc: str, lancamento_id: int):
    with TravaOneDrive(codigo_cc):
        with sqlite3.connect(obter_caminho_db(codigo_cc)) as conn:
            conn.execute("DELETE FROM lancamentos_financeiros WHERE id = ?", (lancamento_id,))
            conn.commit()


def calcular_resumo_financeiro(lancamentos: list[dict]) -> dict:
    ent = sum(x["valor"] for x in lancamentos if x["tipo"] == "Receita" and x["status"] == "Pago")
    sai = sum(x["valor"] for x in lancamentos if x["tipo"] == "Despesa" and x["status"] == "Pago")
    rec = sum(x["valor"] for x in lancamentos if x["tipo"] == "Receita" and x["status"] == "Pendente")
    pag = sum(x["valor"] for x in lancamentos if x["tipo"] == "Despesa" and x["status"] == "Pendente")
    return {"entradas": ent, "saidas": sai, "saldo": ent - sai, "pendentes_receber": rec, "pendentes_pagar": pag}


obter_resumo_financeiro = calcular_resumo_financeiro


def listar_orcamentos_aprovados(codigo_cc: str) -> list[dict]:
    inicializar_banco_cc(codigo_cc)
    with sqlite3.connect(obter_caminho_db(codigo_cc)) as conn:
        rows = conn.execute("SELECT id, numero, data_emissao, cliente_nome, valor_total, observacoes FROM orcamentos WHERE status = 'Aprovado' ORDER BY id DESC").fetchall()
    return [{"id": r[0], "numero": r[1], "data_emissao": r[2], "cliente_nome": r[3], "valor_total": float(r[4]), "observacoes": r[5] or ""} for r in rows]


def faturar_orcamento_aprovado(codigo_cc: str, orcamento_id: int, forma_pagamento: str, status_fin: str, usuario_nome: str):
    with TravaOneDrive(codigo_cc):
        inicializar_banco_cc(codigo_cc)
        with sqlite3.connect(obter_caminho_db(codigo_cc)) as conn:
            row = conn.execute("SELECT numero, cliente_nome, valor_total, observacoes FROM orcamentos WHERE id = ? AND status = 'Aprovado'", (orcamento_id,)).fetchone()
            if not row:
                raise ValueError("Orçamento não encontrado ou já faturado.")
            hoje_br = datetime.now().strftime("%d/%m/%Y")
            conn.execute("INSERT INTO lancamentos_financeiros (data_lancamento, data_iso, tipo, categoria, descricao, parceiro_nome, valor, forma_pagamento, status, observacoes, usuario_registro, orcamento_id) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                         (hoje_br, _iso(hoje_br), "Receita", "Orçamento / Serviços", f"Orçamento #{row[0]}", row[1], float(row[2]), forma_pagamento, status_fin, row[3] or "", usuario_nome, orcamento_id))
            conn.execute("UPDATE orcamentos SET status = 'Faturado' WHERE id = ?", (orcamento_id,))
            conn.commit()
