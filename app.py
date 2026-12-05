import streamlit as st
from datetime import date
from uuid import uuid4
from fpdf import FPDF

# ================= CONFIGURAÇÕES =================

st.set_page_config(
    page_title="Devoluções V2",
    page_icon="📦",
    layout="wide"
)

TIPOS = ["PCT", "CARD"]

ENTREGADORES = [
    "Honorio/Gabriel - Parque Mambucaba",
    "Outro"
]

MOTIVOS = [
    "Recusado",
    "Danificado",
    "Endereço incompleto",
    "Fora de rota",
    "Desconhecido",
    "Destinatário ausente",
    "Mudou-se",
    "Outro"
]

# ================= INTERFACE =================

st.markdown("""
<style>
    .block-container {
        max-width: 1100px;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    div.stButton > button {
        width: 100%;
        min-height: 44px;
        border-radius: 10px;
        font-weight: 600;
    }

    div[data-testid="stMetric"] {
        background: rgba(128,128,128,0.08);
        padding: 15px;
        border-radius: 12px;
        border: 1px solid rgba(128,128,128,0.15);
    }

    div[data-testid="stDownloadButton"] > button {
        width: 100%;
        min-height: 48px;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# ================= ESTADO TEMPORÁRIO =================

if "itens" not in st.session_state:
    st.session_state.itens = []

if "motivos" not in st.session_state:
    st.session_state.motivos = MOTIVOS.copy()

if "form_id" not in st.session_state:
    st.session_state.form_id = 0

if "confirmar_limpeza" not in st.session_state:
    st.session_state.confirmar_limpeza = False

# ================= FUNÇÕES =================

def texto_pdf(texto):
    return str(texto).encode(
        "latin-1", "replace"
    ).decode("latin-1")


def gerar_pdf(itens, entregador, data_relatorio):

    pdf = FPDF("P", "mm", "A4")
    pdf.set_auto_page_break(True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(
        0, 10,
        "RELATÓRIO DE DEVOLUÇÕES",
        align="C",
        new_x="LMARGIN",
        new_y="NEXT"
    )

    pdf.set_font("Helvetica", "", 10)

    pdf.multi_cell(
    0, 6,
    texto_pdf(f"Entregador: {entregador}"),
    align="C",
    new_x="LMARGIN",
    new_y="NEXT"
)

    pdf.cell(
        0, 6,
        f"Data: {data_relatorio.strftime('%d/%m/%Y')}",
        align="C",
        new_x="LMARGIN",
        new_y="NEXT"
    )

    total_pct = sum(i["tipo"] == "PCT" for i in itens)
    total_card = sum(i["tipo"] == "CARD" for i in itens)

    pdf.cell(
        0, 8,
        f"Total: {len(itens)} | PCT: {total_pct} | CARD: {total_card}",
        align="C",
        new_x="LMARGIN",
        new_y="NEXT"
    )

    pdf.ln(5)

    pdf.set_font("Helvetica", "", 8)

    with pdf.table(
        col_widths=(32, 15, 40, 63, 40),
        line_height=5,
        text_align="LEFT",
        padding=1.5,
        repeat_headings=1
    ) as tabela:

        cabecalho = tabela.row()

        for coluna in [
            "AWB", "TIPO", "CLIENTE",
            "ENDEREÇO", "MOTIVO"
        ]:
            cabecalho.cell(coluna)

        for item in itens:
            linha = tabela.row()

            for campo in [
                "awb", "tipo", "cliente",
                "endereco", "motivo"
            ]:
                linha.cell(
                    texto_pdf(item.get(campo, ""))
                )

    pdf.ln(15)

    if pdf.get_y() > 250:
        pdf.add_page()

    pdf.set_font("Helvetica", "", 10)

    pdf.cell(
        0, 8,
        "________________________________________",
        align="C",
        new_x="LMARGIN",
        new_y="NEXT"
    )

    pdf.cell(
        0, 6,
        "Assinatura do responsável",
        align="C"
    )

    return bytes(pdf.output())


# ================= CABEÇALHO =================

st.title("📦 Sistema de Devoluções")
st.caption("Controle operacional • Versão 2.0")

total = len(st.session_state.itens)

total_pct = sum(
    item["tipo"] == "PCT"
    for item in st.session_state.itens
)

total_card = sum(
    item["tipo"] == "CARD"
    for item in st.session_state.itens
)

m1, m2, m3 = st.columns(3)

m1.metric("Total", total)
m2.metric("📦 PCT", total_pct)
m3.metric("💳 CARD", total_card)

st.divider()

# ================= ABAS =================

tab1, tab2, tab3 = st.tabs([
    "➕ Cadastro",
    "📋 Encomendas",
    "⚙️ Configurações"
])

# ================= CADASTRO =================

with tab1:

    st.subheader("Dados da operação")

    c1, c2 = st.columns(2)

    with c1:
        data_relatorio = st.date_input(
            "Data",
            value=date.today(),
            format="DD/MM/YYYY"
        )

    with c2:
        entregador = st.selectbox(
            "Entregador / Rota",
            ENTREGADORES
        )

        if entregador == "Outro":
            entregador = st.text_input(
                "Informe o entregador"
            )

    st.divider()

    st.subheader("Nova devolução")

    fid = st.session_state.form_id

    tipo = st.radio(
        "Tipo de encomenda",
        TIPOS,
        horizontal=True,
        key=f"tipo_{fid}"
    )

    awb = st.text_input(
        "AWB *",
        placeholder="Digite o código de rastreio",
        key=f"awb_{fid}"
    )

    cliente = st.text_input(
        "Nome do cliente",
        placeholder="Nome do destinatário",
        key=f"cliente_{fid}"
    )

    endereco = st.text_area(
        "Endereço",
        placeholder="Rua, número, bairro e complemento",
        height=85,
        key=f"endereco_{fid}"
    )

    st.caption("Motivos rápidos")

    motivo_key = f"motivo_{fid}"

    if motivo_key not in st.session_state:
        st.session_state[motivo_key] = ""

    motivos_rapidos = [
        "Recusado",
        "Fora de rota",
        "Danificado",
        "Endereço incompleto",
        "Desconhecido"
    ]

    motivos_rapidos = [
        m for m in motivos_rapidos
        if m in st.session_state.motivos
    ]

    for inicio in range(0, len(motivos_rapidos), 2):

        colunas = st.columns(2)

        for coluna, motivo_rapido in zip(
            colunas,
            motivos_rapidos[inicio:inicio + 2]
        ):

            with coluna:
                if st.button(
                    motivo_rapido,
                    key=f"rapido_{motivo_rapido}"
                ):
                    st.session_state[motivo_key] = motivo_rapido

    opcoes = [""] + st.session_state.motivos

    if st.session_state[motivo_key] not in opcoes:
        st.session_state[motivo_key] = ""

    motivo = st.selectbox(
        "Motivo da devolução",
        opcoes,
        key=motivo_key,
        format_func=lambda x: x or "Selecione um motivo"
    )

    if motivo == "Outro":
        motivo = st.text_input(
            "Descreva o motivo",
            key=f"outro_{fid}"
        )

    st.divider()

    if st.button(
        "➕ Adicionar devolução",
        type="primary",
        use_container_width=True
    ):

        codigo = awb.strip().upper()

        duplicado = any(
            item["awb"].upper() == codigo
            for item in st.session_state.itens
        )

        if not codigo:
            st.error("Informe o AWB.")

        elif duplicado:
            st.error("Este AWB já está cadastrado.")

        else:

            st.session_state.itens.append({
                "id": str(uuid4()),
                "awb": codigo,
                "cliente": cliente.strip(),
                "endereco": endereco.strip(),
                "tipo": tipo,
                "motivo": motivo.strip()
            })

            st.session_state.form_id += 1
            st.session_state.aviso = "Devolução adicionada!"
            st.rerun()

    if "aviso" in st.session_state:
        st.success(st.session_state.pop("aviso"))


# ================= LISTAGEM =================

with tab2:

    st.subheader(f"Encomendas registradas ({total})")

    if not st.session_state.itens:

        st.info("Nenhuma devolução registrada.")

    else:

        pesquisa = st.text_input(
            "🔍 Pesquisar encomenda",
            placeholder="AWB, cliente ou endereço"
        )

        filtro = st.radio(
            "Filtrar tipo",
            ["Todos", "PCT", "CARD"],
            horizontal=True
        )

        for item in list(st.session_state.itens):

            if filtro != "Todos" and item["tipo"] != filtro:
                continue

            texto_busca = " ".join([
                item["awb"],
                item["cliente"],
                item["endereco"]
            ]).lower()

            if pesquisa.lower() not in texto_busca:
                continue

            uid = item["id"]

            icone = "💳" if item["tipo"] == "CARD" else "📦"

            with st.expander(
                f"{icone} {item['awb']} | {item['cliente'] or 'Sem nome'}"
            ):

                st.caption(
                    f"{item['tipo']} • "
                    f"{item['motivo'] or 'Sem motivo'}"
                )

                with st.form(f"editar_{uid}"):

                    novo_awb = st.text_input(
                        "AWB",
                        value=item["awb"]
                    )

                    novo_cliente = st.text_input(
                        "Cliente",
                        value=item["cliente"]
                    )

                    novo_endereco = st.text_area(
                        "Endereço",
                        value=item["endereco"]
                    )

                    novo_tipo = st.radio(
                        "Tipo",
                        TIPOS,
                        index=TIPOS.index(item["tipo"]),
                        horizontal=True
                    )

                    opcoes_edicao = list(dict.fromkeys(
                        [""] +
                        st.session_state.motivos +
                        [item["motivo"]]
                    ))

                    novo_motivo = st.selectbox(
                        "Motivo",
                        opcoes_edicao,
                        index=opcoes_edicao.index(
                            item["motivo"]
                        )
                    )

                    motivo_personalizado = st.text_input(
                        "Motivo personalizado (opcional)"
                    )

                    salvar = st.form_submit_button(
                        "💾 Salvar alterações",
                        use_container_width=True
                    )

                    if salvar:

                        codigo = novo_awb.strip().upper()

                        duplicado = any(
                            i["awb"].upper() == codigo
                            and i["id"] != uid
                            for i in st.session_state.itens
                        )

                        if not codigo:
                            st.error("Informe o AWB.")

                        elif duplicado:
                            st.error("AWB já cadastrado.")

                        else:

                            item.update({
                                "awb": codigo,
                                "cliente": novo_cliente.strip(),
                                "endereco": novo_endereco.strip(),
                                "tipo": novo_tipo,
                                "motivo": (
                                    motivo_personalizado.strip()
                                    or novo_motivo
                                )
                            })

                            st.rerun()

                if st.button(
                    "🗑️ Remover encomenda",
                    key=f"remover_{uid}"
                ):

                    st.session_state.itens = [
                        i for i in st.session_state.itens
                        if i["id"] != uid
                    ]

                    st.rerun()

        st.divider()

        st.subheader("📄 Relatório")

        try:

            pdf_bytes = gerar_pdf(
                st.session_state.itens,
                entregador,
                data_relatorio
            )

            st.download_button(
                "📥 Baixar relatório PDF",
                data=pdf_bytes,
                file_name=(
                    f"devolucoes_"
                    f"{data_relatorio.strftime('%d-%m')}.pdf"
                ),
                mime="application/pdf",
                type="primary",
                use_container_width=True
            )

        except Exception as erro:

            st.error(f"Erro ao gerar PDF: {erro}")

        st.caption(
            "O relatório inclui todas as encomendas, "
            "independentemente dos filtros."
        )

        st.divider()

        if st.button("🧹 Limpar operação"):
            st.session_state.confirmar_limpeza = True

        if st.session_state.confirmar_limpeza:

            st.warning(
                "Deseja excluir todas as encomendas?"
            )

            confirmar, cancelar = st.columns(2)

            with confirmar:

                if st.button("Confirmar exclusão"):

                    st.session_state.itens = []
                    st.session_state.confirmar_limpeza = False
                    st.rerun()

            with cancelar:

                if st.button("Cancelar"):

                    st.session_state.confirmar_limpeza = False
                    st.rerun()


# ================= CONFIGURAÇÕES =================

with tab3:

    st.subheader("Gerenciar motivos")

    with st.form("adicionar_motivo", clear_on_submit=True):

        novo = st.text_input(
            "Novo motivo",
            placeholder="Digite um motivo"
        )

        adicionar = st.form_submit_button(
            "➕ Adicionar motivo"
        )

        if adicionar:

            novo = novo.strip()

            if novo and novo not in st.session_state.motivos:

                st.session_state.motivos.append(novo)
                st.rerun()

    st.divider()

    for i, motivo in enumerate(st.session_state.motivos):

        c1, c2 = st.columns([5, 1])

        with c1:
            st.write(motivo)

        with c2:

            if st.button(
                "✕",
                key=f"excluir_motivo_{i}"
            ):

                st.session_state.motivos.remove(motivo)
                st.rerun()

    st.divider()

    if st.button("Restaurar motivos padrão"):

        st.session_state.motivos = MOTIVOS.copy()
        st.rerun()

    st.info(
        "Os dados são temporários. "
        "Não existe banco de dados ou armazenamento permanente."
    )

# ================= RODAPÉ =================

st.divider()

st.caption(
    "Sistema de Devoluções V2.0 | Ambiente de testes"
)

