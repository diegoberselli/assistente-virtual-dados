import sqlite3
import pandas as pd
from .llm_factory import LLMFactory
import os
from dotenv import load_dotenv

load_dotenv()


class SQLAgent:
    def __init__(self, db_path):
        self.db_path = db_path
        self.provider = os.getenv("LLM_PROVIDER", "demo").lower()
        self.llm = LLMFactory.create_llm()
        
        # Se LLM falhar, força modo demo
        if self.llm is None and self.provider != "demo":
            print(f"Falha ao criar LLM {self.provider}, usando modo demo")
            self.provider = "demo"
            
        self.schema = self._get_schema()

    def _get_schema(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        schema_info = {}
        for (table_name,) in tables:
            # Obtém colunas com tipos
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            
            # Formato: coluna (tipo)
            column_details = [f"{col[1]} ({col[2]})" for col in columns]
            
            # Obtém exemplos de dados (3 linhas)
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 3;")
            sample_rows = cursor.fetchall()
            column_names = [col[1] for col in columns]
            
            schema_info[table_name] = {
                "columns": column_details,
                "sample": [
                    dict(zip(column_names, row)) 
                    for row in sample_rows
                ] if sample_rows else []
            }
        
        conn.close()
        return schema_info

    def _is_safe_query(self, query):
        """Valida se a query é segura (apenas SELECT)"""
        query_upper = query.upper().strip()

        dangerous_commands = [
            "DROP",
            "DELETE",
            "UPDATE",
            "INSERT",
            "ALTER",
            "CREATE",
            "TRUNCATE",
            "REPLACE",
            "MERGE",
            "EXEC",
            "EXECUTE",
        ]

        for cmd in dangerous_commands:
            if cmd in query_upper:
                return False

        if not query_upper.startswith("SELECT"):
            return False

        return True

    def _execute_sql(self, query):
        if not self._is_safe_query(query):
            return None, "ERRO DE SEGURANÇA: Apenas consultas SELECT são permitidas"

        try:
            conn = sqlite3.connect(self.db_path)
            df = pd.read_sql_query(query, conn)
            conn.close()
            return df, None
        except Exception as e:
            return None, str(e)

    def _demo_query(self, question):
        """Queries pré-definidas baseadas no schema real"""
        # Primeiro, vamos descobrir quais tabelas realmente existem
        available_tables = list(self.schema.keys())
        
        # Queries genéricas que funcionam com qualquer schema
        question_lower = question.lower()
        
        # Tenta encontrar tabela relevante
        for table in available_tables:
            if table.lower() in question_lower:
                return f"SELECT * FROM {table} LIMIT 10"
        
        # Queries baseadas em palavras-chave
        if "estado" in question_lower or "região" in question_lower:
            # Procura por coluna 'estado' em qualquer tabela
            for table, info in self.schema.items():
                columns = [col.split('(')[0].strip() for col in info["columns"]]
                if "estado" in columns:
                    return f"SELECT estado, COUNT(*) as total FROM {table} GROUP BY estado ORDER BY total DESC LIMIT 10"
        
        if "canal" in question_lower or "campanha" in question_lower:
            for table, info in self.schema.items():
                columns = [col.split('(')[0].strip() for col in info["columns"]]
                if "canal" in columns:
                    return f"SELECT canal, COUNT(*) as total FROM {table} GROUP BY canal ORDER BY total DESC"
        
        if "categoria" in question_lower or "produto" in question_lower:
            for table, info in self.schema.items():
                columns = [col.split('(')[0].strip() for col in info["columns"]]
                if "categoria" in columns:
                    return f"SELECT categoria, COUNT(*) as total FROM {table} GROUP BY categoria ORDER BY total DESC LIMIT 10"
        
        # Fallback: primeira tabela disponível
        if available_tables:
            return f"SELECT * FROM {available_tables[0]} LIMIT 20"
        
        return "SELECT 1 as resultado"  # Último fallback

    def query(self, question):
        # Modo demo ou fallback quando LLM não funciona
        if self.provider == "demo" or self.llm is None:
            sql_query = self._demo_query(question)
            df, error = self._execute_sql(sql_query)
            return {
                "data": df,
                "query": sql_query,
                "error": error,
                "reasoning": f"Modo demo - Query: {sql_query}"
            }
        
        # Modo com LLM
        prompt = f"""You are a senior SQL engineer.

DATABASE SCHEMA:
{self._get_schema_str()}

QUESTION:
{question}

RULES:
- Generate ONLY SELECT queries
- Use only tables/columns from schema
- Return only SQL or NOT_POSSIBLE

SQL:"""

        try:
            response = LLMFactory.call_llm(self.llm, prompt)
            sql_query = response.strip()

            if sql_query.startswith("```sql"):
                sql_query = sql_query.replace("```sql", "").replace("```", "").strip()

            if sql_query == "NOT_POSSIBLE":
                return {
                    "data": None,
                    "query": sql_query,
                    "error": "Não foi possível responder essa pergunta",
                    "reasoning": "Query não pôde ser gerada"
                }

            if not self._is_safe_query(sql_query):
                return {
                    "data": None,
                    "query": sql_query,
                    "error": "ERRO DE SEGURANÇA: Apenas consultas SELECT são permitidas",
                    "reasoning": "Query bloqueada por segurança"
                }

            df, error = self._execute_sql(sql_query)

            if error and "SEGURANÇA" not in str(error):
                correction_prompt = f"""Fix this SQL query:
QUERY: {sql_query}
ERROR: {error}
SCHEMA: {self._get_schema_str()}

Return corrected SELECT query:"""
                
                corrected_response = LLMFactory.call_llm(self.llm, correction_prompt)
                sql_query = corrected_response.strip()

                if sql_query.startswith("```sql"):
                    sql_query = sql_query.replace("```sql", "").replace("```", "").strip()

                if self._is_safe_query(sql_query):
                    df, error = self._execute_sql(sql_query)

            return {
                "data": df,
                "query": sql_query,
                "error": error,
                "reasoning": f"Query executada via {self.provider}: {sql_query}"
            }
            
        except Exception as e:
            # Se LLM falhar, usa modo demo como fallback
            print(f"LLM falhou, usando modo demo: {e}")
            sql_query = self._demo_query(question)
            df, error = self._execute_sql(sql_query)
            return {
                "data": df,
                "query": sql_query,
                "error": error,
                "reasoning": f"Fallback para modo demo - Query: {sql_query}"
            }
    
    def _get_schema_str(self):
        """Formata schema para o prompt do LLM"""
        schema_str = ""
        for table, info in self.schema.items():
            schema_str += f"\n{table}:\n"
            schema_str += "  Colunas: " + ", ".join(info["columns"]) + "\n"
            
            if info["sample"]:
                schema_str += "  Exemplo de dados:\n"
                for i, row in enumerate(info["sample"][:2], 1):
                    schema_str += f"    Linha {i}: {row}\n"
        
        return schema_str
