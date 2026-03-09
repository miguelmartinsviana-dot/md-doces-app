import streamlit as st
from datetime import datetime
import sqlite3
import pandas as pd

# CONFIGURAÇÃO DA PÁGINA
st.set_page_config(
    page_title="MD DOCES & IGUARIAS",
    page_icon="🍯",
    layout="wide"
)

st.title("🍯 MD DOCES & IGUARIAS")

# CONEXÃO COM BANCO
conn = sqlite3.connect("md_doces.db", check_same_thread=False)
cursor = conn.cursor()

# TABELAS
cursor.execute("""
CREATE TABLE IF NOT EXISTS produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT,
    custo REAL,
    preco REAL,
    estoque INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS vendas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    data TEXT,
    produto TEXT,
    quantidade INTEGER,
    lucro REAL
)
""")

conn.commit()

# MENU SUPERIOR
menu = st.radio(
    "Menu",
    ["🏠 Dashboard", "📦 Produtos", "💰 Vendas", "📊 Relatórios"],
    horizontal=True
)

# ================= DASHBOARD =================

if menu == "🏠 Dashboard":

    st.header("📊 Painel Geral")

    cursor.execute("SELECT SUM(lucro) FROM vendas")
    total_vendas = cursor.fetchone()[0]

    if total_vendas is None:
        total_vendas = 0

    cursor.execute("SELECT SUM(quantidade) FROM vendas")
    total_produtos = cursor.fetchone()[0]

    if total_produtos is None:
        total_produtos = 0

    col1, col2 = st.columns(2)

    col1.metric("💰 Lucro Total", f"R$ {total_vendas:.2f}")
    col2.metric("📦 Produtos Vendidos", total_produtos)

    st.divider()

    # ESTOQUE BAIXO
    st.subheader("⚠️ Estoque Baixo")

    cursor.execute(
        "SELECT nome, estoque FROM produtos WHERE estoque <= 5"
    )

    estoque_baixo = cursor.fetchall()

    if len(estoque_baixo) == 0:
        st.success("Nenhum produto com estoque baixo")
    else:
        for p in estoque_baixo:
            st.warning(f"{p[0]} | Estoque: {p[1]}")

# ================= PRODUTOS =================

if menu == "📦 Produtos":

    st.header("📦 Cadastro de Produtos")

    nome = st.text_input("Nome do produto")

    custo = st.number_input(
        "Custo",
        min_value=0.0,
        format="%.2f"
    )

    preco = st.number_input(
        "Preço de venda",
        min_value=0.0,
        format="%.2f"
    )

    estoque = st.number_input(
        "Estoque inicial",
        min_value=0,
        step=1
    )

    if st.button("Cadastrar Produto"):

        cursor.execute(
            "INSERT INTO produtos (nome, custo, preco, estoque) VALUES (?, ?, ?, ?)",
            (nome, custo, preco, estoque)
        )

        conn.commit()

        st.success("Produto cadastrado!")

    st.divider()

    st.subheader("📋 Lista de Produtos")

    cursor.execute(
        "SELECT id, nome, estoque, preco FROM produtos"
    )

    produtos = cursor.fetchall()

    for p in produtos:

        st.write(
            f"📦 {p[1]} | Estoque: {p[2]} | Preço: R$ {p[3]:.2f}"
        )

# ================= VENDAS =================

if menu == "💰 Vendas":

    st.header("💰 Registrar Venda")

    cursor.execute(
        "SELECT id, nome, custo, preco, estoque FROM produtos"
    )

    produtos = cursor.fetchall()

    if len(produtos) == 0:

        st.warning("Cadastre um produto primeiro.")

    else:

        nomes = [p[1] for p in produtos]

        produto_nome = st.selectbox(
            "Produto",
            nomes
        )

        quantidade = st.number_input(
            "Quantidade",
            min_value=1,
            step=1
        )

        if st.button("Registrar Venda"):

            for p in produtos:

                if p[1] == produto_nome:

                    id_produto = p[0]
                    custo = p[2]
                    preco = p[3]
                    estoque = p[4]

                    if estoque >= quantidade:

                        lucro_unitario = preco - custo
                        lucro_total = lucro_unitario * quantidade

                        novo_estoque = estoque - quantidade

                        cursor.execute(
                            "UPDATE produtos SET estoque=? WHERE id=?",
                            (novo_estoque, id_produto)
                        )

                        cursor.execute(
                            "INSERT INTO vendas (data, produto, quantidade, lucro) VALUES (?, ?, ?, ?)",
                            (
                                datetime.now().strftime("%Y-%m-%d %H:%M"),
                                produto_nome,
                                quantidade,
                                lucro_total
                            )
                        )

                        conn.commit()

                        st.success("Venda registrada!")

                    else:

                        st.error("Estoque insuficiente!")

# ================= RELATÓRIOS =================

if menu == "📊 Relatórios":

    st.header("📊 Relatório de Vendas")

    df = pd.read_sql_query(
        "SELECT data, produto, quantidade, lucro FROM vendas",
        conn
    )

    if len(df) == 0:

        st.info("Nenhuma venda registrada.")

    else:

        st.dataframe(df)

        st.subheader("📈 Lucro por Produto")

        lucro_produto = df.groupby("produto")["lucro"].sum()

        st.bar_chart(lucro_produto)