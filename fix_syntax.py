#!/usr/bin/env python3
"""
Corretor Automático de Sintaxe do Dashboard
===========================================

Este script corrige automaticamente problemas de sintaxe comuns
"""

import re

def fix_dashboard_syntax():
    """Corrige problemas de sintaxe no dashboard.py"""
    
    print("🔧 Corrigindo sintaxe do dashboard.py...")
    
    try:
        # Lê o arquivo
        with open('dashboard.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Divide em linhas
        lines = content.split('\n')
        fixed_lines = []
        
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
                    print(f"   Linha {line_num}: Convertendo elif para if")
                    fixed_lines.append(fixed_line)
                    in_if_block = True
                    if_level = 0
                    continue
            
            # Detecta elif fora do bloco if
            if line.strip().startswith('elif tab_selection == "📤 Envio de Relatório":'):
                if not in_if_block:
                    # Converte para if
                    fixed_line = line.replace('elif', 'if')
                    print(f"   Linha {line_num}: Convertendo elif para if")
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
        
        print("✅ Correção aplicada com sucesso!")
        return True
        
    except Exception as e:
        print(f"❌ Erro na correção: {e}")
        return False

if __name__ == "__main__":
    fix_dashboard_syntax()
