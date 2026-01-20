# 🤖 Assistente Virtual de Dados

Um assistente inteligente que responde perguntas de negócio em linguagem natural, consulta automaticamente bancos de dados e gera visualizações dinâmicas.

## 🚀 Funcionalidades

### 🔍 Inteligência & Automação
- ✅ **Descoberta automática de schema** - Analisa a estrutura do banco de dados dinamicamente
- ✅ **Geração de SQL com IA** - Converte perguntas em linguagem natural para queries SQL otimizadas
- ✅ **Auto-correção de erros** - Identifica e corrige falhas em queries automaticamente
- ✅ **Proteção de dados** - Bloqueia queries destrutivas (DROP, DELETE, UPDATE)
- ✅ **Transparência total** - Exibe o SQL gerado e o raciocínio da IA
- ✅ **Fallback inteligente** - Modo demo quando APIs não estão disponíveis

### 📊 Visualização & Interface
- ✅ **Visualizações inteligentes** - Seleciona automaticamente gráficos (barras, linhas, tabelas) baseado no contexto
- ✅ **Interface moderna** - Web app responsivo com Streamlit
- ✅ **Exemplos pré-definidos** - Perguntas de exemplo com um clique
- ✅ **Suporte multi-LLM** - OpenAI, Groq, Anthropic, Ollama ou modo demo

## 📋 Pré-requisitos

- Python 3.8+
- Chave da API OpenAI (opcional - funciona em modo demo)
- 1GB RAM mínimo
- Conexão com internet (para APIs externas)

## 🛠️ Instalação Rápida

### 1. Clone e Acesso
```bash
git clone <seu-repositorio>
cd projeto
```

### 2. Ambiente Virtual (Recomendado)
```bash
# Linux/Mac
python -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 3. Instalação de Dependências
```bash
pip install -r requirements.txt
```

### 4. Configuração
Crie/edite o arquivo `.env`:

```env
# Escolha o provedor: openai, groq, anthropic, ollama, demo
LLM_PROVIDER=demo

# APIs (só preencha a que vai usar)
OPENAI_API_KEY=sua_chave_openai_aqui
GROQ_API_KEY=sua_chave_groq_aqui
ANTHROPIC_API_KEY=sua_chave_anthropic_aqui

# Modelos (opcional)
OPENAI_MODEL=gpt-3.5-turbo
GROQ_MODEL=llama3-8b-8192
```

## ▶️ Execução

```bash
streamlit run app.py
```

**Acesse no navegador:** http://localhost:8501

## 💡 Exemplos de Perguntas

### 📈 Análise de Clientes
- "Liste os 5 estados com maior número de clientes"
- "Mostre a distribuição de clientes por faixa etária"
- "Qual o perfil dos clientes por profissão?"

### 📱 Campanhas & Engajamento
- "Quantos clientes interagiram com campanhas de WhatsApp em 2024?"
- "Qual canal de marketing tem maior taxa de resposta?"
- "Mostre o engajamento por tipo de campanha"

### ⚠️ Suporte & Reclamações
- "Qual a tendência de reclamações por canal no último ano?"
- "Qual o número de reclamações não resolvidas por canal?"
- "Mostre os tipos de contato mais frequentes"

### 🛒 Vendas & Compras
- "Quais categorias de produto tiveram mais compras?"
- "Qual o ticket médio por canal de venda?"
- "Mostre o crescimento mensal de vendas"

## 🏗️ Arquitetura

### Fluxo de Processamento
```
1. Entrada do Usuário → 2. Análise do Schema → 3. Geração de SQL → 
4. Execução & Correção → 5. Processamento de Dados → 
6. Geração de Visualização → 7. Apresentação
```

### Componentes Principais

1. **LLMFactory** - Gerencia múltiplos provedores de IA (OpenAI, Groq, etc.)
2. **SQLAgent** - Processa perguntas e gera queries SQL seguras
3. **Schema Discovery** - Analisa estrutura do banco automaticamente
4. **ChartGenerator** - Cria visualizações baseadas nos dados
5. **Streamlit Interface** - Interface web interativa

### Estrutura do Projeto

```
projeto/
├── agent/
│   ├── sql_agent.py          # Agente principal SQL
│   └── llm_factory.py        # Factory para múltiplos LLMs
├── visualization/
│   └── chart_generator.py    # Gerador de visualizações
├── data/
│   └── anexo_desafio_1.db     # Banco de dados SQLite
├── app.py                    # Interface Streamlit
├── requirements.txt          # Dependências
├── .env                      # Configurações
└── README.md                 # Este arquivo
```

## 🗃️ Estrutura do Banco de Dados

### Tabelas Disponíveis

- **clientes** - id, nome, email, idade, cidade, estado, profissao, genero
- **compras** - id, cliente_id, data_compra, valor, categoria, canal
- **suporte** - id, cliente_id, data_contato, tipo_contato, resolvido, canal
- **campanhas_marketing** - id, cliente_id, nome_campanha, data_envio, canal, interagiu

## 🔧 Recursos Avançados

### Segurança
- ✅ Validação de queries SQL (apenas SELECT)
- ✅ Sanitização de inputs
- ✅ Prevenção de SQL injection
- ✅ Logs de auditoria

### Performance
- ✅ Cache de schema
- ✅ Queries otimizadas
- ✅ Fallback para modo demo
- ✅ Tratamento de erros robusto

## 🚀 Melhorias Futuras

- [ ] Suporte a PostgreSQL, MySQL
- [ ] Cache de queries frequentes
- [ ] Exportação de relatórios (PDF, Excel)
- [ ] Dashboard de métricas em tempo real
- [ ] Integração com mais LLMs (Claude, Gemini)
- [ ] Suporte a queries mais complexas (CTEs, Window Functions)
- [ ] API REST para integração
- [ ] Autenticação e controle de acesso

## 🎯 Tecnologias Utilizadas

- **LangChain** - Framework para agentes de IA
- **OpenAI GPT-3.5** - Modelo de linguagem principal
- **Streamlit** - Interface web moderna
- **Plotly** - Visualizações interativas
- **Pandas** - Manipulação e análise de dados
- **SQLite** - Banco de dados embarcado
- **Python-dotenv** - Gerenciamento de configurações

## 📞 Suporte

Para dúvidas ou problemas:
1. Verifique os logs no terminal
2. Confirme se as dependências estão instaladas
3. Teste primeiro em modo demo (`LLM_PROVIDER=demo`)
4. Abra uma issue no GitHub