# Dashboard Principal - Sistema de Predição EAFIT
# Caminho: web_app/dashboard.py

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pickle
from datetime import datetime, timedelta
from pymongo import MongoClient
import json

# Configuração da página
st.set_page_config(
    page_title="EAFIT - Sistema de Predição",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS Customizado
st.markdown("""
<style>
    .main {
        padding: 0rem 1rem;
    }
    .stAlert {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .metric-card {
        background-color: #ffffff;
        border-radius: 10px;
        padding: 1.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 0.5rem 0;
    }
    .risk-very-high {
        background-color: #ff4444;
        color: white;
        padding: 0.5rem;
        border-radius: 5px;
    }
    .risk-high {
        background-color: #ff8800;
        color: white;
        padding: 0.5rem;
        border-radius: 5px;
    }
    .risk-medium {
        background-color: #ffbb33;
        color: black;
        padding: 0.5rem;
        border-radius: 5px;
    }
    .risk-low {
        background-color: #00C851;
        color: white;
        padding: 0.5rem;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# FUNÇÕES AUXILIARES
# ============================================================================

@st.cache_resource
def load_model():
    """Carrega modelo treinado"""
    try:
        with open('../models/saved_models/eafit_risk_prediction_model.pkl', 'rb') as f:
            return pickle.load(f)
    except:
        st.error("Modelo não encontrado. Execute o notebook de treinamento primeiro.")
        return None

@st.cache_resource
def connect_mongodb():
    """Conecta ao MongoDB"""
    try:
        client = MongoClient("mongodb://localhost:27017/")
        db = client["eafit_prediction_system"]
        return db
    except:
        st.warning("MongoDB não disponível. Usando dados de exemplo.")
        return None

@st.cache_data(ttl=300)  # Cache por 5 minutos
def load_data():
    """Carrega dados do sistema"""
    try:
        df = pd.read_csv('../data/features/eafit_features_engineered.csv')
        return df
    except:
        st.error("Dados não encontrados. Execute os notebooks de preparação primeiro.")
        return pd.DataFrame()

def get_risk_color(risk_level):
    """Retorna cor baseada no nível de risco"""
    colors = {
        'Muito Alto': '#ff4444',
        'Alto': '#ff8800',
        'Médio': '#ffbb33',
        'Baixo': '#00C851'
    }
    return colors.get(risk_level, '#666666')

def calculate_risk_metrics(df, model, feature_cols):
    """Calcula métricas de risco para o DataFrame"""
    X = df[feature_cols]
    probabilities = model.predict_proba(X)[:, 1]
    
    df['prob_aprovacao'] = probabilities
    df['nivel_risco'] = pd.cut(
        probabilities,
        bins=[0, 0.3, 0.5, 0.7, 1.0],
        labels=['Muito Alto', 'Alto', 'Médio', 'Baixo']
    )
    
    return df

# ============================================================================
# SIDEBAR - FILTROS E CONFIGURAÇÕES
# ============================================================================

st.sidebar.title("⚙️ Configurações")
st.sidebar.markdown("---")

# Seleção de período
st.sidebar.subheader("📅 Período")
periodo_options = ['2023-1', '2023-2', 'Todos']
selected_periodo = st.sidebar.selectbox("Selecione o período:", periodo_options)

# Seleção de grupo
st.sidebar.subheader("👥 Grupo")
grupo_options = ['Todos'] + list(range(1, 21))
selected_grupo = st.sidebar.selectbox("Selecione o grupo:", grupo_options)

# Filtro de risco
st.sidebar.subheader("⚠️ Nível de Risco")
risk_levels = st.sidebar.multiselect(
    "Filtrar por nível de risco:",
    ['Muito Alto', 'Alto', 'Médio', 'Baixo'],
    default=['Muito Alto', 'Alto']
)

# Threshold para alertas
st.sidebar.subheader("🎯 Configuração de Alertas")
alert_threshold = st.sidebar.slider(
    "Threshold de probabilidade para alertas:",
    0.1, 0.5, 0.3, 0.05
)

# Modo de visualização
st.sidebar.subheader("👁️ Modo de Visualização")
view_mode = st.sidebar.radio(
    "Selecione a visualização:",
    ["Dashboard Geral", "Análise Individual", "Comparativo", "Intervenções"]
)

# ============================================================================
# HEADER PRINCIPAL
# ============================================================================

# Título com logo
col1, col2 = st.columns([1, 10])
with col1:
    st.image("https://via.placeholder.com/80x80.png?text=EAFIT", width=80)
with col2:
    st.title("🎓 Sistema de Predição de Risco de Reprovação")
    st.markdown("**Universidad EAFIT** - Detecção Precoce e Acompanhamento Acadêmico")

st.markdown("---")

# ============================================================================
# CARREGAMENTO DE DADOS
# ============================================================================

# Carregar recursos
model = load_model()
db = connect_mongodb()
df = load_data()

if df.empty or model is None:
    st.error("❌ Erro ao carregar recursos necessários. Verifique a configuração.")
    st.stop()

# Aplicar filtros
if selected_periodo != 'Todos':
    df = df[df['Periodo'] == selected_periodo]

if selected_grupo != 'Todos':
    df = df[df['Grupo'] == selected_grupo]

# Calcular métricas de risco
feature_cols = [col for col in df.columns 
                if col not in ['Aprobo', 'Periodo', 'Grupo', 'source_period',
                              'Nombre_Programa_Academico', 'Horario', 'risk_category',
                              'tendencia_categoria'] and df[col].dtype != 'object']

df = calculate_risk_metrics(df, model, feature_cols)

# Filtrar por nível de risco
if risk_levels:
    df = df[df['nivel_risco'].isin(risk_levels)]

# ============================================================================
# MODO: DASHBOARD GERAL
# ============================================================================

if view_mode == "Dashboard Geral":
    
    # Métricas principais
    st.subheader("📊 Métricas Principais")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        total_students = len(df)
        st.metric("Total de Alunos", f"{total_students:,}")
    
    with col2:
        at_risk = len(df[df['prob_aprovacao'] < alert_threshold])
        risk_pct = (at_risk / total_students * 100) if total_students > 0 else 0
        st.metric("Em Risco", f"{at_risk}", f"{risk_pct:.1f}%")
    
    with col3:
        avg_prob = df['prob_aprovacao'].mean()
        st.metric("Prob. Média Aprovação", f"{avg_prob:.1%}")
    
    with col4:
        approval_rate = df['Aprobo'].mean() if 'Aprobo' in df.columns else 0
        st.metric("Taxa de Aprovação", f"{approval_rate:.1%}")
    
    with col5:
        critical = len(df[df['prob_aprovacao'] < 0.2])
        st.metric("Casos Críticos", f"{critical}", "⚠️")
    
    st.markdown("---")
    
    # Gráficos principais
    col1, col2 = st.columns(2)
    
    with col1:
        # Distribuição de Risco
        st.subheader("🎯 Distribuição de Risco")
        
        risk_counts = df['nivel_risco'].value_counts()
        fig_risk = go.Figure(data=[
            go.Bar(
                x=risk_counts.index,
                y=risk_counts.values,
                marker_color=[get_risk_color(x) for x in risk_counts.index],
                text=risk_counts.values,
                textposition='auto',
            )
        ])
        fig_risk.update_layout(
            xaxis_title="Nível de Risco",
            yaxis_title="Número de Alunos",
            showlegend=False,
            height=400
        )
        st.plotly_chart(fig_risk, use_container_width=True)
    
    with col2:
        # Probabilidade de Aprovação - Histograma
        st.subheader("📈 Distribuição de Probabilidades")
        
        fig_hist = px.histogram(
            df, 
            x='prob_aprovacao',
            nbins=30,
            title="",
            labels={'prob_aprovacao': 'Probabilidade de Aprovação', 'count': 'Frequência'},
            color_discrete_sequence=['#1f77b4']
        )
        fig_hist.add_vline(x=alert_threshold, line_dash="dash", line_color="red",
                          annotation_text=f"Threshold: {alert_threshold:.0%}")
        fig_hist.update_layout(height=400)
        st.plotly_chart(fig_hist, use_container_width=True)
    
    st.markdown("---")
    
    # Análise por Grupo
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("👥 Análise por Grupo")
        
        if 'Grupo' in df.columns:
            group_analysis = df.groupby('Grupo').agg({
                'prob_aprovacao': 'mean',
                'nivel_risco': lambda x: (x.isin(['Muito Alto', 'Alto'])).sum()
            }).round(3)
            
            group_analysis.columns = ['Prob. Média', 'Alunos em Risco']
            group_analysis = group_analysis.sort_values('Alunos em Risco', ascending=False).head(10)
            
            fig_groups = go.Figure()
            fig_groups.add_trace(go.Bar(
                x=group_analysis.index,
                y=group_analysis['Alunos em Risco'],
                name='Alunos em Risco',
                marker_color='#ff6b6b'
            ))
            fig_groups.update_layout(
                xaxis_title="Grupo",
                yaxis_title="Número de Alunos",
                height=350
            )
            st.plotly_chart(fig_groups, use_container_width=True)
    
    with col2:
        st.subheader("📚 Análise por Programa (STEM)")
        
        if 'STEM' in df.columns:
            stem_analysis = df.groupby('STEM').agg({
                'prob_aprovacao': 'mean',
                'nivel_risco': lambda x: (x.isin(['Muito Alto', 'Alto'])).mean()
            }).round(3)
            
            fig_stem = go.Figure(data=[
                go.Bar(name='Prob. Aprovação', x=['Não STEM', 'STEM'], 
                      y=stem_analysis['prob_aprovacao'],
                      marker_color='#4ecdc4'),
                go.Bar(name='Taxa de Risco', x=['Não STEM', 'STEM'], 
                      y=stem_analysis['nivel_risco'],
                      marker_color='#ff6b6b')
            ])
            fig_stem.update_layout(
                barmode='group',
                yaxis_title="Taxa",
                height=350
            )
            st.plotly_chart(fig_stem, use_container_width=True)
    
    st.markdown("---")
    
    # Tabela de Alunos em Risco
    st.subheader("🚨 Alunos com Maior Risco")
    
    # Preparar dados para tabela
    risk_students = df[df['prob_aprovacao'] < alert_threshold].sort_values('prob_aprovacao')
    
    if not risk_students.empty:
        display_cols = ['Periodo', 'Grupo', 'prob_aprovacao', 'nivel_risco', 
                        'media_ponderada', 'Parcial_1', 'Parcial_2']
        
        # Filtrar apenas colunas existentes
        display_cols = [col for col in display_cols if col in risk_students.columns]
        
        risk_table = risk_students[display_cols].head(20)
        risk_table['prob_aprovacao'] = risk_table['prob_aprovacao'].apply(lambda x: f"{x:.1%}")
        
        # Renomear colunas para display
        column_rename = {
            'prob_aprovacao': 'Prob. Aprovação',
            'nivel_risco': 'Risco',
            'media_ponderada': 'Média',
            'Parcial_1': 'P1',
            'Parcial_2': 'P2'
        }
        risk_table = risk_table.rename(columns=column_rename)
        
        st.dataframe(
            risk_table,
            use_container_width=True,
            hide_index=True
        )
        
        # Botão para exportar
        csv = risk_table.to_csv(index=False)
        st.download_button(
            label="📥 Baixar Lista de Risco",
            data=csv,
            file_name=f'alunos_risco_{datetime.now().strftime("%Y%m%d")}.csv',
            mime='text/csv'
        )
    else:
        st.info("Nenhum aluno em risco identificado com os filtros atuais.")

# ============================================================================
# MODO: ANÁLISE INDIVIDUAL
# ============================================================================

elif view_mode == "Análise Individual":
    
    st.subheader("🔍 Análise Individual de Aluno")
    
    # Seleção de aluno
    student_list = df.index.tolist()
    selected_student = st.selectbox(
        "Selecione um aluno:",
        student_list,
        format_func=lambda x: f"Aluno {x} - Grupo {df.loc[x, 'Grupo'] if 'Grupo' in df.columns else 'N/A'}"
    )
    
    if selected_student is not None:
        student_data = df.loc[selected_student]
        
        # Informações básicas
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("### 📋 Informações Básicas")
            st.write(f"**Período:** {student_data.get('Periodo', 'N/A')}")
            st.write(f"**Grupo:** {student_data.get('Grupo', 'N/A')}")
            st.write(f"**Gênero:** {student_data.get('Genero', 'N/A')}")
            st.write(f"**STEM:** {'Sim' if student_data.get('STEM', 0) == 1 else 'Não'}")
        
        with col2:
            st.markdown("### 🎯 Análise de Risco")
            prob = student_data['prob_aprovacao']
            risk_level = student_data['nivel_risco']
            
            # Gauge de probabilidade
            fig_gauge = go.Figure(go.Indicator(
                mode = "gauge+number+delta",
                value = prob * 100,
                title = {'text': "Probabilidade de Aprovação"},
                delta = {'reference': 50},
                gauge = {
                    'axis': {'range': [0, 100]},
                    'bar': {'color': get_risk_color(risk_level)},
                    'steps': [
                        {'range': [0, 30], 'color': "lightgray"},
                        {'range': [30, 70], 'color': "gray"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': alert_threshold * 100
                    }
                }
            ))
            fig_gauge.update_layout(height=250)
            st.plotly_chart(fig_gauge, use_container_width=True)
        
        with col3:
            st.markdown("### 📊 Métricas Principais")
            if 'media_ponderada' in student_data:
                st.metric("Média Ponderada", f"{student_data['media_ponderada']:.2f}")
            if 'Calificación_Oficial' in student_data:
                st.metric("Nota Final", f"{student_data['Calificación_Oficial']:.2f}")
            if 'taxa_participacao_quizzes' in student_data:
                st.metric("Participação Quizzes", f"{student_data['taxa_participacao_quizzes']:.0%}")
        
        st.markdown("---")
        
        # Evolução de notas
        st.subheader("📈 Evolução do Desempenho")
        
        # Coletar notas de avaliações
        evaluations = []
        
        # Quizzes
        for i in range(1, 9):
            if f'Quiz{i}' in student_data:
                evaluations.append({
                    'Avaliação': f'Quiz {i}',
                    'Nota': student_data[f'Quiz{i}'],
                    'Tipo': 'Quiz',
                    'Semana': min(i * 2, 15)
                })
        
        # Parciais
        if 'Parcial_1' in student_data:
            evaluations.append({
                'Avaliação': 'Parcial 1',
                'Nota': student_data['Parcial_1'],
                'Tipo': 'Parcial',
                'Semana': 8
            })
        if 'Parcial_2' in student_data:
            evaluations.append({
                'Avaliação': 'Parcial 2',
                'Nota': student_data['Parcial_2'],
                'Tipo': 'Parcial',
                'Semana': 12
            })
        
        # Projetos
        if 'Proyecto_Parte1' in student_data:
            evaluations.append({
                'Avaliação': 'Projeto 1',
                'Nota': student_data['Proyecto_Parte1'],
                'Tipo': 'Projeto',
                'Semana': 10
            })
        if 'Proyecto_Parte2' in student_data:
            evaluations.append({
                'Avaliação': 'Projeto 2',
                'Nota': student_data['Proyecto_Parte2'],
                'Tipo': 'Projeto',
                'Semana': 14
            })
        
        if evaluations:
            eval_df = pd.DataFrame(evaluations)
            eval_df = eval_df.sort_values('Semana')
            
            fig_evolution = px.line(
                eval_df, 
                x='Semana', 
                y='Nota',
                color='Tipo',
                markers=True,
                title="",
                labels={'Nota': 'Nota', 'Semana': 'Semana do Curso'}
            )
            fig_evolution.add_hline(y=3.0, line_dash="dash", line_color="green",
                                   annotation_text="Nota Mínima para Aprovação")
            fig_evolution.update_layout(height=400)
            st.plotly_chart(fig_evolution, use_container_width=True)
        
        st.markdown("---")
        
        # Recomendações
        st.subheader("💡 Recomendações Personalizadas")
        
        recommendations = []
        
        if prob < 0.3:
            recommendations.append("🚨 **ATENÇÃO URGENTE**: Aluno em risco crítico de reprovação")
            recommendations.append("📚 Recomendar sessões de tutoria individual imediatamente")
            recommendations.append("📝 Revisar conteúdos fundamentais dos primeiros parciais")
        elif prob < 0.5:
            recommendations.append("⚠️ **ALERTA**: Aluno em risco alto de reprovação")
            recommendations.append("👥 Incluir em grupos de estudo monitorados")
            recommendations.append("📊 Acompanhar semanalmente o progresso")
        elif prob < 0.7:
            recommendations.append("📌 **ATENÇÃO**: Aluno em risco médio")
            recommendations.append("💪 Incentivar maior participação em atividades")
            recommendations.append("🎯 Focar em pontos fracos identificados")
        else:
            recommendations.append("✅ **BOM DESEMPENHO**: Aluno com boa probabilidade de aprovação")
            recommendations.append("🌟 Manter o acompanhamento regular")
            recommendations.append("🚀 Incentivar a manter o bom desempenho")
        
        # Recomendações específicas baseadas em patterns
        if 'tendencia_quizzes' in student_data and student_data['tendencia_quizzes'] < -0.1:
            recommendations.append("📉 Tendência negativa detectada - investigar causas")
        
        if 'taxa_participacao_quizzes' in student_data and student_data['taxa_participacao_quizzes'] < 0.6:
            recommendations.append("❌ Baixa participação em quizzes - verificar engajamento")
        
        for rec in recommendations:
            st.write(rec)

# ============================================================================
# MODO: COMPARATIVO
# ============================================================================

elif view_mode == "Comparativo":
    
    st.subheader("📊 Análise Comparativa")
    
    # Seleção de dimensão para comparação
    compare_by = st.selectbox(
        "Comparar por:",
        ["Período", "Grupo", "STEM", "Gênero"]
    )
    
    if compare_by == "Período":
        comparison_col = 'Periodo'
    elif compare_by == "Grupo":
        comparison_col = 'Grupo'
    elif compare_by == "STEM":
        comparison_col = 'STEM'
    else:
        comparison_col = 'Genero'
    
    if comparison_col in df.columns:
        # Análise comparativa
        comparison_df = df.groupby(comparison_col).agg({
            'prob_aprovacao': ['mean', 'std'],
            'Aprobo': 'mean' if 'Aprobo' in df.columns else lambda x: 0,
            'nivel_risco': lambda x: (x.isin(['Muito Alto', 'Alto'])).mean()
        }).round(3)
        
        # Flatten column names
        comparison_df.columns = ['Prob_Media', 'Prob_Std', 'Taxa_Aprovacao', 'Taxa_Risco']
        comparison_df = comparison_df.reset_index()
        
        # Visualizações
        col1, col2 = st.columns(2)
        
        with col1:
            # Comparação de probabilidades
            fig_comp1 = px.bar(
                comparison_df,
                x=comparison_col,
                y='Prob_Media',
                error_y='Prob_Std',
                title=f"Probabilidade Média de Aprovação por {compare_by}",
                labels={'Prob_Media': 'Probabilidade Média', comparison_col: compare_by}
            )
            fig_comp1.update_layout(height=400)
            st.plotly_chart(fig_comp1, use_container_width=True)
        
        with col2:
            # Comparação de taxas de risco
            fig_comp2 = px.bar(
                comparison_df,
                x=comparison_col,
                y='Taxa_Risco',
                title=f"Taxa de Alunos em Risco por {compare_by}",
                labels={'Taxa_Risco': 'Taxa de Risco (%)', comparison_col: compare_by},
                color='Taxa_Risco',
                color_continuous_scale='Reds'
            )
            fig_comp2.update_layout(height=400)
            st.plotly_chart(fig_comp2, use_container_width=True)
        
        # Tabela detalhada
        st.subheader("📋 Tabela Comparativa Detalhada")
        
        detailed_comparison = df.groupby(comparison_col).agg({
            'prob_aprovacao': ['count', 'mean', 'std', 'min', 'max'],
            'nivel_risco': lambda x: {
                'Muito Alto': (x == 'Muito Alto').sum(),
                'Alto': (x == 'Alto').sum(),
                'Médio': (x == 'Médio').sum(),
                'Baixo': (x == 'Baixo').sum()
            }
        })
        
        st.dataframe(detailed_comparison, use_container_width=True)
    else:
        st.warning(f"Coluna {comparison_col} não encontrada nos dados.")

# ============================================================================
# MODO: INTERVENÇÕES
# ============================================================================

elif view_mode == "Intervenções":
    
    st.subheader("🎯 Sistema de Intervenções")
    
    # Simulador de intervenção
    st.markdown("### 🔬 Simulador de Impacto de Intervenção")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        intervention_threshold = st.slider(
            "Threshold para intervenção:",
            0.1, 0.5, 0.3, 0.05
        )
    
    with col2:
        intervention_effectiveness = st.slider(
            "Eficácia estimada da intervenção (%):",
            10, 100, 50, 10
        )
    
    with col3:
        intervention_cost = st.number_input(
            "Custo por aluno (R$):",
            min_value=0, max_value=1000, value=100, step=10
        )
    
    # Calcular impacto
    at_risk_students = df[df['prob_aprovacao'] < intervention_threshold]
    n_at_risk = len(at_risk_students)
    
    if n_at_risk > 0:
        # Simular intervenção
        expected_saves = int(n_at_risk * (intervention_effectiveness / 100) * 0.7)  # 70% dos casos
        total_cost = n_at_risk * intervention_cost
        cost_per_save = total_cost / expected_saves if expected_saves > 0 else 0
        
        # Métricas de impacto
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Alunos para Intervenção", n_at_risk)
        
        with col2:
            st.metric("Reprovações Evitadas (Estimado)", expected_saves)
        
        with col3:
            st.metric("Custo Total", f"R$ {total_cost:,.2f}")
        
        with col4:
            st.metric("Custo por Salvamento", f"R$ {cost_per_save:,.2f}")
        
        st.markdown("---")
        
        # Lista de alunos para intervenção
        st.markdown("### 📋 Lista Prioritária para Intervenção")
        
        intervention_list = at_risk_students.sort_values('prob_aprovacao').head(50)
        
        # Adicionar prioridade
        intervention_list['Prioridade'] = range(1, len(intervention_list) + 1)
        
        # Adicionar ações recomendadas
        def get_recommended_action(prob):
            if prob < 0.2:
                return "Tutoria Individual Intensiva"
            elif prob < 0.3:
                return "Grupo de Estudo + Tutoria"
            elif prob < 0.4:
                return "Grupo de Estudo Monitorado"
            else:
                return "Acompanhamento Regular"
        
        intervention_list['Ação Recomendada'] = intervention_list['prob_aprovacao'].apply(get_recommended_action)
        
        # Exibir tabela
        display_cols = ['Prioridade', 'Periodo', 'Grupo', 'prob_aprovacao', 
                        'nivel_risco', 'Ação Recomendada']
        display_cols = [col for col in display_cols if col in intervention_list.columns]
        
        st.dataframe(
            intervention_list[display_cols],
            use_container_width=True,
            hide_index=True
        )
        
        # Download da lista
        csv = intervention_list[display_cols].to_csv(index=False)
        st.download_button(
            label="📥 Baixar Lista de Intervenção",
            data=csv,
            file_name=f'lista_intervencao_{datetime.now().strftime("%Y%m%d")}.csv',
            mime='text/csv'
        )
        
        st.markdown("---")
        
        # Cronograma de intervenção
        st.markdown("### 📅 Cronograma Sugerido de Intervenção")
        
        timeline_data = {
            'Semana': ['Semana 4', 'Semana 6', 'Semana 8', 'Semana 10', 'Semana 12', 'Semana 14'],
            'Checkpoint': ['Quiz 2', 'Quiz 3', 'Parcial 1', 'Projeto 1', 'Parcial 2', 'Projeto 2'],
            'Ação': [
                'Identificação inicial',
                'Primeira intervenção',
                'Avaliação e ajuste',
                'Intensificação se necessário',
                'Intervenção crítica',
                'Suporte final'
            ],
            'Foco': [
                'Engajamento',
                'Conceitos básicos',
                'Preparação parcial',
                'Projeto e prática',
                'Recuperação',
                'Consolidação'
            ]
        }
        
        timeline_df = pd.DataFrame(timeline_data)
        
        fig_timeline = go.Figure(data=[go.Table(
            header=dict(values=list(timeline_df.columns),
                       fill_color='paleturquoise',
                       align='left'),
            cells=dict(values=[timeline_df[col] for col in timeline_df.columns],
                      fill_color='lavender',
                      align='left'))
        ])
        
        fig_timeline.update_layout(height=300)
        st.plotly_chart(fig_timeline, use_container_width=True)
    
    else:
        st.info("Nenhum aluno identificado para intervenção com os parâmetros atuais.")

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>Sistema de Predição de Risco de Reprovação - Universidad EAFIT</p>
    <p>Desenvolvido com ❤️ para melhorar o acompanhamento acadêmico</p>
    <p>Última atualização: {}</p>
</div>
""".format(datetime.now().strftime("%d/%m/%Y %H:%M")), unsafe_allow_html=True)