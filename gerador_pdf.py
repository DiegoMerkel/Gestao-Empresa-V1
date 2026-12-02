import os
from datetime import datetime
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER

from config import CENTROS_CUSTO, PASTA_RELATORIOS_TEMP


def _formatar_moeda(valor: float) -> str:
    texto = f"{abs(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    sinal = "- " if valor < 0 else ""
    return f"{sinal}R$ {texto}"


def _abrir_arquivo(caminho: str):
    try:
        if os.name == "nt":
            os.startfile(caminho)
    except Exception:
        pass


def gerar_relatorio_administrativo_pdf(
    codigo_cc: str,
    usuario_nome: str,
    lancamentos: list,
    resumo: dict,
    filtros: dict | None = None,
    abrir_automaticamente: bool = True,
) -> str:
    os.makedirs(PASTA_RELATORIOS_TEMP, exist_ok=True)

    info_cc = CENTROS_CUSTO.get(codigo_cc, {"nome": codigo_cc})
    nome_cc = info_cc["nome"]

    if codigo_cc == "CC_01":
        cor_primaria = colors.HexColor("#1D4ED8")
        cor_suave = colors.HexColor("#EFF6FF")
    else:
        cor_primaria = colors.HexColor("#0F766E")
        cor_suave = colors.HexColor("#F0FDFA")

    cor_escura = colors.HexColor("#0F172A")
    cor_texto = colors.HexColor("#334155")
    cor_borda = colors.HexColor("#CBD5E1")
    cor_zebra = colors.HexColor("#F8FAFC")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nome_arquivo = f"Relatorio_Administrativo_{codigo_cc}_{timestamp}.pdf"
    caminho_pdf = os.path.join(PASTA_RELATORIOS_TEMP, nome_arquivo)

    doc = SimpleDocTemplate(
        caminho_pdf,
        pagesize=landscape(A4),
        leftMargin=14 * mm,
        rightMargin=14 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
        title=f"Relatório Administrativo - {nome_cc}",
    )

    estilos = getSampleStyleSheet()
    estilo_titulo = ParagraphStyle(
        "TituloRelatorio",
        parent=estilos["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=15,
        textColor=colors.white,
        alignment=TA_LEFT,
        spaceAfter=2,
    )
    estilo_subtitulo = ParagraphStyle(
        "SubtituloRelatorio",
        parent=estilos["Normal"],
        fontName="Helvetica",
        fontSize=9,
        textColor=colors.HexColor("#E2E8F0"),
        alignment=TA_LEFT,
    )
    estilo_secao = ParagraphStyle(
        "SecaoRelatorio",
        parent=estilos["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=10,
        textColor=cor_escura,
        spaceBefore=6,
        spaceAfter=4,
    )
    estilo_celula = ParagraphStyle(
        "CelulaTabela",
        parent=estilos["Normal"],
        fontName="Helvetica",
        fontSize=8,
        leading=10,
        textColor=cor_texto,
    )
    estilo_celula_dir = ParagraphStyle(
        "CelulaTabelaDir",
        parent=estilo_celula,
        alignment=TA_RIGHT,
    )
    estilo_celula_centro = ParagraphStyle(
        "CelulaTabelaCentro",
        parent=estilo_celula,
        alignment=TA_CENTER,
    )
    estilo_cabecalho_tab = ParagraphStyle(
        "CabecalhoTabela",
        parent=estilos["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8,
        textColor=colors.white,
        alignment=TA_LEFT,
    )
    estilo_cabecalho_dir = ParagraphStyle(
        "CabecalhoTabelaDir",
        parent=estilo_cabecalho_tab,
        alignment=TA_RIGHT,
    )
    estilo_cabecalho_centro = ParagraphStyle(
        "CabecalhoTabelaCentro",
        parent=estilo_cabecalho_tab,
        alignment=TA_CENTER,
    )

    elementos = []

    data_emissao = datetime.now().strftime("%d/%m/%Y às %H:%M")
    cabecalho_data = [
        [
            Paragraph(f"RELATÓRIO FINANCEIRO E ADMINISTRATIVO — {nome_cc.upper()}", estilo_titulo),
            Paragraph(f"<b>Emissão:</b> {data_emissao}<br/><b>Operador:</b> {usuario_nome}", estilo_subtitulo),
        ],
        [
            Paragraph("Sistema de Gestão Integrada • Controle por Centro de Custo", estilo_subtitulo),
            "",
        ],
    ]
    tabela_cabecalho = Table(cabecalho_data, colWidths=[195 * mm, 74 * mm])
    tabela_cabecalho.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), cor_primaria),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, 0), 9),
                ("BOTTOMPADDING", (0, -1), (-1, -1), 9),
                ("SPAN", (1, 0), (1, 1)),
            ]
        )
    )
    elementos.append(tabela_cabecalho)
    elementos.append(Spacer(1, 5 * mm))

    if filtros:
        partes_filtro = []
        if filtros.get("data_inicio"):
            partes_filtro.append(f"De: {filtros['data_inicio']}")
        if filtros.get("data_fim"):
            partes_filtro.append(f"Até: {filtros['data_fim']}")
        if filtros.get("tipo") and filtros["tipo"] != "Todos":
            partes_filtro.append(f"Tipo: {filtros['tipo']}")
        if filtros.get("status") and filtros["status"] != "Todos":
            partes_filtro.append(f"Status: {filtros['status']}")
        if filtros.get("busca"):
            partes_filtro.append(f"Busca: '{filtros['busca']}'")

        texto_filtros = " | ".join(partes_filtro) if partes_filtro else "Sem filtros restritivos (todos os registros)"
        elementos.append(
            Paragraph(f"<b>Filtros aplicados:</b> {texto_filtros}", estilo_celula)
        )
        elementos.append(Spacer(1, 4 * mm))

    entradas = resumo.get("entradas", 0.0)
    saidas = resumo.get("saidas", 0.0)
    saldo = resumo.get("saldo", 0.0)
    pendentes = resumo.get("pendentes_receber", 0.0) - resumo.get("pendentes_pagar", 0.0)

    dados_resumo = [
        [
            Paragraph("<b>ENTRADAS (RECEITAS)</b>", estilo_celula_centro),
            Paragraph("<b>SAÍDAS (DESPESAS)</b>", estilo_celula_centro),
            Paragraph("<b>SALDO REALIZADO</b>", estilo_celula_centro),
            Paragraph("<b>SALDO PENDENTE</b>", estilo_celula_centro),
        ],
        [
            Paragraph(f"<font color='#15803D' size='11'><b>{_formatar_moeda(entradas)}</b></font>", estilo_celula_centro),
            Paragraph(f"<font color='#B91C1C' size='11'><b>{_formatar_moeda(saidas)}</b></font>", estilo_celula_centro),
            Paragraph(f"<font color='#0F172A' size='11'><b>{_formatar_moeda(saldo)}</b></font>", estilo_celula_centro),
            Paragraph(f"<font color='#B45309' size='11'><b>{_formatar_moeda(pendentes)}</b></font>", estilo_celula_centro),
        ],
    ]
    tabela_resumo = Table(dados_resumo, colWidths=[67.25 * mm] * 4)
    tabela_resumo.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), cor_suave),
                ("BACKGROUND", (0, 1), (-1, 1), colors.white),
                ("BOX", (0, 0), (-1, -1), 0.8, cor_borda),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, cor_borda),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elementos.append(tabela_resumo)
    elementos.append(Spacer(1, 5 * mm))

    elementos.append(
        Paragraph(f"Detalhamento dos Lançamentos ({len(lancamentos)} registros)", estilo_secao)
    )

    linhas_tabela = [
        [
            Paragraph("Data", estilo_cabecalho_centro),
            Paragraph("Tipo", estilo_cabecalho_centro),
            Paragraph("Categoria", estilo_cabecalho_tab),
            Paragraph("Descrição", estilo_cabecalho_tab),
            Paragraph("Cliente / Fornecedor", estilo_cabecalho_tab),
            Paragraph("Pagamento", estilo_cabecalho_centro),
            Paragraph("Status", estilo_cabecalho_centro),
            Paragraph("Valor", estilo_cabecalho_dir),
        ]
    ]

    if not lancamentos:
        linhas_tabela.append(
            [
                Paragraph("Nenhum lançamento encontrado para os filtros informados.", estilo_celula_centro),
                "", "", "", "", "", "", "",
            ]
        )
    else:
        for item in lancamentos:
            cor_valor = "#15803D" if item["tipo"] == "Receita" else "#B91C1C"
            linhas_tabela.append(
                [
                    Paragraph(item.get("data_lancamento", ""), estilo_celula_centro),
                    Paragraph(item.get("tipo", ""), estilo_celula_centro),
                    Paragraph(item.get("categoria", ""), estilo_celula),
                    Paragraph(item.get("descricao", ""), estilo_celula),
                    Paragraph(item.get("parceiro_nome") or "-", estilo_celula),
                    Paragraph(item.get("forma_pagamento") or "-", estilo_celula_centro),
                    Paragraph(item.get("status") or "-", estilo_celula_centro),
                    Paragraph(
                        f"<font color='{cor_valor}'><b>{_formatar_moeda(float(item.get('valor', 0)))}</b></font>",
                        estilo_celula_dir,
                    ),
                ]
            )

    larguras = [22 * mm, 20 * mm, 34 * mm, 64 * mm, 48 * mm, 26 * mm, 22 * mm, 33 * mm]
    tabela_dados = Table(linhas_tabela, colWidths=larguras, repeatRows=1)

    estilo_tab = [
        ("BACKGROUND", (0, 0), (-1, 0), cor_escura),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, cor_borda),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]

    if not lancamentos:
        estilo_tab.append(("SPAN", (0, 1), (-1, 1)))
    else:
        for idx in range(1, len(linhas_tabela)):
            if idx % 2 == 0:
                estilo_tab.append(("BACKGROUND", (0, idx), (-1, idx), cor_zebra))

    tabela_dados.setStyle(TableStyle(estilo_tab))
    elementos.append(tabela_dados)

    doc.build(elementos)

    if abrir_automaticamente:
        _abrir_arquivo(caminho_pdf)

    return caminho_pdf
