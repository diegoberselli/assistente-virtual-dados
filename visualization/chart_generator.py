import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

class ChartGenerator:
    def __init__(self):
        pass
    
    def generate_chart(self, df, question):
        """Decide automaticamente o tipo de visualização"""
        if df is None or df.empty:
            return None
        
        # Se tem apenas 1 linha, mostra tabela
        if len(df) == 1:
            return self._create_table(df)
        
        # Se pergunta contém "tendência" ou "tempo", gráfico de linha
        if any(word in question.lower() for word in ['tendência', 'tempo', 'mês', 'ano', 'data', 'trend']):
            return self._create_line_chart(df)
        
        # Se pergunta contém "top", "maior", "menor", gráfico de barras
        if any(word in question.lower() for word in ['top', 'maior', 'menor', 'ranking', 'most', 'least']):
            return self._create_bar_chart(df)
        
        # Default: tabela para listas, barras para comparações
        if len(df.columns) == 2 and df.dtypes.iloc[1] in ['int64', 'float64']:
            return self._create_bar_chart(df)
        
        return self._create_table(df)
    
    def _create_bar_chart(self, df):
        """Cria gráfico de barras"""
        if len(df.columns) < 2:
            return self._create_table(df)
        
        x_col = df.columns[0]
        y_col = df.columns[1]
        
        fig = px.bar(df, x=x_col, y=y_col, title=f"{y_col} por {x_col}")
        fig.update_layout(height=400)
        return fig
    
    def _create_line_chart(self, df):
        """Cria gráfico de linha"""
        if len(df.columns) < 2:
            return self._create_table(df)
        
        x_col = df.columns[0]
        y_col = df.columns[1]
        
        fig = px.line(df, x=x_col, y=y_col, title=f"Tendência: {y_col} ao longo do tempo")
        fig.update_layout(height=400)
        return fig
    
    def _create_table(self, df):
        """Retorna DataFrame para exibição como tabela"""
        return df