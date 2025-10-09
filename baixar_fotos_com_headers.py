#!/usr/bin/env python3
"""
Script para baixar fotos dos deputados com headers de navegador
"""

import requests
import csv
import os
import time

def baixar_fotos_com_headers():
    """Baixa fotos dos deputados usando headers de navegador"""
    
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
        
        count = 0
        for i, row in enumerate(reader, 1):
            if count >= 20:  # Limitar a 20 fotos para teste
                break
                
            nome = row['nome']
            print(f"Processando deputado {i}: {nome}")
            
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
                            print(f"  Tentando baixar: {url_foto}")
                            
                            # Baixar foto com headers
                            foto_response = requests.get(url_foto, headers=headers, timeout=15)
                            print(f"  Status da foto: {foto_response.status_code}")
                            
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
            time.sleep(1)
    
    print(f"Download concluído! {count} fotos baixadas.")

if __name__ == "__main__":
    baixar_fotos_com_headers()