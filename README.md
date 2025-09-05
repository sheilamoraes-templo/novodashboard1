# Dashboard Google Analytics 4

Dashboard simples e funcional para análise de dados do Google Analytics 4 via arquivos CSV.

## 🚀 Funcionalidades

- **KPIs Principais**: Usuários únicos, sessões, pageviews, duração média
- **Top Páginas**: Ranking das páginas mais acessadas
- **Top Dias**: Dias com maior volume de usuários
- **Análise de Classes**: Filtro automático para páginas `/classes`
- **Análise de Aquisição**: Por fonte, meio e campanha
- **Filtros Interativos**: Por página e período de data
- **Gráficos Interativos**: Plotly com zoom e hover

## 📁 Estrutura do Projeto

```
novodashboard1/
├── dashboard.py          # Dashboard principal
├── requirements.txt     # Dependências Python
├── README.md           # Este arquivo
├── data/
│   └── raw/            # Arquivos CSV do GA4
│       └── sample_data.csv
└── .env                # Configurações (opcional)
```

## 🛠️ Instalação

1. **Clone o repositório**
2. **Instale as dependências**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Coloque seus arquivos CSV** na pasta `data/raw/`
4. **Execute o dashboard**:
   ```bash
   streamlit run dashboard.py
   ```

## 📊 Como Usar

1. **Acesse**: http://localhost:8501
2. **Use os filtros** na sidebar para personalizar a análise
3. **Explore os gráficos** interativos
4. **Analise os KPIs** e métricas principais

## 📈 Próximos Passos

- [ ] Integração com API do GA4
- [ ] Mais visualizações específicas
- [ ] Exportação de relatórios
- [ ] Dashboard responsivo
- [ ] Análise de funil de vídeos

## 🔧 Tecnologias

- **Python 3.8+**
- **Streamlit** - Interface web
- **Pandas** - Processamento de dados
- **Plotly** - Gráficos interativos
- **NumPy** - Cálculos numéricos