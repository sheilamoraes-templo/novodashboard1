#!/usr/bin/env python3
"""
Script Simples para Rodar Dashboard
==================================

Script direto sem verificações complexas
- Inicia o dashboard rapidamente
- Feedback básico de progresso
- Controle simples de processo
"""

import subprocess
import sys
import time
from process_manager import process_manager

def main():
    print("🚀 Iniciando Dashboard GA4...")
    print("⏳ Aguarde a inicialização...")
    print("🌐 Será disponibilizado em: http://localhost:8050")
    print("⏹️  Para parar: Ctrl+C")
    print("-" * 50)
    
    try:
        # Comando para rodar o dashboard
        cmd = "streamlit run dashboard.py --server.port 8050 --server.headless true"
        
        # Executa com controle de timeout
        success, stdout, stderr = process_manager.run_with_timeout(
            cmd,
            timeout=60,
            process_name="Dashboard",
            show_progress=True
        )
        
        if success:
            print("\n🎉 Dashboard iniciado com sucesso!")
            print("🌐 Acesse: http://localhost:8050")
            
            # Monitora o processo
            try:
                while True:
                    time.sleep(5)
                    status = process_manager.get_system_status()
                    print(f"\r💻 Status: CPU {status['cpu_usage']:.1f}% | RAM {status['memory_usage']:.1f}%", end="", flush=True)
                    
            except KeyboardInterrupt:
                print("\n🛑 Dashboard interrompido pelo usuário!")
                process_manager.kill_all_processes()
        else:
            print(f"\n❌ Erro ao executar dashboard: {stderr}")
            return False
        
    except KeyboardInterrupt:
        print("\n🛑 Dashboard interrompido pelo usuário!")
        process_manager.kill_all_processes()
    except Exception as e:
        print(f"\n💥 Erro inesperado: {e}")
        return False
    
    return True

if __name__ == "__main__":
    main()