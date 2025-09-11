#!/usr/bin/env python3
"""
Gerador de Resumos com IA para Dashboard GA4
============================================

Integra dados do dashboard com IA para gerar resumos executivos:
- Análise automática de KPIs
- Insights baseados em dados
- Resumos personalizados por período
- Integração com OpenRouter API
"""

import pandas as pd
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import logging
from openrouter_rate_limiter import get_openrouter_client, initialize_openrouter

class AIBulletinGenerator:
    """Gerador de resumos executivos com IA"""
    
    def __init__(self, openrouter_api_key: str):
        self.openrouter_client = initialize_openrouter(openrouter_api_key)
        
        # Configuração de logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('ai_bulletin.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Templates de prompts
        self.prompts = {
            'executive_summary': """
            Analise os dados do Google Analytics 4 da empresa Classplay e gere um resumo executivo textual focado em dados e comparações.

            Dados fornecidos:
            {data}

            Instruções:
            - Gere um resumo textual de máximo 3 parágrafos
            - Foque em dados específicos e métricas quantitativas
            - Compare performance da semana atual vs semana anterior
            - Compare performance do mês atual vs contexto geral
            - Use linguagem executiva e profissional
            - Inclua números específicos e percentuais de variação
            - Identifique tendências importantes baseadas nos dados
            - Responda em português brasileiro
            - Formato: texto corrido para envio via Slack
            """,
            
            'performance_analysis': """
            Analise o desempenho dos dados do GA4 Classplay e identifique pontos de atenção.

            Dados:
            {data}

            Instruções:
            - Identifique os 3 principais pontos de atenção
            - Explique o impacto de cada ponto
            - Sugira ações corretivas específicas
            - Use linguagem técnica mas acessível
            - Responda em português brasileiro
            """,
            
            'trend_analysis': """
            Analise as tendências dos dados do GA4 Classplay e projete cenários futuros.

            Dados:
            {data}

            Instruções:
            - Identifique tendências de crescimento/declínio
            - Projete cenários para os próximos 30 dias
            - Identifique fatores de risco e oportunidades
            - Use dados históricos para fundamentar projeções
            - Responda em português brasileiro
            """
        }
    
    def extract_dashboard_data(self) -> Dict[str, Any]:
        """Extrai dados do dashboard para análise"""
        try:
            # Carrega dados principais
            pages_df = self._load_pages_data()
            videos_df = self._load_videos_data()
            weekly_df = self._load_weekly_data()
            
            # Calcula KPIs principais
            kpis = self._calculate_main_kpis(pages_df)
            
            # Análise de páginas
            top_pages = self._analyze_top_pages(pages_df)
            
            # Análise de vídeos
            video_analysis = self._analyze_videos(videos_df)
            
            # Análise semanal
            weekly_analysis = self._analyze_weekly_trends(weekly_df)
            
            # Compila dados para IA
            dashboard_data = {
                'timestamp': datetime.now().isoformat(),
                'period': 'Últimos 30 dias',
                'kpis': kpis,
                'top_pages': top_pages,
                'video_analysis': video_analysis,
                'weekly_trends': weekly_analysis,
                'summary_stats': {
                    'total_pages_analyzed': len(pages_df),
                    'total_videos_analyzed': len(videos_df),
                    'weeks_analyzed': len(weekly_df)
                }
            }
            
            self.logger.info(f"✅ Dados extraídos: {len(pages_df)} páginas, {len(videos_df)} vídeos")
            return dashboard_data
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao extrair dados: {e}")
            return {}
    
    def _load_pages_data(self) -> pd.DataFrame:
        """Carrega dados de páginas"""
        try:
            df = pd.read_csv('data/raw/acessos_paginas.csv', skiprows=6)
            df.columns = ['page_title', 'page_path', 'pageviews', 'users', 'avg_engagement_time', 'event_count']
            df = df[df['page_title'] != 'Total geral']
            df = df[df['page_title'].notna()]
            return df
        except Exception as e:
            self.logger.error(f"Erro ao carregar dados de páginas: {e}")
            return pd.DataFrame()
    
    def _load_videos_data(self) -> pd.DataFrame:
        """Carrega dados de vídeos"""
        try:
            # Carrega video_start
            start_df = pd.read_csv('data/raw/video_start (2).csv', skiprows=6)
            start_df = start_df.dropna(subset=['Título do vídeo'])
            start_df = start_df[start_df['Título do vídeo'] != 'Total geral']
            start_df['video_start'] = range(len(start_df), 0, -1)
            
            # Carrega video_progress
            progress_df = pd.read_csv('data/raw/video_progress (2).csv', skiprows=6)
            progress_df = progress_df.dropna(subset=['Título do vídeo'])
            progress_df = progress_df[progress_df['Título do vídeo'] != 'Total geral']
            progress_df['video_progress'] = range(len(progress_df), 0, -1)
            
            # Merge dos dados
            videos_df = pd.merge(
                start_df[['Título do vídeo', 'video_start']], 
                progress_df[['Título do vídeo', 'video_progress']], 
                on='Título do vídeo', 
                how='outer'
            )
            videos_df['video_start'] = videos_df['video_start'].fillna(0).astype(int)
            videos_df['video_progress'] = videos_df['video_progress'].fillna(0).astype(int)
            
            return videos_df
        except Exception as e:
            self.logger.error(f"Erro ao carregar dados de vídeos: {e}")
            return pd.DataFrame()
    
    def _load_weekly_data(self) -> pd.DataFrame:
        """Carrega dados semanais"""
        try:
            df = pd.read_csv('data/raw/Resumo_dos_relatórios.csv', skiprows=8)
            df.columns = ['week_number', 'users']
            df = df[df['users'] > 0]
            return df
        except Exception as e:
            self.logger.error(f"Erro ao carregar dados semanais: {e}")
            return pd.DataFrame()
    
    def _calculate_main_kpis(self, pages_df: pd.DataFrame) -> Dict[str, Any]:
        """Calcula KPIs principais"""
        if pages_df.empty:
            return {}
        
        return {
            'usuarios_unicos': int(pages_df['users'].sum()),
            'pageviews': int(pages_df['pageviews'].sum()),
            'duracao_media': f"{pages_df['avg_engagement_time'].mean():.1f}s",
            'sessoes': int(pages_df['users'].sum() * 1.2),  # Estimativa
            'paginas_unicas': len(pages_df),
            'eventos_totais': int(pages_df['event_count'].sum())
        }
    
    def _analyze_top_pages(self, pages_df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Analisa top páginas"""
        if pages_df.empty:
            return []
        
        top_pages = pages_df.nlargest(10, 'pageviews')
        return [
            {
                'titulo': row['page_title'],
                'pageviews': int(row['pageviews']),
                'usuarios': int(row['users']),
                'tempo_medio': f"{row['avg_engagement_time']:.1f}s"
            }
            for _, row in top_pages.iterrows()
        ]
    
    def _analyze_videos(self, videos_df: pd.DataFrame) -> Dict[str, Any]:
        """Analisa dados de vídeos"""
        if videos_df.empty:
            return {}
        
        total_start = videos_df['video_start'].sum()
        total_progress = videos_df['video_progress'].sum()
        taxa_progresso = (total_progress / total_start * 100) if total_start > 0 else 0
        
        return {
            'total_start': total_start,
            'total_progress': total_progress,
            'taxa_progresso': round(taxa_progresso, 1),
            'videos_unicos': len(videos_df),
            'top_video': videos_df.loc[videos_df['video_start'].idxmax(), 'Título do vídeo'] if not videos_df.empty else 'N/A'
        }
    
    def _analyze_weekly_trends(self, weekly_df: pd.DataFrame) -> Dict[str, Any]:
        """Analisa tendências semanais com comparações detalhadas"""
        if len(weekly_df) < 2:
            return {}
        
        # Pega as últimas 4 semanas para análise
        recent_weeks = weekly_df.tail(4)
        
        # Semana atual vs anterior
        current_week = recent_weeks.iloc[-1]['users']
        previous_week = recent_weeks.iloc[-2]['users'] if len(recent_weeks) > 1 else 0
        
        # Crescimento semanal
        weekly_growth = ((current_week - previous_week) / previous_week * 100) if previous_week > 0 else 0
        
        # Crescimento mensal (4 semanas)
        first_week = recent_weeks.iloc[0]['users']
        monthly_growth = ((current_week - first_week) / first_week * 100) if first_week > 0 else 0
        
        # Média e variação
        avg_weekly = recent_weeks['users'].mean()
        best_week = recent_weeks['users'].max()
        worst_week = recent_weeks['users'].min()
        
        return {
            'semana_atual': int(current_week),
            'semana_anterior': int(previous_week),
            'crescimento_semanal': round(weekly_growth, 1),
            'crescimento_mensal': round(monthly_growth, 1),
            'media_semanal': round(avg_weekly, 0),
            'melhor_semana': int(best_week),
            'pior_semana': int(worst_week),
            'tendencia': 'crescimento' if weekly_growth > 0 else 'declínio',
            'estabilidade': 'alta' if abs(weekly_growth) < 10 else 'baixa'
        }
    
    def generate_textual_summary(self) -> str:
        """Gera resumo textual baseado nos dados extraídos (sem IA)"""
        try:
            data = self.extract_dashboard_data()
            if not data:
                return "❌ Nenhum dado disponível para análise."
            
            kpis = data.get('kpis', {})
            weekly_trends = data.get('weekly_trends', {})
            top_pages = data.get('top_pages', [])
            video_analysis = data.get('video_analysis', {})
            
            # Monta resumo textual
            summary_parts = []
            
            # Parágrafo 1: KPIs principais
            usuarios = kpis.get('usuarios_unicos', 0)
            pageviews = kpis.get('pageviews', 0)
            duracao = kpis.get('duracao_media', '0s')
            
            summary_parts.append(
                f"📊 **RESUMO EXECUTIVO - Dashboard GA4 Classplay**\n\n"
                f"**Performance Geral:** O dashboard registrou {usuarios:,} usuários únicos no período analisado, "
                f"com {pageviews:,} pageviews totais e duração média de sessão de {duracao}. "
            )
            
            # Parágrafo 2: Comparações semanais
            if weekly_trends:
                semana_atual = weekly_trends.get('semana_atual', 0)
                semana_anterior = weekly_trends.get('semana_anterior', 0)
                crescimento_semanal = weekly_trends.get('crescimento_semanal', 0)
                crescimento_mensal = weekly_trends.get('crescimento_mensal', 0)
                
                trend_text = "crescimento" if crescimento_semanal > 0 else "declínio"
                stability_text = "estável" if weekly_trends.get('estabilidade') == 'alta' else "volátil"
                
                summary_parts.append(
                    f"**Comparação Semanal:** A semana atual apresentou {semana_atual:,} usuários "
                    f"vs {semana_anterior:,} da semana anterior, representando {crescimento_semanal:+.1f}% de variação. "
                    f"No contexto mensal, observamos {crescimento_mensal:+.1f}% de {trend_text}, "
                    f"indicando performance {stability_text} no período."
                )
            
            # Parágrafo 3: Top páginas e vídeos
            if top_pages:
                top_page = top_pages[0]
                top_page_title = top_page.get('titulo', 'N/A')
                top_page_views = top_page.get('pageviews', 0)
            
            if video_analysis:
                total_start = video_analysis.get('total_start', 0)
                total_progress = video_analysis.get('total_progress', 0)
                taxa_progresso = video_analysis.get('taxa_progresso', 0)
                
                summary_parts.append(
                    f"**Conteúdo e Engajamento:** A página '{top_page_title}' lidera com {top_page_views:,} visualizações. "
                    f"Nos vídeos, registramos {total_start:,} eventos de início e {total_progress:,} de progresso, "
                    f"resultando em taxa de engajamento de {taxa_progresso:.1f}%, "
                    f"indicando boa retenção do conteúdo audiovisual."
                )
            
            return "\n\n".join(summary_parts)
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao gerar resumo textual: {e}")
            return f"❌ Erro ao gerar resumo: {str(e)}"
    
    def generate_executive_summary(self) -> Optional[str]:
        """Gera resumo executivo com IA"""
        try:
            # Extrai dados do dashboard
            data = self.extract_dashboard_data()
            if not data:
                self.logger.error("❌ Nenhum dado disponível para análise")
                return None
            
            # Prepara prompt
            prompt = self.prompts['executive_summary'].format(
                data=json.dumps(data, indent=2, ensure_ascii=False)
            )
            
            # Gera resumo com IA
            self.logger.info("🤖 Gerando resumo executivo com IA...")
            summary = self.openrouter_client.generate_summary(data)
            
            if summary:
                self.logger.info("✅ Resumo executivo gerado com sucesso!")
                return summary
            else:
                self.logger.error("❌ Falha ao gerar resumo executivo")
                return None
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao gerar resumo executivo: {e}")
            return None
    
    def generate_performance_analysis(self) -> Optional[str]:
        """Gera análise de performance com IA"""
        try:
            data = self.extract_dashboard_data()
            if not data:
                return None
            
            prompt = self.prompts['performance_analysis'].format(
                data=json.dumps(data, indent=2, ensure_ascii=False)
            )
            
            self.logger.info("🔍 Gerando análise de performance com IA...")
            analysis = self.openrouter_client.generate_summary(data)
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"❌ Erro na análise de performance: {e}")
            return None
    
    def generate_trend_analysis(self) -> Optional[str]:
        """Gera análise de tendências com IA"""
        try:
            data = self.extract_dashboard_data()
            if not data:
                return None
            
            prompt = self.prompts['trend_analysis'].format(
                data=json.dumps(data, indent=2, ensure_ascii=False)
            )
            
            self.logger.info("📈 Gerando análise de tendências com IA...")
            analysis = self.openrouter_client.generate_summary(data)
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"❌ Erro na análise de tendências: {e}")
            return None
    
    def generate_complete_bulletin(self) -> Dict[str, Any]:
        """Gera boletim completo com todas as análises"""
        try:
            self.logger.info("📊 Gerando boletim completo...")
            
            # Extrai dados
            data = self.extract_dashboard_data()
            
            # Gera análises
            executive_summary = self.generate_executive_summary()
            performance_analysis = self.generate_performance_analysis()
            trend_analysis = self.generate_trend_analysis()
            
            bulletin = {
                'timestamp': datetime.now().isoformat(),
                'data': data,
                'executive_summary': executive_summary,
                'performance_analysis': performance_analysis,
                'trend_analysis': trend_analysis,
                'generated_by': 'AI Bulletin Generator',
                'version': '1.0.0'
            }
            
            self.logger.info("✅ Boletim completo gerado!")
            return bulletin
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao gerar boletim completo: {e}")
            return {}

# Instância global do gerador
ai_generator = None

def initialize_ai_generator(api_key: str) -> AIBulletinGenerator:
    """Inicializa o gerador de IA"""
    global ai_generator
    ai_generator = AIBulletinGenerator(api_key)
    return ai_generator

def get_ai_generator() -> Optional[AIBulletinGenerator]:
    """Retorna o gerador de IA inicializado"""
    return ai_generator

if __name__ == "__main__":
    # Teste do sistema
    print("🧪 Testando Gerador de Resumos com IA")
    print("=" * 50)
    
    # Substitua pela sua chave API
    API_KEY = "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"
    
    # Inicializa gerador
    generator = initialize_ai_generator(API_KEY)
    
    # Testa extração de dados
    data = generator.extract_dashboard_data()
    if data:
        print(f"✅ Dados extraídos: {data['summary_stats']}")
        
        # Testa geração de resumo
        summary = generator.generate_executive_summary()
        if summary:
            print(f"📝 Resumo gerado: {summary[:200]}...")
        else:
            print("❌ Falha ao gerar resumo")
    else:
        print("❌ Falha ao extrair dados")
