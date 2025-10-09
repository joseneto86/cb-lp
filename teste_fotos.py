#!/usr/bin/env python3
"""
Script de teste para baixar algumas fotos dos deputados
"""

import requests
import csv
import os
import time

def baixar_primeiras_fotos():
    """Baixa as primeiras 10 fotos dos deputados"""
    
    # Criar pasta fotos
    if not os.path.exists('fotos'):
        os.makedirs('fotos')
    
    print("Lendo arquivo CSV...")
    
    # Ler CSV e baixar apenas as primeiras 10 fotos
    with open('deputados.csv', 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        
        count = 0
        for i, row in enumerate(reader, 1):
            if count >= 10:  # Limitar a 10 fotos para teste
                break
                
            nome = row['nome']
            print(f"Processando deputado {i}: {nome}")
            
            try:
                # Buscar URL da foto na API
                url_api = f"https://dadosabertos.camara.leg.br/api/v2/deputados?nome={nome.replace(' ', '%20')}"
                print(f"  Buscando: {url_api}")
                
                response = requests.get(url_api, timeout=10)
                print(f"  Status: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"  Dados recebidos: {len(data.get('dados', []))} deputados")
                    
                    if data['dados']:
                        deputado = data['dados'][0]
                        url_foto = deputado.get('urlFoto', '')
                        print(f"  URL da foto: {url_foto}")
                        
                        if url_foto:
                            # Baixar foto
                            print(f"  Baixando foto...")
                            foto_response = requests.get(url_foto, timeout=10)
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
    baixar_primeiras_fotos()