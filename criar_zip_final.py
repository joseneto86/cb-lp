#!/usr/bin/env python3
"""
Script final para baixar todas as fotos e criar o arquivo ZIP
"""

import requests
import csv
import os
import time
import zipfile

def baixar_todas_fotos():
    """Baixa todas as fotos dos deputados"""
    
    # Criar pasta fotos
    if not os.path.exists('fotos'):
        os.makedirs('fotos')
    
    # Headers para simular um navegador
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
        'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }
    
    print("Lendo arquivo CSV...")
    
    # Ler CSV e baixar fotos
    with open('deputados.csv', 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        deputados = list(reader)
    
    print(f"Total de deputados: {len(deputados)}")
    print("Iniciando download das fotos...")
    
    count = 0
    for i, row in enumerate(deputados, 1):
        nome = row['nome']
        print(f"Processando deputado {i}/{len(deputados)}: {nome}")
        
        try:
            # Buscar URL da foto na API
            url_api = f"https://dadosabertos.camara.leg.br/api/v2/deputados?nome={nome.replace(' ', '%20')}"
            response = requests.get(url_api, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if data['dados']:
                    deputado = data['dados'][0]
                    url_foto = deputado.get('urlFoto', '')
                    
                    if url_foto:
                        # Baixar foto com headers
                        foto_response = requests.get(url_foto, headers=headers, timeout=15)
                        
                        if foto_response.status_code == 200:
                            with open(f'fotos/{i}.png', 'wb') as f:
                                f.write(foto_response.content)
                            print(f"  ✓ Foto baixada: {i}.png")
                            count += 1
                        else:
                            print(f"  ✗ Erro ao baixar foto: {foto_response.status_code}")
                    else:
                        print(f"  ✗ URL da foto não encontrada")
                else:
                    print(f"  ✗ Deputado não encontrado na API")
            else:
                print(f"  ✗ Erro na API: {response.status_code}")
                
        except Exception as e:
            print(f"  ✗ Erro: {e}")
        
        # Pausa para não sobrecarregar a API
        time.sleep(0.5)
    
    print(f"Download concluído! {count} fotos baixadas de {len(deputados)} deputados.")

def criar_zip():
    """Cria arquivo ZIP com CSV e pasta de fotos"""
    print("Criando arquivo ZIP...")
    
    with zipfile.ZipFile('deputados_brasil.zip', 'w', zipfile.ZIP_DEFLATED) as zipf:
        # Adicionar arquivo CSV
        zipf.write('deputados.csv')
        print("  ✓ Arquivo CSV adicionado")
        
        # Adicionar pasta de fotos
        fotos_count = 0
        for root, dirs, files in os.walk('fotos'):
            for file in files:
                if file.endswith('.png'):
                    file_path = os.path.join(root, file)
                    zipf.write(file_path, f'fotos/{file}')
                    fotos_count += 1
        
        print(f"  ✓ {fotos_count} fotos adicionadas")
    
    print("Arquivo ZIP criado: deputados_brasil.zip")

def main():
    """Função principal"""
    print("=== Criador de ZIP dos Deputados Brasileiros ===")
    
    # Baixar todas as fotos
    baixar_todas_fotos()
    
    # Criar ZIP
    criar_zip()
    
    print("Processo concluído com sucesso!")

if __name__ == "__main__":
    main()