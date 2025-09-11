#!/usr/bin/env python3
"""
Teste do Sistema de Rate Limiting
=================================

Verifica se o controle de velocidade e quantidade por segundo está funcionando corretamente.
"""

import time
from datetime import datetime
from openrouter_rate_limiter import initialize_openrouter

def test_rate_limiting():
    """Testa o sistema de rate limiting"""
    
    print("🧪 TESTE DO SISTEMA DE RATE LIMITING")
    print("=" * 50)
    
    # Chave API configurada
    api_key = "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"
    
    # Inicializa cliente
    client = initialize_openrouter(api_key)
    
    print(f"📊 Configurações:")
    print(f"   - Máximo de requisições por minuto: {client.max_requests_per_minute}")
    print(f"   - Delay entre requisições: {client.delay_between_requests}s")
    print(f"   - Timeout padrão: 30s")
    print()
    
    # Teste 1: Verificar se pode fazer requisição
    print("🔍 Teste 1: Verificação de Rate Limit")
    can_request = client._can_make_request()
    print(f"   Pode fazer requisição: {can_request}")
    
    # Teste 2: Estatísticas iniciais
    print("\n📈 Teste 2: Estatísticas Iniciais")
    stats = client.get_stats()
    print(f"   Total de requisições: {stats['total_requests']}")
    print(f"   Requisições bem-sucedidas: {stats['successful_requests']}")
    print(f"   Requisições que falharam: {stats['failed_requests']}")
    print(f"   Requisições rate limited: {stats['rate_limited_requests']}")
    print(f"   Requisições no último minuto: {stats['requests_in_last_minute']}")
    
    # Teste 3: Simular múltiplas requisições
    print("\n🚀 Teste 3: Simulação de Múltiplas Requisições")
    print("   Fazendo 5 requisições de teste...")
    
    for i in range(5):
        print(f"\n   Requisição {i+1}/5:")
        start_time = time.time()
        
        # Testa conexão
        success = client.test_connection()
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"   - Sucesso: {success}")
        print(f"   - Duração: {duration:.2f}s")
        
        # Mostra estatísticas atualizadas
        stats = client.get_stats()
        print(f"   - Total de requisições: {stats['total_requests']}")
        print(f"   - Rate limited: {stats['rate_limited_requests']}")
        print(f"   - Pode fazer próxima: {stats['can_make_request']}")
        
        # Aguarda um pouco entre requisições
        if i < 4:  # Não aguarda após a última
            print(f"   - Aguardando {client.delay_between_requests}s...")
            time.sleep(client.delay_between_requests)
    
    # Teste 4: Estatísticas finais
    print("\n📊 Teste 4: Estatísticas Finais")
    final_stats = client.get_stats()
    print(f"   Total de requisições: {final_stats['total_requests']}")
    print(f"   Requisições bem-sucedidas: {final_stats['successful_requests']}")
    print(f"   Requisições que falharam: {final_stats['failed_requests']}")
    print(f"   Requisições rate limited: {final_stats['rate_limited_requests']}")
    print(f"   Requisições no último minuto: {final_stats['requests_in_last_minute']}")
    print(f"   Pode fazer nova requisição: {final_stats['can_make_request']}")
    
    # Teste 5: Verificar logs
    print("\n📝 Teste 5: Verificação de Logs")
    try:
        with open('openrouter_api.log', 'r', encoding='utf-8') as f:
            logs = f.readlines()
            print(f"   Total de linhas de log: {len(logs)}")
            print("   Últimas 3 linhas de log:")
            for line in logs[-3:]:
                print(f"     {line.strip()}")
    except FileNotFoundError:
        print("   Arquivo de log não encontrado")
    
    print("\n✅ Teste de Rate Limiting concluído!")
    
    # Resumo do funcionamento
    print("\n🎯 RESUMO DO FUNCIONAMENTO:")
    if final_stats['rate_limited_requests'] > 0:
        print("   ✅ Rate limiting funcionando - requisições foram limitadas")
    else:
        print("   ⚠️ Rate limiting não foi ativado - pode ser necessário mais requisições")
    
    if final_stats['total_requests'] > 0:
        print("   ✅ Sistema de requisições funcionando")
    else:
        print("   ❌ Nenhuma requisição foi feita")
    
    success_rate = (final_stats['successful_requests'] / final_stats['total_requests'] * 100) if final_stats['total_requests'] > 0 else 0
    print(f"   📊 Taxa de sucesso: {success_rate:.1f}%")

if __name__ == "__main__":
    test_rate_limiting()
