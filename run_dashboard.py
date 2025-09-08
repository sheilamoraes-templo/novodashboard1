#!/usr/bin/env python3
"""
Script Simples para Rodar Dashboard
==================================

Script direto sem verificações complexas
"""

import subprocess
import sys
import time

def main():
    print("🚀 Iniciando Dashboard GA4...")
    print("⏳ Aguarde a inicialização...")
    print("🌐 Será disponibilizado em: http://localhost:8050")
    print("⏹️  Para parar: Ctrl+C")
    print("-" * 50)
    
    try:
        # Comando para rodar o dashboard
        cmd = [
            sys.executable, "-m", "streamlit", "run", 
            "dashboard.py", 
            "--server.port", "8050",
            "--server.headless", "true"
        ]
        
        # Executa o comando
        process = subprocess.run(cmd, check=True)
        
    except KeyboardInterrupt:
        print("\n🛑 Dashboard interrompido pelo usuário!")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Erro ao executar dashboard: {e}")
        return False
    except Exception as e:
        print(f"\n💥 Erro inesperado: {e}")
        return False
    
    return True

if __name__ == "__main__":
    main()
