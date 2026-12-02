# MEMÓRIA DO PROJETO - SISTEMA DE GESTÃO INTEGRADA

## 1. Regras Obrigatórias de Fluxo e Entrega
- **NUNCA escrever blocos de código `.py` diretamente nas mensagens do chat.**
- **Sempre gerar os arquivos prontos para download** (`.py` ou `.md`), acompanhados apenas de um resumo curto em tópicos do que foi criado ou alterado.
- **Limite de tamanho e envio:** Gerar **1 arquivo por envio** mantendo cada módulo enxuto (máximo ~140 linhas por arquivo, dividindo em submódulos quando necessário) para evitar falhas na geração dos links de download.
- **Idioma:** Todo o código, variáveis, tabelas, mensagens e documentação em **Português (Brasil)** usando padrão `snake_case`.
- **Sincronização de Contexto:** O usuário roda `empacotar_contexto.py` na raiz do projeto para gerar `contexto_projeto.txt` e o anexa ao iniciar uma sessão.

---

## 2. Arquitetura e Identidade Visual
- **Stack:** Python 3.12 + `customtkinter` (Light Mode) + `reportlab` + `sqlite3`.
- **Centros de Custo (Bancos Independentes no OneDrive):**
  - `CC_01`: **SP Lasercut** (`dados_sp_lasercut.db` / `trava_sp_lasercut.lock`) — Cor `#1D4ED8` / `#2563EB`
  - `CC_02`: **Movile** (`dados_movile.db` / `trava_movile.lock`) — Cor `#0F766E` / `#0D9488`
- **Concorrência:** Toda escrita (`INSERT`, `UPDATE`, `DELETE`) nos bancos dos centros de custo deve usar `with TravaOneDrive(codigo_cc):`.
- **Paleta:** Sidebar `#0F172A` (hover `#1E293B`), Fundo `#F8FAFC`, Cartões `#FFFFFF` (borda `#E2E8F0`), Texto `#0F172A` / `#475569`.

---

## 3. Estado Atual dos Arquivos
- [x] `config.py` — Configurações, caminhos OneDrive e `CENTROS_CUSTO`.
- [x] `lock_manager.py` — `TravaOneDrive(codigo_cc)` e `ErroConcorrenciaOneDrive`.
- [x] `auth_db.py` — `TravaUsuarios`, `cadastrar_usuario`, `autenticar_usuario` (retorna `{"id", "nome_completo", "usuario"}`).
- [x] `tela_login.py` — Split-screen de login, cadastro, pasta compartilhada e seleção de CC.
- [x] `main.py` — `AppGestao(ctk.CTk)` alternando `TelaLoginFrame` e `TelaPrincipalFrame`.
- [x] `empacotar_contexto.py` — Gera `contexto_projeto.txt` com todos os `.py` e `.md` do projeto.
- [x] `componentes_ui.py` — `EntradaMoeda` (estilo Excel `R$ 0,00`), `EntradaData` (com botão `📅` e `SeletorCalendarioPopup`) e `EntradaCpfCnpj` (pontuação + validação de dígitos).
- [x] `gerador_pdf.py` — `gerar_relatorio_financeiro_pdf(...)` via ReportLab adaptado às cores do CC.
- [x] `mod_adm_parceiros.py` — `AbaParceirosFrame` (CRUD de Clientes e Fornecedores com `EntradaCpfCnpj`).
- [x] `tela_principal.py` — Sidebar + Header + carregamento de `ModuloAdministrativoFrame(container, usuario, codigo_cc)`.

---

## 4. Regras de Negócio Definidas (Integração Etapas 1 e 2)
- **Módulo Orçamentos:** Novo orçamento é salvo com status `"Aguardando Aprovação"`. Um botão na tela permite alterar o status para `"Aprovado"` (ou `"Recusado"`).
- **Módulo Administrativo (Contas a Receber):** Possui botão **`Importar Orçamento Aprovado`** que lista apenas orçamentos com status `"Aprovado"` ainda não convertidos. Ao selecionar um orçamento, gera o lançamento em Contas a Receber (vinculado ao `orcamento_id`) e muda o status do orçamento para `"Faturado"` para evitar duplicidade.

---

## 5. Backlog Imediato (Próximo Chat)
1. **Gerar `database.py` (enxuto, < 140 linhas):** Tabelas `parceiros`, `lancamentos_financeiros` (com `orcamento_id`), `orcamentos` e `orcamento_itens`, além das funções de CRUD e conversão de orçamento aprovado em receita.
2. **Gerar `mod_adm_modal.py` (enxuto, < 140 linhas):** Modal de lançamento financeiro (`EntradaData`, `EntradaMoeda`) e modal de importação de orçamentos aprovados.
3. **Gerar `mod_administrativo.py` (enxuto, < 140 linhas):** Cards de resumo, filtros, listagem de lançamentos, ações rápidas e abas integrando `AbaParceirosFrame` e `gerador_pdf.py`.
4. **Etapa 2 (`mod_orcamentos.py` + PDF de orçamento)** e **Etapa 3 (`mod_maquinas.py` + PDF técnico)**.
