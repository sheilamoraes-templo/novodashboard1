#!/usr/bin/env python3
"""
Sistema Completo de Gerenciamento de Processos com Timeout
=========================================================

Este módulo fornece:
- Controle de timeout para operações
- Feedback de progresso em tempo real
- Gerenciamento robusto de erros
- Prevenção de travamentos
- Monitoramento de sistema
- Logs detalhados
"""

import time
import threading
import signal
import sys
import os
from datetime import datetime
from typing import Callable, Any, Optional, Dict, Tuple
import subprocess
import psutil
import atexit

class ProcessManager:
    """Gerenciador de processos com timeout e feedback"""
    
    def __init__(self, timeout: int = 30, verbose: bool = True):
        self.timeout = timeout
        self.verbose = verbose
        self.active_processes: Dict[str, subprocess.Popen] = {}
        self.process_status: Dict[str, str] = {}
        self.start_time = time.time()
        
    def log(self, message: str, level: str = "INFO"):
        """Log com timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {level}: {message}")
        
    def run_with_timeout(self, 
                        command: str, 
                        timeout: Optional[int] = None,
                        process_name: str = "processo",
                        show_progress: bool = True) -> Tuple[bool, str, str]:
        """
        Executa comando com timeout e feedback
        
        Returns:
            (success, stdout, stderr)
        """
        timeout = timeout or self.timeout
        process_id = f"{process_name}_{int(time.time())}"
        
        self.log(f"🚀 Iniciando {process_name}...")
        
        try:
            # Inicia o processo
            process = subprocess.Popen(
                command,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            
            self.active_processes[process_id] = process
            self.process_status[process_id] = "running"
            
            if show_progress:
                self._start_progress_monitor(process_id, process_name)
            
            # Aguarda o processo com timeout
            try:
                stdout, stderr = process.communicate(timeout=timeout)
                
                if process.returncode == 0:
                    self.log(f"✅ {process_name} concluído com sucesso!")
                    return True, stdout, stderr
                else:
                    self.log(f"❌ {process_name} falhou (código: {process.returncode})", "ERROR")
                    return False, stdout, stderr
                    
            except subprocess.TimeoutExpired:
                self.log(f"⏰ {process_name} excedeu timeout de {timeout}s", "WARNING")
                process.kill()
                process.wait()
                return False, "", "Timeout exceeded"
                
        except Exception as e:
            self.log(f"💥 Erro ao executar {process_name}: {e}", "ERROR")
            return False, "", str(e)
            
        finally:
            # Limpa registros
            if process_id in self.active_processes:
                del self.active_processes[process_id]
            if process_id in self.process_status:
                del self.process_status[process_id]
    
    def _start_progress_monitor(self, process_id: str, process_name: str):
        """Monitora progresso do processo"""
        def monitor():
            start_time = time.time()
            dots = 0
            
            while process_id in self.active_processes:
                elapsed = int(time.time() - start_time)
                dots = (dots + 1) % 4
                progress = "." * dots + " " * (3 - dots)
                
                print(f"\r🔄 {process_name} executando{progress} ({elapsed}s)", end="", flush=True)
                time.sleep(0.5)
            
            print()  # Nova linha após o progresso
            
        thread = threading.Thread(target=monitor, daemon=True)
        thread.start()
    
    def kill_all_processes(self):
        """Mata todos os processos ativos"""
        self.log("🛑 Finalizando todos os processos ativos...")
        
        for process_id, process in self.active_processes.items():
            try:
                if process.poll() is None:  # Processo ainda rodando
                    process.kill()
                    self.log(f"🔪 Processo {process_id} finalizado")
            except Exception as e:
                self.log(f"Erro ao finalizar {process_id}: {e}", "ERROR")
        
        self.active_processes.clear()
        self.process_status.clear()
    
    def get_system_status(self) -> Dict[str, Any]:
        """Retorna status do sistema"""
        return {
            "active_processes": len(self.active_processes),
            "memory_usage": psutil.virtual_memory().percent,
            "cpu_usage": psutil.cpu_percent(),
            "uptime": time.time() - self.start_time,
            "timestamp": datetime.now().isoformat()
        }

class TimeoutManager:
    """Gerenciador de timeout para funções"""
    
    def __init__(self, default_timeout: int = 30):
        self.default_timeout = default_timeout
        
    def timeout_wrapper(self, func: Callable, timeout: Optional[int] = None, *args, **kwargs):
        """Wrapper para executar função com timeout"""
        timeout = timeout or self.default_timeout
        
        def target():
            return func(*args, **kwargs)
        
        result = [None]
        exception = [None]
        
        def wrapper():
            try:
                result[0] = target()
            except Exception as e:
                exception[0] = e
        
        thread = threading.Thread(target=wrapper)
        thread.daemon = True
        thread.start()
        thread.join(timeout)
        
        if thread.is_alive():
            raise TimeoutError(f"Função {func.__name__} excedeu timeout de {timeout}s")
        
        if exception[0]:
            raise exception[0]
            
        return result[0]

class ProgressTracker:
    """Rastreador de progresso para operações longas"""
    
    def __init__(self, total_steps: int, operation_name: str = "Operação"):
        self.total_steps = total_steps
        self.current_step = 0
        self.operation_name = operation_name
        self.start_time = time.time()
        
    def update(self, step: int, message: str = ""):
        """Atualiza progresso"""
        self.current_step = step
        elapsed = time.time() - self.start_time
        percentage = (step / self.total_steps) * 100
        
        # Barra de progresso visual
        bar_length = 30
        filled_length = int(bar_length * step // self.total_steps)
        bar = "█" * filled_length + "░" * (bar_length - filled_length)
        
        print(f"\r🔄 {self.operation_name}: [{bar}] {percentage:.1f}% ({step}/{self.total_steps}) {message}", 
              end="", flush=True)
        
        if step == self.total_steps:
            print()  # Nova linha quando completo
    
    def complete(self, message: str = "Concluído!"):
        """Marca operação como completa"""
        elapsed = time.time() - self.start_time
        print(f"\n✅ {self.operation_name}: {message} (tempo: {elapsed:.1f}s)")

# Instância global do gerenciador
process_manager = ProcessManager(timeout=60, verbose=True)
timeout_manager = TimeoutManager(default_timeout=30)

def safe_execute(func: Callable, *args, timeout: int = 30, **kwargs):
    """Executa função com timeout e tratamento de erro"""
    try:
        return timeout_manager.timeout_wrapper(func, timeout, *args, **kwargs)
    except TimeoutError as e:
        process_manager.log(f"⏰ Timeout: {e}", "WARNING")
        return None
    except Exception as e:
        process_manager.log(f"💥 Erro: {e}", "ERROR")
        return None

def cleanup_on_exit():
    """Limpeza ao sair"""
    process_manager.kill_all_processes()

# Registra cleanup ao sair
atexit.register(cleanup_on_exit)

if __name__ == "__main__":
    # Teste do sistema
    print("🧪 Testando sistema de gerenciamento...")
    
    # Teste de comando simples
    success, stdout, stderr = process_manager.run_with_timeout(
        "echo 'Teste de comando'", 
        timeout=5,
        process_name="teste"
    )
    
    print(f"Resultado: {success}")
    print(f"Output: {stdout}")
    
    # Teste de progresso
    tracker = ProgressTracker(10, "Teste de Progresso")
    for i in range(11):
        tracker.update(i, f"Passo {i}")
        time.sleep(0.1)
    tracker.complete("Teste finalizado!")
    
    # Teste de status do sistema
    status = process_manager.get_system_status()
    print(f"\n📊 Status do Sistema:")
    print(f"   CPU: {status['cpu_usage']:.1f}%")
    print(f"   RAM: {status['memory_usage']:.1f}%")
    print(f"   Processos: {status['active_processes']}")
    print(f"   Uptime: {status['uptime']:.1f}s")
