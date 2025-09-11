#!/usr/bin/env python3
"""
Sistema de Rate Limiter para API OpenRouter
==========================================

Implementa controle rigoroso de uso da API OpenRouter:
- Máximo de 3 requisições por minuto
- Pausa obrigatória de 5 segundos entre chamadas
- Apenas 1 requisição por vez
- Repetição segura em caso de erro
- Monitoramento por logs e alertas automáticos
"""

import time
import requests
import json
import threading
from datetime import datetime, timedelta
from typing import Dict, Optional, Any, List
import logging

class OpenRouterRateLimiter:
    """Rate limiter para API OpenRouter com controle rigoroso"""
    
    def __init__(self, api_key: str, max_requests_per_minute: int = 3, delay_between_requests: int = 5):
        self.api_key = api_key
        self.max_requests_per_minute = max_requests_per_minute
        self.delay_between_requests = delay_between_requests
        
        # Controle de requisições
        self.request_times: List[datetime] = []
        self.lock = threading.Lock()
        
        # Configuração da API
        self.base_url = "https://openrouter.ai/api/v1"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:8050",  # Para identificação
            "X-Title": "Dashboard GA4 Classplay"
        }
        
        # Configuração de logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('openrouter_api.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Estatísticas
        self.stats = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'rate_limited_requests': 0,
            'last_request_time': None
        }
    
    def _can_make_request(self) -> bool:
        """Verifica se pode fazer uma nova requisição baseado no rate limit"""
        with self.lock:
            now = datetime.now()
            
            # Remove requisições antigas (mais de 1 minuto)
            self.request_times = [
                req_time for req_time in self.request_times 
                if now - req_time < timedelta(minutes=1)
            ]
            
            # Verifica se não excedeu o limite
            return len(self.request_times) < self.max_requests_per_minute
    
    def _wait_for_rate_limit(self):
        """Aguarda até poder fazer uma nova requisição"""
        while not self._can_make_request():
            wait_time = 60 - (datetime.now() - self.request_times[0]).total_seconds()
            if wait_time > 0:
                self.logger.info(f"⏳ Rate limit atingido. Aguardando {wait_time:.1f}s...")
                time.sleep(wait_time)
    
    def _record_request(self):
        """Registra uma nova requisição"""
        with self.lock:
            self.request_times.append(datetime.now())
            self.stats['total_requests'] += 1
            self.stats['last_request_time'] = datetime.now()
    
    def _make_request_with_retry(self, endpoint: str, data: Dict[str, Any], max_retries: int = 3) -> Optional[Dict]:
        """Faz requisição com retry automático e controle de erro"""
        
        for attempt in range(max_retries):
            try:
                # Aguarda rate limit
                self._wait_for_rate_limit()
                
                # Aguarda delay entre requisições
                if attempt > 0:
                    delay = self.delay_between_requests * (2 ** attempt)  # Backoff exponencial
                    self.logger.info(f"🔄 Tentativa {attempt + 1}/{max_retries}. Aguardando {delay}s...")
                    time.sleep(delay)
                elif self.stats['total_requests'] > 0:
                    self.logger.info(f"⏱️ Aguardando {self.delay_between_requests}s entre requisições...")
                    time.sleep(self.delay_between_requests)
                
                # Registra requisição
                self._record_request()
                
                # Faz a requisição
                url = f"{self.base_url}/{endpoint}"
                self.logger.info(f"🚀 Fazendo requisição para {endpoint} (tentativa {attempt + 1})")
                
                response = requests.post(url, headers=self.headers, json=data, timeout=30)
                
                # Verifica resposta
                if response.status_code == 200:
                    self.stats['successful_requests'] += 1
                    self.logger.info(f"✅ Requisição bem-sucedida!")
                    return response.json()
                
                elif response.status_code == 429:  # Rate limited
                    self.stats['rate_limited_requests'] += 1
                    self.logger.warning(f"⚠️ Rate limit atingido (429). Aguardando...")
                    time.sleep(60)  # Aguarda 1 minuto
                    continue
                
                elif response.status_code == 401:  # Unauthorized
                    self.logger.error(f"❌ Erro de autenticação (401): {response.text}")
                    return None
                
                else:
                    self.logger.warning(f"⚠️ Erro HTTP {response.status_code}: {response.text}")
                    if attempt < max_retries - 1:
                        continue
                    else:
                        self.stats['failed_requests'] += 1
                        return None
                        
            except requests.exceptions.Timeout:
                self.logger.warning(f"⏰ Timeout na tentativa {attempt + 1}")
                if attempt < max_retries - 1:
                    continue
                else:
                    self.stats['failed_requests'] += 1
                    return None
                    
            except requests.exceptions.RequestException as e:
                self.logger.error(f"💥 Erro na requisição: {e}")
                if attempt < max_retries - 1:
                    continue
                else:
                    self.stats['failed_requests'] += 1
                    return None
        
        return None
    
    def generate_summary(self, data: Dict[str, Any], model: str = "meta-llama/llama-3.1-8b-instruct:free") -> Optional[str]:
        """Gera resumo dos dados usando IA"""
        
        prompt = f"""
        Analise os seguintes dados do Google Analytics 4 da empresa Classplay e gere um resumo executivo conciso:

        Dados:
        {json.dumps(data, indent=2, ensure_ascii=False)}

        Instruções:
        - Gere um resumo de máximo 3 parágrafos
        - Foque nos insights mais importantes
        - Use linguagem profissional e clara
        - Inclua métricas específicas quando relevante
        - Responda em português brasileiro
        """
        
        request_data = {
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": 500,
            "temperature": 0.7
        }
        
        self.logger.info("🤖 Gerando resumo com IA...")
        response = self._make_request_with_retry("chat/completions", request_data)
        
        if response and 'choices' in response:
            return response['choices'][0]['message']['content']
        
        return None
    
    def get_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de uso da API"""
        with self.lock:
            return {
                **self.stats,
                'requests_in_last_minute': len(self.request_times),
                'can_make_request': self._can_make_request(),
                'next_request_available': (
                    self.request_times[0] + timedelta(minutes=1) 
                    if self.request_times else datetime.now()
                ).isoformat()
            }
    
    def test_connection(self) -> bool:
        """Testa a conexão com a API"""
        self.logger.info("🔌 Testando conexão com OpenRouter API...")
        
        test_data = {
            "model": "meta-llama/llama-3.1-8b-instruct:free",
            "messages": [
                {
                    "role": "user",
                    "content": "Responda apenas 'Conexão OK' se você conseguir ler esta mensagem."
                }
            ],
            "max_tokens": 10
        }
        
        response = self._make_request_with_retry("chat/completions", test_data)
        
        if response and 'choices' in response:
            self.logger.info("✅ Conexão com OpenRouter API funcionando!")
            return True
        else:
            self.logger.error("❌ Falha na conexão com OpenRouter API")
            return False

# Instância global do rate limiter
openrouter_client = None

def initialize_openrouter(api_key: str) -> OpenRouterRateLimiter:
    """Inicializa o cliente OpenRouter com rate limiting"""
    global openrouter_client
    openrouter_client = OpenRouterRateLimiter(api_key)
    return openrouter_client

def get_openrouter_client() -> Optional[OpenRouterRateLimiter]:
    """Retorna o cliente OpenRouter inicializado"""
    return openrouter_client

if __name__ == "__main__":
    # Teste do sistema
    print("🧪 Testando Rate Limiter OpenRouter")
    print("=" * 50)
    
    # Substitua pela sua chave API
    API_KEY = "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"
    
    # Inicializa cliente
    client = initialize_openrouter(API_KEY)
    
    # Testa conexão
    if client.test_connection():
        print("✅ Cliente inicializado com sucesso!")
        
        # Mostra estatísticas
        stats = client.get_stats()
        print(f"📊 Estatísticas: {stats}")
        
        # Teste de geração de resumo
        test_data = {
            "usuarios_unicos": 1250,
            "pageviews": 5430,
            "duracao_media": "2m 45s",
            "top_pagina": "Página inicial | Classplay"
        }
        
        summary = client.generate_summary(test_data)
        if summary:
            print(f"📝 Resumo gerado: {summary}")
        else:
            print("❌ Falha ao gerar resumo")
    else:
        print("❌ Falha na inicialização do cliente")
