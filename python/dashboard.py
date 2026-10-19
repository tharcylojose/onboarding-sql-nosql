"""
Dashboard interativo (Streamlit) para visualizar os dados de onboarding.
Junta SQL + NoSQL (via integracao.py) e mostra tabelas e gráficos.

Para rodar:
    streamlit run dashboard.py
"""
import pandas as pd
import streamlit as st

from integracao import montar_visao_completa

st.set_page_config(page_title="Dashboard de Onboarding", layout="wide")

st.title("📋 Dashboard de Onboarding")
st.caption("Dados combinados de PostgreSQL (estrutura) + MongoDB (checklist)")


@st.cache_data(ttl=10)
def carregar_dados():
    dados = montar_visao_completa()
    linhas = []
    for func in dados:
        onboarding = func.get("onboarding") or {}
        checklist = onboarding.get("checklist", [])
        total = len(checklist)
        concluidos = sum(1 for item in checklist if item["concluido"])
        percentual = round((concluidos / total) * 100, 1) if total else 0

        linhas.append({
            "ID": func["id"],
            "Nome": func["nome"],
            "Departamento": func["departamento"],
            "Cargo": func["cargo"],
            "Status": func["status"],
            "Data de admissão": func["data_admissao"],
            "Checklist concluído (%)": percentual,
            "Feedback do gestor": onboarding.get("feedback_gestor") or "—",
        })
    return pd.DataFrame(linhas)


df = carregar_dados()

col1, col2, col3 = st.columns(3)
col1.metric("Total de funcionários", len(df))
col2.metric("Ativos", int((df["Status"] == "ativo").sum()))
col3.metric("Em onboarding", int((df["Status"] == "em_onboarding").sum()))

st.divider()

col_esq, col_dir = st.columns([2, 1])

with col_esq:
    st.subheader("Progresso do checklist por funcionário")
    st.bar_chart(df.set_index("Nome")["Checklist concluído (%)"])

with col_dir:
    st.subheader("Distribuição por status")
    status_counts = df["Status"].value_counts()
    st.bar_chart(status_counts)

st.divider()

st.subheader("📌 Onboarding atrasado (checklist incompleto)")
atrasados = df[(df["Status"] != "ativo") & (df["Checklist concluído (%)"] < 100)]
if atrasados.empty:
    st.success("Nenhum funcionário com onboarding pendente. 🎉")
else:
    st.dataframe(atrasados, use_container_width=True, hide_index=True)

st.divider()

st.subheader("Todos os funcionários")
filtro_departamento = st.multiselect(
    "Filtrar por departamento",
    options=df["Departamento"].unique(),
    default=list(df["Departamento"].unique()),
)
df_filtrado = df[df["Departamento"].isin(filtro_departamento)]
st.dataframe(df_filtrado, use_container_width=True, hide_index=True)

if st.button("🔄 Atualizar dados"):
    st.cache_data.clear()
    st.rerun()
