#!/usr/bin/env python3
"""
Teste Simples da API OpenRouter
===============================
"""

import requests
import json

def test_openrouter_simple():
    """Teste simples da API OpenRouter"""
    
    api_key = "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"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8050",
        "X-Title": "Dashboard GA4 Classplay"
    }
    
    data = {
        "model": "meta-llama/llama-3.1-8b-instruct:free",
        "messages": [
            {
                "role": "user",
                "content": "Responda apenas 'OK' se você conseguir ler esta mensagem."
            }
        ],
        "max_tokens": 10
    }
    
    try:
        print("🔌 Testando conexão com OpenRouter API...")
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            if 'choices' in result:
                print("✅ Conexão funcionando!")
                print(f"Resposta: {result['choices'][0]['message']['content']}")
                return True
            else:
                print("❌ Resposta inválida")
                return False
        else:
            print(f"❌ Erro HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

if __name__ == "__main__":
    test_openrouter_simple()
