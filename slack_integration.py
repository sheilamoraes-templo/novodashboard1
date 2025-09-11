#!/usr/bin/env python3
"""
Sistema de Integração com Slack
==============================

Implementa envio de relatórios e atualizações via Slack API:
- Envio de mensagens formatadas
- Upload de arquivos
- Notificações automáticas
- Controle de rate limiting
"""

import requests
import json
import time
from datetime import datetime
from typing import Dict, Optional, List, Any
import logging

class SlackNotifier:
    """Cliente para envio de notificações via Slack"""
    
    def __init__(self, webhook_url: str, bot_token: Optional[str] = None, client_id: str = None, client_secret: str = None):
        self.webhook_url = webhook_url
        self.bot_token = bot_token
        self.client_id = client_id
        self.client_secret = client_secret
        self.base_url = "https://slack.com/api"
        
        # Configuração de logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('slack_integration.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Estatísticas
        self.stats = {
            'messages_sent': 0,
            'files_uploaded': 0,
            'errors': 0,
            'last_message_time': None
        }
    
    def _make_slack_request(self, endpoint: str, data: Dict[str, Any], use_webhook: bool = True) -> bool:
        """Faz requisição para Slack API"""
        try:
            if use_webhook and self.webhook_url:
                # Usa webhook para mensagens simples
                response = requests.post(self.webhook_url, json=data, timeout=10)
                success = response.status_code == 200
            else:
                # Usa API com token para funcionalidades avançadas
                if not self.bot_token:
                    self.logger.error("❌ Token do bot não configurado")
                    return False
                
                headers = {"Authorization": f"Bearer {self.bot_token}"}
                response = requests.post(f"{self.base_url}/{endpoint}", headers=headers, data=data, timeout=10)
                success = response.status_code == 200 and response.json().get('ok', False)
            
            if success:
                self.stats['messages_sent'] += 1
                self.stats['last_message_time'] = datetime.now()
                self.logger.info(f"✅ Mensagem enviada com sucesso!")
                return True
            else:
                self.stats['errors'] += 1
                self.logger.error(f"❌ Erro ao enviar mensagem: {response.text}")
                return False
                
        except Exception as e:
            self.stats['errors'] += 1
            self.logger.error(f"💥 Erro na requisição Slack: {e}")
            return False
    
    def send_dashboard_summary(self, summary_data: Dict[str, Any], ai_summary: Optional[str] = None) -> bool:
        """Envia resumo do dashboard para Slack"""
        
        # Prepara dados para formatação
        timestamp = datetime.now().strftime("%d/%m/%Y %H:%M")
        
        # Monta mensagem principal
        message = {
            "text": f"📊 Relatório Dashboard GA4 - Classplay - {timestamp}",
            "blocks": [
                {
                    "type": "header",
                    "text": {
                        "type": "plain_text",
                        "text": f"📊 Relatório Dashboard GA4 - Classplay"
                    }
                },
                {
                    "type": "context",
                    "elements": [
                        {
                            "type": "mrkdwn",
                            "text": f"📅 *Data:* {timestamp}"
                        }
                    ]
                },
                {
                    "type": "divider"
                }
            ]
        }
        
        # Adiciona KPIs principais
        if 'kpis' in summary_data:
            kpis = summary_data['kpis']
            kpi_text = f"""
*🎯 KPIs Principais:*
• Usuários Únicos: {kpis.get('usuarios_unicos', 'N/A')}
• Pageviews: {kpis.get('pageviews', 'N/A')}
• Duração Média: {kpis.get('duracao_media', 'N/A')}
• Sessões: {kpis.get('sessoes', 'N/A')}
            """
            
            message["blocks"].append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": kpi_text.strip()
                }
            })
        
        # Adiciona top páginas
        if 'top_paginas' in summary_data:
            top_pages = summary_data['top_paginas'][:5]  # Top 5
            pages_text = "*📈 Top 5 Páginas:*\n"
            for i, page in enumerate(top_pages, 1):
                pages_text += f"{i}. {page.get('titulo', 'N/A')} - {page.get('pageviews', 'N/A')} views\n"
            
            message["blocks"].append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": pages_text
                }
            })
        
        # Adiciona análise de vídeos
        if 'videos' in summary_data:
            videos = summary_data['videos']
            video_text = f"""
*🎥 Análise de Vídeos:*
• Total de Eventos Start: {videos.get('total_start', 'N/A')}
• Total de Eventos Progress: {videos.get('total_progress', 'N/A')}
• Taxa de Progresso: {videos.get('taxa_progresso', 'N/A')}%
            """
            
            message["blocks"].append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": video_text.strip()
                }
            })
        
        # Adiciona resumo de IA se disponível
        if ai_summary:
            message["blocks"].extend([
                {
                    "type": "divider"
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*🤖 Análise com IA:*\n{ai_summary}"
                    }
                }
            ])
        
        # Adiciona rodapé
        message["blocks"].extend([
            {
                "type": "divider"
            },
            {
                "type": "context",
                "elements": [
                    {
                        "type": "mrkdwn",
                        "text": "🔗 *Dashboard:* http://localhost:8050 | 📊 *Fonte:* GA4 Classplay"
                    }
                ]
            }
        ])
        
        return self._make_slack_request("", message, use_webhook=True)
    
    def send_alert(self, title: str, message: str, level: str = "info") -> bool:
        """Envia alerta para Slack"""
        
        # Define cor baseada no nível
        colors = {
            "info": "#36a2eb",
            "warning": "#ff9500", 
            "error": "#ff3b30",
            "success": "#34c759"
        }
        
        color = colors.get(level, colors["info"])
        emoji = {"info": "ℹ️", "warning": "⚠️", "error": "❌", "success": "✅"}.get(level, "ℹ️")
        
        slack_message = {
            "text": f"{emoji} {title}",
            "attachments": [
                {
                    "color": color,
                    "fields": [
                        {
                            "title": "Mensagem",
                            "value": message,
                            "short": False
                        },
                        {
                            "title": "Timestamp",
                            "value": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
                            "short": True
                        }
                    ]
                }
            ]
        }
        
        return self._make_slack_request("", slack_message, use_webhook=True)
    
    def upload_file(self, file_path: str, channels: List[str] = None, title: str = None) -> bool:
        """Upload de arquivo para Slack"""
        if not self.bot_token:
            self.logger.error("❌ Token do bot necessário para upload de arquivos")
            return False
        
        try:
            with open(file_path, 'rb') as file:
                files = {'file': file}
                data = {
                    'channels': ','.join(channels) if channels else '#general',
                    'title': title or f"Relatório Dashboard - {datetime.now().strftime('%d/%m/%Y')}"
                }
                
                response = requests.post(
                    f"{self.base_url}/files.upload",
                    headers={"Authorization": f"Bearer {self.bot_token}"},
                    files=files,
                    data=data,
                    timeout=30
                )
                
                if response.status_code == 200 and response.json().get('ok', False):
                    self.stats['files_uploaded'] += 1
                    self.logger.info(f"✅ Arquivo {file_path} enviado com sucesso!")
                    return True
                else:
                    self.stats['errors'] += 1
                    self.logger.error(f"❌ Erro no upload: {response.text}")
                    return False
                    
        except Exception as e:
            self.stats['errors'] += 1
            self.logger.error(f"💥 Erro no upload do arquivo: {e}")
            return False
    
    def test_connection(self) -> bool:
        """Testa conexão com Slack"""
        self.logger.info("🔌 Testando conexão com Slack...")
        
        test_message = {
            "text": "🧪 Teste de conexão - Dashboard GA4 Classplay",
            "blocks": [
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": "✅ *Conexão com Slack funcionando!*\n\nDashboard GA4 Classplay configurado e pronto para envio de relatórios."
                    }
                }
            ]
        }
        
        success = self._make_slack_request("", test_message, use_webhook=True)
        
        if success:
            self.logger.info("✅ Conexão com Slack funcionando!")
        else:
            self.logger.error("❌ Falha na conexão com Slack")
        
        return success
    
    def get_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de uso"""
        return {
            **self.stats,
            'webhook_configured': bool(self.webhook_url),
            'bot_token_configured': bool(self.bot_token)
        }

# Instância global do notificador
slack_notifier = None

def initialize_slack(webhook_url: str, bot_token: Optional[str] = None) -> SlackNotifier:
    """Inicializa o notificador Slack"""
    global slack_notifier
    slack_notifier = SlackNotifier(webhook_url, bot_token)
    return slack_notifier

def get_slack_notifier() -> Optional[SlackNotifier]:
    """Retorna o notificador Slack inicializado"""
    return slack_notifier

if __name__ == "__main__":
    # Teste do sistema
    print("🧪 Testando Integração Slack")
    print("=" * 50)
    
    # Substitua pela sua webhook URL
    WEBHOOK_URL = "https://hooks.slack.com/services/YOUR/WEBHOOK/URL"
    BOT_TOKEN = "xoxb-your-bot-token"  # Opcional
    
    # Inicializa notificador
    notifier = initialize_slack(WEBHOOK_URL, BOT_TOKEN)
    
    # Testa conexão
    if notifier.test_connection():
        print("✅ Notificador Slack inicializado!")
        
        # Teste de envio de resumo
        test_data = {
            "kpis": {
                "usuarios_unicos": 1250,
                "pageviews": 5430,
                "duracao_media": "2m 45s",
                "sessoes": 2100
            },
            "top_paginas": [
                {"titulo": "Página inicial | Classplay", "pageviews": 2764},
                {"titulo": "Gerenciamento de curso", "pageviews": 899}
            ],
            "videos": {
                "total_start": 263,
                "total_progress": 198,
                "taxa_progresso": 75.3
            }
        }
        
        ai_summary = "O dashboard mostra crescimento consistente no engajamento dos usuários, com destaque para a página inicial e boa taxa de progresso nos vídeos."
        
        if notifier.send_dashboard_summary(test_data, ai_summary):
            print("✅ Resumo enviado com sucesso!")
        else:
            print("❌ Falha ao enviar resumo")
        
        # Mostra estatísticas
        stats = notifier.get_stats()
        print(f"📊 Estatísticas: {stats}")
    else:
        print("❌ Falha na inicialização do notificador Slack")
