import streamlit as st
import os
from dotenv import load_dotenv
from agent.sql_agent import SQLAgent
from visualization.chart_generator import ChartGenerator
import plotly.graph_objects as go

load_dotenv()

# Configuração da página
st.set_page_config(
    page_title="Assistente Virtual de Dados",
    page_icon="🤖",
    layout="wide"
)

# Inicializar agentes
@st.cache_resource
def init_agents():
    db_path = "data/clientes_completo.db"
    sql_agent = SQLAgent(db_path)
    chart_generator = ChartGenerator()
    return sql_agent, chart_generator


sql_agent, chart_generator = init_agents()

# Inicializar session_state para a pergunta
if 'question' not in st.session_state:
    st.session_state.question = ""

# Título
st.title("🤖 Assistente Virtual de Dados")
st.markdown("Faça perguntas sobre seus dados em linguagem natural!")

# Sidebar com exemplos
st.sidebar.markdown("## 💡 Exemplos de perguntas:")
examples = [
    "Liste os 5 estados com maior número de clientes",
    "Quantos clientes interagiram com campanhas de WhatsApp em 2024?",
    "Qual a tendência de reclamações por canal no último ano?",
    "Quais categorias de produto tiveram mais compras?",
    "Qual o número de reclamações não resolvidas por canal?",
]

for example in examples:
    if st.sidebar.button(example, key=example):
        st.session_state.question = example
        st.rerun()

# Interface principal
question = st.text_input(
    "Faça sua pergunta:",
    placeholder="Ex: Liste os 5 estados com maior número de clientes que compraram via app em maio",
    value=st.session_state.question,
    key="question_input",
)

# Botão de análise
if st.button("Analisar", key="analyze_button"):
    if question:
        with st.spinner("Analisando..."):
            # Limpa a pergunta no session_state após análise
            st.session_state.question = ""

            # Executa query
            result = sql_agent.query(question)

            if result["error"]:
                st.error(f"Erro: {result['error']}")
            else:
                st.success("Análise concluída!")

                # Gera visualização
                chart = chart_generator.generate_chart(result["data"], question)

                if isinstance(chart, go.Figure):
                    st.plotly_chart(chart, use_container_width=True)
                else:
                    st.dataframe(result["data"], use_container_width=True)

                # Mostra transparência
                with st.expander("🔍 Como cheguei nessa resposta"):
                    st.code(result["query"], language="sql")
                    st.write(f"**Raciocínio:** {result['reasoning']}")
    else:
        st.warning("Por favor, digite uma pergunta primeiro!")

# Adiciona dicas úteis na sidebar
st.sidebar.markdown("---")
st.sidebar.markdown("### 💡 Dicas de uso:")
st.sidebar.markdown("""
- Seja específico nas perguntas
- Inclua períodos de tempo quando relevante
- Especifique categorias ou canais
- Use termos como "maior", "menor", "tendência"
""")

# Adiciona informações sobre o sistema
st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 Sobre o sistema:")
st.sidebar.markdown("""
- **Banco de dados**: SQLite
- **Visualizações**: Plotly
- **IA**: SQL Agent + Chart Generator
- **Dados**: Clientes, compras, reclamações
""")
