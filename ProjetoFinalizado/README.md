# Sistema de Predição de Risco de Reprovação - EAFIT

## 📋 Visão Geral do Projeto

Este sistema utiliza **Machine Learning** para identificar precocemente estudantes com risco de reprovação no curso da EAFIT, permitindo intervenções pedagógicas direcionadas.

### 🎯 Objetivos Principais

1. **Detecção Precoce**: Identificar estudantes em risco após as primeiras avaliações
2. **Dashboard Interativo**: Interface web para professores monitorarem a turma
3. **Alertas Automáticos**: Sistema de notificações baseado em níveis de risco
4. **Explicabilidade**: Entender **por que** um aluno está em risco

### 🔍 Como Funciona um Modelo Preditivo

**Para quem não conhece Machine Learning:**

Um modelo preditivo é como um "detector de padrões" muito sofisticado que:

1. **Aprende com dados históricos** (estudantes anteriores)
2. **Identifica padrões** entre características e resultados
3. **Faz predições** para novos estudantes baseado nesses padrões

**Exemplo prático:**
- Se estudantes que tiram notas baixas nos primeiros quizzes + chegam atrasados + são de cursos não-STEM tendem a reprovar
- O modelo aprende essa combinação e alerta quando vê padrão similar

### 📊 Dados Utilizados

#### Informações Demográficas
- **Programa Acadêmico**: Curso do estudante
- **STEM**: Se é área de ciências exatas (SI/NO)
- **Gênero**: Masculino/Feminino
- **Idade**: Faixa etária
- **Grupo/Horário**: Turma e horário de aula

#### Dados de Desempenho
- **Parciais**: Notas das provas principais (Parcial_1, Parcial_2)
- **Projetos**: Notas dos projetos (Projeto_Parte1, Projeto_Parte2)
- **Talleres**: Notas dos trabalhos práticos
- **Quizzes**: Notas e tempos dos quizzes semanais

#### Features Criadas pelo Sistema
- **Taxa de Evolução**: Como o aluno está melhorando/piorando
- **Consistência**: Regularidade nas entregas e desempenho
- **Tempo Relativo**: Velocidade de resolução comparada à turma
- **Tendência**: Direção da performance (subindo/descendo)

### 🚨 Níveis de Risco

| Nível | Probabilidade | Ação Recomendada |
|-------|---------------|-------------------|
| 🟢 **Baixo** | < 20% | Acompanhamento normal |
| 🟡 **Médio** | 20-50% | Monitoramento próximo |
| 🟠 **Alto** | 50-80% | Intervenção direcionada |
| 🔴 **Crítico** | > 80% | Ação imediata |

### 📈 Linha do Tempo de Predições

```
Semana 1-3:  📚 Coleta de dados iniciais
Semana 4:    🚨 Primeiros alertas (após Quiz 2)
Semana 8:    📊 Refinamento (após Parcial 1)
Semana 12:   🎯 Alertas finais (após Parcial 2)
```

## 🗂️ Estrutura do Projeto

```
eafit-prediction-system/
│
├── 📓 notebooks/                    # Desenvolvimento iterativo
│   ├── 01_data_exploration.ipynb   # Análise exploratória
│   ├── 02_data_preprocessing.ipynb # Limpeza de dados
│   ├── 03_feature_engineering.ipynb # Criação de indicadores
│   ├── 04_model_training.ipynb     # Treinamento do modelo
│   ├── 05_model_evaluation.ipynb   # Avaliação e métricas
│   └── 06_dashboard_integration.ipynb # Interface web
│
├── 🧠 src/                         # Código fonte modularizado
│   ├── data/                       # Processamento de dados
│   ├── models/                     # Modelos preditivos
│   ├── database/                   # Integração MongoDB
│   └── utils/                      # Utilidades
│
├── 🌐 web_app/                     # Interface web
│   ├── app.py                      # Aplicação principal
│   ├── dashboard/                  # Dashboards
│   └── templates/                  # Interface HTML
│
├── 📋 docs/                        # Documentação
│   ├── user_manual.md              # Manual do usuário
│   ├── technical_manual.md         # Manual técnico
│   └── model_explanation.md        # Como o modelo funciona
│
└── 🧪 tests/                       # Testes automatizados
```

## 🚀 Como Usar o Sistema

### Para Professores (Uso Diário)
1. **Acesse o Dashboard**: URL do sistema web
2. **Visualize Alertas**: Lista de estudantes em risco
3. **Explore Detalhes**: Clique em um aluno para ver motivos
4. **Planeje Intervenções**: Use as recomendações do sistema

### Para Administradores (Configuração)
1. **Upload de Dados**: Carregue planilhas Excel do período
2. **Execute Predições**: Clique em "Analisar Turma"
3. **Configure Alertas**: Defina limites de risco
4. **Monitore Performance**: Acompanhe eficácia do modelo

## 🔧 Requisitos Técnicos

### Dependências Python
```python
# Machine Learning
scikit-learn >= 1.3.0
xgboost >= 2.0.0
lightgbm >= 4.1.0

# Data Processing  
pandas >= 2.1.0
numpy >= 1.24.3

# Web Interface
streamlit >= 1.28.0
plotly >= 5.17.0

# Database
pymongo >= 4.4.1
```

### Infraestrutura
- **Python 3.9+**
- **MongoDB 6.0+** (para armazenamento)
- **8GB RAM** (recomendado)
- **Navegador moderno** (Chrome, Firefox, Safari)

## 📚 Conceitos Importantes

### Machine Learning Explicado

**O que é?**
Machine Learning é um método computacional que permite que computadores "aprendam" padrões em dados sem serem explicitamente programados para cada situação.

**Como aplicamos aqui?**
1. **Dados de Treinamento**: Usamos estudantes de 2023.1 e 2023.2
2. **Padrões**: O algoritmo identifica características comuns de quem reprova
3. **Predição**: Para novos estudantes, compara com padrões aprendidos
4. **Probabilidade**: Retorna chance (%) de reprovação

### Tipos de Modelos Utilizados

1. **Random Forest**: Combina muitas "árvores de decisão"
   - Vantagem: Robusto e explica bem as decisões
   - Desvantagem: Pode ser lento com muitos dados

2. **XGBoost**: Modelo de "gradient boosting"
   - Vantagem: Muito preciso, ganha competições
   - Desvantagem: Mais complexo de interpretar

3. **LightGBM**: Versão otimizada do gradient boosting
   - Vantagem: Rápido e eficiente
   - Desvantagem: Pode overfitting com poucos dados

### Validação do Modelo

**Cross-Validation Temporal**:
- Treinamos com 2023.1 → Testamos em 2023.2
- Simula condição real de usar dados passados para prever futuro

**Métricas Importantes**:
- **Precision**: Dos que o modelo disse que iriam reprovar, quantos realmente reprovaram?
- **Recall**: Dos que realmente reprovaram, quantos o modelo conseguiu identificar?
- **F1-Score**: Média harmônica entre precision e recall
- **AUC**: Área sob a curva ROC (quanto maior, melhor)

## 🎓 Próximos Passos

1. **Fase 1**: Análise e limpeza dos dados
2. **Fase 2**: Criação de features preditivas
3. **Fase 3**: Treinamento e validação do modelo
4. **Fase 4**: Interface web e dashboard
5. **Fase 5**: Integração com MongoDB
6. **Fase 6**: Testes e refinamentos

---

**Contato**: Para dúvidas técnicas ou sugestões de melhorias no sistema.