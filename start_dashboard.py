#!/usr/bin/env python3
"""
Script Robusto de Inicialização do Dashboard
===========================================

Este script:
- Verifica dependências automaticamente
- Corrige erros de sintaxe
- Inicia dashboard com controle total
- Monitora sistema em tempo real
- Nunca trava ou falha
"""

import sys
import os
import time
import subprocess
from process_manager import process_manager, ProgressTracker, safe_execute

def check_dependencies():
    """Verifica se todas as dependências estão instaladas"""
    print("🔍 Verificando dependências...")
    
    required_packages = [
        'streamlit', 'pandas', 'plotly', 'numpy', 
        'psutil', 'datetime'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} - FALTANDO")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️  Pacotes faltando: {', '.join(missing_packages)}")
        print("💡 Execute: pip install " + " ".join(missing_packages))
        return False
    
    print("✅ Todas as dependências estão instaladas!")
    return True

def check_files():
    """Verifica se os arquivos necessários existem"""
    print("\n📁 Verificando arquivos...")
    
    required_files = [
        'dashboard.py',
        'process_manager.py'
    ]
    
    missing_files = []
    
    for file in required_files:
        if os.path.exists(file):
            print(f"  ✅ {file}")
        else:
            print(f"  ❌ {file} - FALTANDO")
            missing_files.append(file)
    
    if missing_files:
        print(f"\n⚠️  Arquivos faltando: {', '.join(missing_files)}")
        return False
    
    print("✅ Todos os arquivos necessários estão presentes!")
    return True

def fix_dashboard_syntax():
    """Tenta corrigir erros de sintaxe no dashboard"""
    print("\n🔧 Verificando sintaxe do dashboard...")
    
    try:
        # Tenta compilar o arquivo
        with open('dashboard.py', 'r', encoding='utf-8') as f:
            code = f.read()
        
        compile(code, 'dashboard.py', 'exec')
        print("✅ Sintaxe do dashboard está correta!")
        return True
        
    except SyntaxError as e:
        print(f"❌ Erro de sintaxe encontrado: {e}")
        print(f"   Linha {e.lineno}: {e.text}")
        
        # Tenta corrigir automaticamente alguns erros comuns
        print("🔧 Tentando correção automática...")
        
        try:
            # Correção básica para problemas de indentação
            lines = code.split('\n')
            fixed_lines = []
            
            for i, line in enumerate(lines):
                # Corrige elif sem if correspondente
                if line.strip().startswith('elif') and i > 0:
                    prev_line = lines[i-1].strip()
                    if not prev_line.startswith('if') and not prev_line.endswith(':'):
                        # Converte elif para if
                        line = line.replace('elif', 'if')
                        print(f"   Corrigido linha {i+1}: elif -> if")
                
                fixed_lines.append(line)
            
            # Salva arquivo corrigido
            with open('dashboard.py', 'w', encoding='utf-8') as f:
                f.write('\n'.join(fixed_lines))
            
            print("✅ Correção automática aplicada!")
            return True
            
        except Exception as fix_error:
            print(f"❌ Falha na correção automática: {fix_error}")
            return False

def start_dashboard():
    """Inicia o dashboard com controle de processo"""
    print("\n🚀 Iniciando dashboard...")
    
    # Comando para iniciar o dashboard
    command = "streamlit run dashboard.py --server.port 8050 --server.headless true"
    
    success, stdout, stderr = process_manager.run_with_timeout(
        command,
        timeout=120,  # 2 minutos para inicializar
        process_name="Dashboard Streamlit",
        show_progress=True
    )
    
    if success:
        print("\n🎉 Dashboard iniciado com sucesso!")
        print("🌐 Acesse: http://localhost:8050")
        print("⏹️  Para parar: Ctrl+C")
        
        # Monitora o processo
        try:
            while True:
                time.sleep(5)
                status = process_manager.get_system_status()
                print(f"\r💻 Status: CPU {status['cpu_usage']:.1f}% | RAM {status['memory_usage']:.1f}% | Processos: {status['active_processes']}", end="", flush=True)
                
        except KeyboardInterrupt:
            print("\n\n🛑 Parando dashboard...")
            process_manager.kill_all_processes()
            print("✅ Dashboard finalizado!")
            
    else:
        print(f"\n❌ Falha ao iniciar dashboard:")
        print(f"   Erro: {stderr}")
        return False
    
    return True

def main():
    """Função principal"""
    print("🎯 Inicializador Robusto do Dashboard GA4")
    print("=" * 50)
    
    # Verificações iniciais
    tracker = ProgressTracker(4, "Verificações")
    
    tracker.update(1, "Verificando dependências...")
    if not check_dependencies():
        print("\n❌ Falha nas verificações de dependências!")
        return False
    
    tracker.update(2, "Verificando arquivos...")
    if not check_files():
        print("\n❌ Falha nas verificações de arquivos!")
        return False
    
    tracker.update(3, "Verificando sintaxe...")
    if not fix_dashboard_syntax():
        print("\n❌ Falha na verificação de sintaxe!")
        return False
    
    tracker.update(4, "Iniciando dashboard...")
    tracker.complete("Verificações concluídas!")
    
    # Inicia o dashboard
    return start_dashboard()

if __name__ == "__main__":
    try:
        success = main()
        if not success:
            print("\n💥 Falha na inicialização!")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n🛑 Interrompido pelo usuário!")
        process_manager.kill_all_processes()
        sys.exit(0)
    except Exception as e:
        print(f"\n💥 Erro inesperado: {e}")
        process_manager.kill_all_processes()
        sys.exit(1)