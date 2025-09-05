# 📋 GUIDELINE DO PROJETO - Dashboard GA4

## 🎯 **VISÃO GERAL DO PROJETO**

**Objetivo**: Dashboard funcional para análise de dados do Google Analytics 4 via arquivos CSV, com evolução gradual e foco no que mais "aparece bem" para o chefe.

**Estratégia**: Evolução gradual sem quebrar o que já funciona, priorizando ganho visual rápido e maturidade sem muita complexidade.

---

## 📊 **ESTRUTURA ATUAL DO PROJETO**

```
novodashboard1/
├── dashboard.py          # Dashboard principal (funcional)
├── requirements.txt     # Dependências mínimas
├── README.md           # Documentação básica
├── README2.md          # Este guideline detalhado
├── data/
│   └── raw/            # CSVs do GA4 (novos dados)
│       ├── acessos_paginas.csv
│       ├── Resumo_dos_relatórios.csv
│       ├── video_start (2).csv
│       ├── video_progress (2).csv
│       ├── Visão_geral_dos_atributos_do_usuário.csv
│       └── Páginas_e_telas_Título_da_página_e_classe_da_tela.csv
└── .env                # Configurações (opcional)
```

---

## 🚀 **FASES DE IMPLEMENTAÇÃO**

### **✅ FASE 1 - CONCLUÍDA** 
**Objetivo**: Comparações semanais (KPIs + páginas) - Ganho visual rápido

**Entregáveis**:
- ✅ Contrato de dados padronizado (`clean_csv_data()`)
- ✅ KPIs com comparação semanal (usuários com Δ% vs semana anterior)
- ✅ Tabela "Top páginas (atual vs anterior)" com dados reais
- ✅ Gráfico de barras comparativo
- ✅ Feature flag "Mostrar comparações semanais (Beta)"

**Status**: ✅ **IMPLEMENTADO E FUNCIONANDO**

---

### **🔄 FASE 2 - EM ANDAMENTO**
**Objetivo**: Heatmap (semana × dia da semana) - Visual que gera "wow"

**Entregáveis**:
- [ ] Heatmap interativo (X=semana ISO, Y=Seg–Dom, cor=usuários)
- [ ] Função para processar dados temporais dos CSVs
- [ ] Visualização que revela padrões de consumo
- [ ] Integração com dados de resumo semanal

**Próximo passo**: Implementar heatmap usando dados de `Resumo_dos_relatórios.csv`

---

### **📅 FASE 3 - PLANEJADA**
**Objetivo**: Funil de vídeos (start → progress → complete)

**Entregáveis**:
- [ ] Funil por vídeo (barras: Start → Progress → Complete)
- [ ] Taxa de conclusão por vídeo
- [ ] Timeline de evolução por vídeo
- [ ] Dropdown para escolher vídeo específico

**Dependências**: Dados de `video_start (2).csv` e `video_progress (2).csv`

---

### **📝 FASE 4 - PLANEJADA**
**Objetivo**: Insights automáticos em texto

**Entregáveis**:
- [ ] Heurísticas simples determinísticas
- [ ] Frases automáticas: "Usuários cresceram +12% vs semana passada"
- [ ] Destaques: "Páginas em alta", "Dia mais forte", "Vídeo com melhor conclusão"
- [ ] Endpoint `/api/insights` ou integração no frontend

---

### **🔧 FASE 5 - PLANEJADA**
**Objetivo**: Refinamentos e otimizações

**Entregáveis**:
- [ ] Performance e velocidade
- [ ] Filtros leves (contains `/classes`, período)
- [ ] Observabilidade e logs
- [ ] Alertas automáticos
- [ ] BigQuery Export como plano B

---

## 📋 **CONTRATO DE DADOS**

### **CSVs Identificados e Estruturas**:

1. **`acessos_paginas.csv`**:
   - Colunas: `Título da página`, `Caminho da página`, `Visualizações`, `Usuários ativos`, `Tempo médio de engajamento`, `Contagem de eventos`
   - Período: 2025-08-06 a 2025-09-04
   - Uso: Top páginas, comparações semanais

2. **`Resumo_dos_relatórios.csv`**:
   - Colunas: `Nª semana`, `Usuários ativos`
   - Período: 2025-06-07 a 2025-09-04
   - Uso: KPIs semanais, heatmap

3. **`video_start (2).csv`**:
   - Colunas: `Título do vídeo`, `Contagem de eventos`
   - Período: 2025-08-06 a 2025-09-04
   - Uso: Funil de vídeos

4. **`video_progress (2).csv`**:
   - Colunas: `Título do vídeo`, `Contagem de eventos`
   - Período: 2025-08-06 a 2025-09-04
   - Uso: Funil de vídeos

