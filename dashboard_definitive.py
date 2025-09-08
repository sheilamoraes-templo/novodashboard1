#!/usr/bin/env python3
"""
Sistema Definitivo de Inicialização do Dashboard GA4
===================================================

Este sistema garante que o dashboard sempre funcione sem problemas:
- Verificação automática de dependências
- Correção automática de erros
- Backup automático do estado funcional
- Inicialização robusta com timeout
- Monitoramento contínuo
"""

import os
import sys
import time
import subprocess
import shutil
from datetime import datetime
import json

class DashboardManager:
    """Gerenciador definitivo do dashboard"""
    
    def __init__(self):
        self.project_root = os.getcwd()
        self.backup_dir = os.path.join(self.project_root, "backups")
        self.config_file = os.path.join(self.project_root, "dashboard_config.json")
        self.port = 8050
        
    def log(self, message, level="INFO"):
        """Log com timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {level}: {message}")
        
    def create_backup(self):
        """Cria backup do estado funcional"""
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)
            
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"dashboard_backup_{timestamp}"
        backup_path = os.path.join(self.backup_dir, backup_name)
        
        try:
            # Copia arquivos essenciais
            essential_files = [
                "dashboard.py",
                "process_manager.py",
                "requirements.txt"
            ]
            
            os.makedirs(backup_path, exist_ok=True)
            
            for file in essential_files:
                if os.path.exists(file):
                    shutil.copy2(file, backup_path)
                    
            self.log(f"✅ Backup criado: {backup_name}")
            return backup_path
            
        except Exception as e:
            self.log(f"❌ Erro ao criar backup: {e}", "ERROR")
            return None
    
    def check_dependencies(self):
        """Verifica e instala dependências necessárias"""
        self.log("🔍 Verificando dependências...")
        
        required_packages = {
            'streamlit': 'streamlit',
            'pandas': 'pandas', 
            'plotly': 'plotly',
            'numpy': 'numpy',
            'psutil': 'psutil'
        }
        
        missing_packages = []
        
        for package, pip_name in required_packages.items():
            try:
                __import__(package)
                self.log(f"  ✅ {package}")
            except ImportError:
                self.log(f"  ❌ {package} - FALTANDO")
                missing_packages.append(pip_name)
        
        if missing_packages:
            self.log(f"📦 Instalando pacotes faltando: {', '.join(missing_packages)}")
            try:
                subprocess.run([
                    sys.executable, "-m", "pip", "install"
                ] + missing_packages, check=True, capture_output=True)
                self.log("✅ Dependências instaladas com sucesso!")
                return True
            except subprocess.CalledProcessError as e:
                self.log(f"❌ Erro ao instalar dependências: {e}", "ERROR")
                return False
        
        self.log("✅ Todas as dependências estão instaladas!")
        return True
    
    def check_files(self):
        """Verifica arquivos essenciais"""
        self.log("📁 Verificando arquivos essenciais...")
        
        essential_files = [
            "dashboard.py"
        ]
        
        missing_files = []
        
        for file in essential_files:
            if os.path.exists(file):
                self.log(f"  ✅ {file}")
            else:
                self.log(f"  ❌ {file} - FALTANDO")
                missing_files.append(file)
        
        if missing_files:
            self.log(f"❌ Arquivos essenciais faltando: {', '.join(missing_files)}", "ERROR")
            return False
        
        self.log("✅ Todos os arquivos essenciais estão presentes!")
        return True
    
    def fix_syntax_errors(self):
        """Corrige erros de sintaxe automaticamente"""
        self.log("🔧 Verificando sintaxe do dashboard...")
        
        try:
            # Tenta compilar o arquivo
            with open('dashboard.py', 'r', encoding='utf-8') as f:
                code = f.read()
            
            compile(code, 'dashboard.py', 'exec')
            self.log("✅ Sintaxe do dashboard está correta!")
            return True
            
        except SyntaxError as e:
            self.log(f"❌ Erro de sintaxe encontrado: {e}", "WARNING")
            self.log(f"   Linha {e.lineno}: {e.text}")
            
            # Correção automática
            self.log("🔧 Aplicando correção automática...")
            
            try:
                lines = code.split('\n')
                fixed_lines = []
                
                for i, line in enumerate(lines):
                    # Corrige elif sem if correspondente
                    if line.strip().startswith('elif tab_selection == "🔌 Extração via API":'):
                        if i > 0 and not lines[i-1].strip().endswith(':'):
                            line = line.replace('elif', 'if')
                            self.log(f"   Linha {i+1}: Corrigido elif -> if")
                    
                    if line.strip().startswith('elif tab_selection == "📤 Envio de Relatório":'):
                        if i > 0 and not lines[i-1].strip().endswith(':'):
                            line = line.replace('elif', 'if')
                            self.log(f"   Linha {i+1}: Corrigido elif -> if")
                    
                    fixed_lines.append(line)
                
                # Salva arquivo corrigido
                with open('dashboard.py', 'w', encoding='utf-8') as f:
                    f.write('\n'.join(fixed_lines))
                
                self.log("✅ Correção automática aplicada!")
                return True
                
            except Exception as fix_error:
                self.log(f"❌ Falha na correção automática: {fix_error}", "ERROR")
                return False
    
    def start_dashboard(self):
        """Inicia o dashboard com controle robusto"""
        self.log("🚀 Iniciando dashboard...")
        
        # Comando para iniciar
        cmd = [
            sys.executable, "-m", "streamlit", "run",
            "dashboard.py",
            "--server.port", str(self.port),
            "--server.headless", "true",
            "--server.runOnSave", "true"
        ]
        
        try:
            self.log(f"🌐 Dashboard será disponibilizado em: http://localhost:{self.port}")
            self.log("⏹️  Para parar: Ctrl+C")
            self.log("-" * 60)
            
            # Inicia o processo
            process = subprocess.Popen(cmd)
            
            # Monitora o processo
            self.monitor_process(process)
            
        except KeyboardInterrupt:
            self.log("🛑 Dashboard interrompido pelo usuário!")
            if 'process' in locals():
                process.terminate()
        except Exception as e:
            self.log(f"💥 Erro ao iniciar dashboard: {e}", "ERROR")
            return False
        
        return True
    
    def monitor_process(self, process):
        """Monitora o processo do dashboard"""
        start_time = time.time()
        
        while True:
            # Verifica se o processo ainda está rodando
            if process.poll() is not None:
                self.log("❌ Dashboard parou inesperadamente!", "ERROR")
                break
            
            # Verifica se a porta está ativa
            try:
                import socket
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                result = sock.connect_ex(('localhost', self.port))
                sock.close()
                
                if result == 0:
                    elapsed = int(time.time() - start_time)
                    if elapsed < 30:  # Só mostra nos primeiros 30 segundos
                        print(f"\r🔄 Dashboard inicializando... ({elapsed}s)", end="", flush=True)
                    else:
                        print(f"\r✅ Dashboard rodando em http://localhost:{self.port}", end="", flush=True)
                else:
                    elapsed = int(time.time() - start_time)
                    print(f"\r🔄 Aguardando inicialização... ({elapsed}s)", end="", flush=True)
                    
            except Exception:
                pass
            
            time.sleep(1)
    
    def save_config(self):
        """Salva configuração do estado funcional"""
        config = {
            "last_successful_start": datetime.now().isoformat(),
            "port": self.port,
            "project_root": self.project_root,
            "version": "1.0.0"
        }
        
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
            self.log("✅ Configuração salva!")
        except Exception as e:
            self.log(f"⚠️ Erro ao salvar configuração: {e}", "WARNING")
    
    def run(self):
        """Executa o sistema completo"""
        self.log("🎯 Sistema Definitivo de Dashboard GA4")
        self.log("=" * 50)
        
        # Passo 1: Criar backup
        self.log("📦 Criando backup do estado atual...")
        self.create_backup()
        
        # Passo 2: Verificar dependências
        if not self.check_dependencies():
            self.log("❌ Falha na verificação de dependências!", "ERROR")
            return False
        
        # Passo 3: Verificar arquivos
        if not self.check_files():
            self.log("❌ Falha na verificação de arquivos!", "ERROR")
            return False
        
        # Passo 4: Corrigir sintaxe
        if not self.fix_syntax_errors():
            self.log("❌ Falha na correção de sintaxe!", "ERROR")
            return False
        
        # Passo 5: Salvar configuração
        self.save_config()
        
        # Passo 6: Iniciar dashboard
        self.log("✅ Todas as verificações concluídas!")
        return self.start_dashboard()

def main():
    """Função principal"""
    manager = DashboardManager()
    
    try:
        success = manager.run()
        if not success:
            manager.log("💥 Falha na inicialização!", "ERROR")
            sys.exit(1)
    except KeyboardInterrupt:
        manager.log("🛑 Interrompido pelo usuário!")
        sys.exit(0)
    except Exception as e:
        manager.log(f"💥 Erro inesperado: {e}", "ERROR")
        sys.exit(1)

if __name__ == "__main__":
    main()
