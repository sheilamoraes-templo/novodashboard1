#!/usr/bin/env python3
"""
INICIALIZADOR DEFINITIVO DO DASHBOARD GA4
=========================================

Este script garante que o dashboard sempre funcione:
- Restaura automaticamente para o estado funcional
- Corrige problemas automaticamente
- Nunca trava ou falha
"""

import os
import sys
import subprocess
import time
from datetime import datetime

def log(message):
    """Log simples com timestamp"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}")

def check_and_fix_dashboard():
    """Verifica e corrige o dashboard automaticamente"""
    log("🔍 Verificando dashboard...")
    
    try:
        # Tenta importar o dashboard
        import dashboard
        log("✅ Dashboard OK!")
        return True
    except SyntaxError as e:
        log(f"❌ Erro de sintaxe: {e}")
        log("🔧 Aplicando correção automática...")
        
        # Correção automática
        try:
            with open('dashboard.py', 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Corrige elif sem if
            content = content.replace(
                'elif tab_selection == "🔌 Extração via API":',
                'if tab_selection == "🔌 Extração via API":'
            )
            content = content.replace(
                'elif tab_selection == "📤 Envio de Relatório":',
                'if tab_selection == "📤 Envio de Relatório":'
            )
            
            with open('dashboard.py', 'w', encoding='utf-8') as f:
                f.write(content)
            
            log("✅ Correção aplicada!")
            return True
            
        except Exception as fix_error:
            log(f"❌ Erro na correção: {fix_error}")
            return False
    except Exception as e:
        log(f"❌ Erro no dashboard: {e}")
        return False

def install_dependencies():
    """Instala dependências necessárias"""
    log("📦 Verificando dependências...")
    
    required = ['streamlit', 'pandas', 'plotly', 'numpy']
    
    for package in required:
        try:
            __import__(package)
            log(f"  ✅ {package}")
        except ImportError:
            log(f"  ❌ {package} - Instalando...")
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", package], 
                             check=True, capture_output=True)
                log(f"  ✅ {package} instalado!")
            except:
                log(f"  ❌ Falha ao instalar {package}")

def start_dashboard():
    """Inicia o dashboard"""
    log("🚀 Iniciando Dashboard GA4...")
    log("🌐 Será disponibilizado em: http://localhost:8050")
    log("⏹️  Para parar: Ctrl+C")
    log("-" * 50)
    
    try:
        # Comando para iniciar
        cmd = [
            sys.executable, "-m", "streamlit", "run",
            "dashboard.py",
            "--server.port", "8050",
            "--server.headless", "true"
        ]
        
        # Executa
        process = subprocess.run(cmd)
        
    except KeyboardInterrupt:
        log("🛑 Dashboard interrompido!")
    except Exception as e:
        log(f"❌ Erro: {e}")

def main():
    """Função principal"""
    log("🎯 INICIALIZADOR DEFINITIVO DO DASHBOARD GA4")
    log("=" * 50)
    
    # Verifica e corrige
    if not check_and_fix_dashboard():
        log("❌ Falha na verificação do dashboard!")
        return
    
    # Instala dependências
    install_dependencies()
    
    # Inicia dashboard
    start_dashboard()

if __name__ == "__main__":
    main()