5. **`Visão_geral_dos_atributos_do_usuário.csv`**:
   - Colunas: `ID do país`, `Usuários ativos`
   - Período: 2025-06-07 a 2025-09-04
   - Uso: Análise geográfica

---

## 🛠️ **FUNÇÕES IMPLEMENTADAS**

### **Carregamento de Dados**:
- `load_csv_data()`: Carrega primeiro CSV encontrado
- `load_specific_csv(filename)`: Carrega CSV específico
- `clean_csv_data(df, file_type)`: Padroniza dados por tipo

### **Análises**:
- `calculate_kpis(df)`: KPIs principais
- `get_top_pages(df, limit=10)`: Páginas mais acessadas
- `get_top_days(df, limit=10)`: Dias com mais usuários
- `get_classes_analysis(df)`: Análise de páginas `/classes`
- `get_acquisition_analysis(df)`: Análise de aquisição

### **Comparações Semanais**:
- `calculate_weekly_comparison()`: KPIs semanais vs anteriores
- `get_pages_weekly_comparison()`: Páginas comparadas entre semanas

---

## 🎯 **PRIORIDADES DE IMPLEMENTAÇÃO**

### **Ordem Sugerida**:
1. **Comparações semanais** ← ✅ CONCLUÍDO
2. **Heatmap** ← 🔄 PRÓXIMO
3. **Funil de vídeos**
4. **Insights automáticos**
5. **Refinamentos**

### **Critérios de Sucesso**:
- ✅ **F1**: 100% dos relatórios com schema consistente
- 🔄 **F2**: Heatmap renderizando <1s com 30-60 dias de dados
- 📅 **F3**: Funil de vídeos funcionando
- 📝 **F4**: 3 frases de insight que batem com os números
- 🔧 **F5**: Build diário ok, nenhum reporte "sumiu"

---

## 🚨 **REGRAS DE DESENVOLVIMENTO**

### **Não Quebrar Nada**:
- ✅ Manter dashboard atual funcionando
- ✅ Adicionar novos componentes sem mexer nos existentes
- ✅ Feature flags para isolar novidades
- ✅ Testes antes de cada deploy

### **Tecnologias**:
- **Plotly** para gráficos (já implementado)
- **Streamlit** como framework (não trocar agora)
- **Pandas** para tratamento de dados
- **NumPy** para cálculos numéricos

### **Boas Práticas**:
- Contrato de colunas fixo antes de salvar
- Tipos corretos no backend (`pd.to_numeric`, `pd.to_datetime`)
- Timezone America/Sao_Paulo para exibição
- Fallback para último Parquet se "ao vivo" falhar

---

## 📊 **MÉTRICAS DE SUCESSO**

### **O que mostrar ao chefe**:
- ✅ **Δ semanal** dos 4 KPIs (usuários, sessões, pageviews, duração)
- ✅ **Top 10 páginas** com delta (%) e setas
- 🔄 **Heatmap** claro mostrando dias fortes
- 📝 **Uma frase de insight** automática no topo

### **Indicadores de Qualidade**:
- Dashboard carrega em <3 segundos
- Dados sempre atualizados (último refresh visível)
- Interface responsiva e intuitiva
- Zero erros de carregamento

---

## 🔄 **COMANDOS ÚTEIS**

### **Executar Dashboard**:
```bash
streamlit run dashboard.py --server.port 8501
```

### **Verificar Status**:
```bash
netstat -an | findstr :8501
```

### **Parar Processos**:
```bash
taskkill /F /IM python.exe
```

---

## 📝 **CHECKLIST DE QUALIDADE**

### **Antes de cada deploy**:
- [ ] Dashboard atual funciona sem erros
- [ ] Novos CSVs carregam corretamente
- [ ] Comparações semanais calculam corretamente
- [ ] Gráficos renderizam sem problemas
- [ ] Feature flags funcionam
- [ ] Dados são consistentes

### **Validações de Dados**:
- [ ] Schema consistente em todos os CSVs
- [ ] Datas em formato ISO
- [ ] Métricas como números (não strings)
- [ ] Colunas obrigatórias presentes
- [ ] Dados frescos (max(date) ≥ ontem)

---

## 🎯 **PRÓXIMOS PASSOS IMEDIATOS**

1. **Testar Fase 1**: Verificar se comparações semanais estão funcionando
2. **Implementar Fase 2**: Heatmap semana × dia da semana
3. **Validar dados**: Garantir que CSVs estão sendo processados corretamente
4. **Documentar**: Atualizar este guideline conforme progresso

---

## 📞 **CONTATOS E REFERÊNCIAS**

- **Dashboard**: http://localhost:8501
- **Pasta de dados**: `data/raw/`
- **Arquivo principal**: `dashboard.py`
- **Dependências**: `requirements.txt`

---

**Última atualização**: 05/09/2025 - Fase 1 concluída ✅
**Próxima revisão**: Após implementação da Fase 2 (Heatmap)
