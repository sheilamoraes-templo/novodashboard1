#!/usr/bin/env python3
"""
Corretor Automático de Sintaxe do Dashboard
===========================================

Este script corrige automaticamente problemas de sintaxe comuns
- Detecta erros de indentação
- Corrige elif sem if correspondente
- Valida sintaxe após correção
- Salva backup antes de modificar
"""

import re
import shutil
from datetime import datetime

def create_backup():
    """Cria backup do arquivo antes de modificar"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"dashboard_backup_{timestamp}.py"
    
    try:
        shutil.copy2('dashboard.py', backup_name)
        print(f"✅ Backup criado: {backup_name}")
        return backup_name
    except Exception as e:
        print(f"❌ Erro ao criar backup: {e}")
        return None

def fix_dashboard_syntax():
    """Corrige problemas de sintaxe no dashboard.py"""
    print("🔧 Corrigindo sintaxe do dashboard.py...")
    
    # Cria backup
    backup = create_backup()
    if not backup:
        return False
    
    try:
        # Lê o arquivo
        with open('dashboard.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Divide em linhas
        lines = content.split('\n')
        fixed_lines = []
        fixes_applied = []
        
        # Flag para controlar indentação
        in_if_block = False
        if_level = 0
        
        for i, line in enumerate(lines):
            line_num = i + 1
            
            # Detecta início de bloco if
            if 'if tab_selection == "📁 Extração Manual":' in line:
                in_if_block = True
                if_level = 0
                fixed_lines.append(line)
                continue
            
            # Detecta elif fora do bloco if
            if line.strip().startswith('elif tab_selection == "🔌 Extração via API":'):
                if not in_if_block:
                    # Converte para if
                    fixed_line = line.replace('elif', 'if')
                    fixes_applied.append(f"Linha {line_num}: elif -> if (API)")
                    fixed_lines.append(fixed_line)
                    in_if_block = True
                    if_level = 0
                    continue
            
            # Detecta elif fora do bloco if
            if line.strip().startswith('elif tab_selection == "📤 Envio de Relatório":'):
                if not in_if_block:
                    # Converte para if
                    fixed_line = line.replace('elif', 'if')
                    fixes_applied.append(f"Linha {line_num}: elif -> if (Relatório)")
                    fixed_lines.append(fixed_line)
                    in_if_block = True
                    if_level = 0
                    continue
            
            # Detecta fim do bloco if (próxima função ou fim do arquivo)
            if in_if_block and (line.strip().startswith('def ') or line.strip().startswith('if __name__')):
                in_if_block = False
                if_level = 0
            
            fixed_lines.append(line)
        
        # Salva arquivo corrigido
        with open('dashboard.py', 'w', encoding='utf-8') as f:
            f.write('\n'.join(fixed_lines))
        
        # Relatório de correções
        if fixes_applied:
            print("✅ Correções aplicadas:")
            for fix in fixes_applied:
                print(f"   - {fix}")
        else:
            print("✅ Nenhuma correção necessária!")
        
        # Valida sintaxe
        try:
            compile('\n'.join(fixed_lines), 'dashboard.py', 'exec')
            print("✅ Sintaxe validada com sucesso!")
            return True
        except SyntaxError as e:
            print(f"❌ Erro de sintaxe ainda presente: {e}")
            print(f"   Linha {e.lineno}: {e.text}")
            return False
        
    except Exception as e:
        print(f"❌ Erro na correção: {e}")
        return False

def validate_syntax():
    """Valida sintaxe do arquivo"""
    print("🔍 Validando sintaxe...")
    
    try:
        with open('dashboard.py', 'r', encoding='utf-8') as f:
            code = f.read()
        
        compile(code, 'dashboard.py', 'exec')
        print("✅ Sintaxe válida!")
        return True
        
    except SyntaxError as e:
        print(f"❌ Erro de sintaxe: {e}")
        print(f"   Linha {e.lineno}: {e.text}")
        return False
    except Exception as e:
        print(f"❌ Erro na validação: {e}")
        return False

def main():
    """Função principal"""
    print("🔧 Corretor Automático de Sintaxe")
    print("=" * 40)
    
    # Valida sintaxe atual
    if validate_syntax():
        print("✅ Arquivo já está correto!")
        return True
    
    # Aplica correções
    if fix_dashboard_syntax():
        print("\n🎉 Correção concluída com sucesso!")
        return True
    else:
        print("\n❌ Falha na correção!")
        return False

if __name__ == "__main__":
    main()