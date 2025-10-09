#!/usr/bin/env python3
"""
Script simples para criar ZIP com CSV e fotos existentes
"""

import zipfile
import os

def criar_zip():
    """Cria arquivo ZIP com CSV e pasta de fotos"""
    print("Criando arquivo ZIP...")
    
    with zipfile.ZipFile('deputados_brasil.zip', 'w', zipfile.ZIP_DEFLATED) as zipf:
        # Adicionar arquivo CSV
        if os.path.exists('deputados.csv'):
            zipf.write('deputados.csv')
            print("  ✓ Arquivo CSV adicionado")
        else:
            print("  ✗ Arquivo CSV não encontrado")
        
        # Adicionar pasta de fotos
        fotos_count = 0
        if os.path.exists('fotos'):
            for root, dirs, files in os.walk('fotos'):
                for file in files:
                    if file.endswith('.png'):
                        file_path = os.path.join(root, file)
                        zipf.write(file_path, f'fotos/{file}')
                        fotos_count += 1
            
            print(f"  ✓ {fotos_count} fotos adicionadas")
        else:
            print("  ✗ Pasta fotos não encontrada")
    
    print(f"Arquivo ZIP criado: deputados_brasil.zip")
    print(f"Tamanho do arquivo: {os.path.getsize('deputados_brasil.zip')} bytes")

if __name__ == "__main__":
    criar_zip()