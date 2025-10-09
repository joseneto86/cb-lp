#!/usr/bin/env python3
"""
Script para baixar fotos dos deputados
"""

import requests
import csv
import os
import time

def baixar_fotos_deputados():
    """Baixa fotos dos deputados baseado no CSV"""
    
    # Criar pasta fotos
    if not os.path.exists('fotos'):
        os.makedirs('fotos')
    
    print("Lendo arquivo CSV...")
    
    # Ler CSV e baixar fotos
    with open('deputados.csv', 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        
        for i, row in enumerate(reader, 1):
            nome = row['nome']
            print(f"Processando deputado {i}: {nome}")
            
            # Buscar URL da foto na API
            try:
                # Fazer busca na API para obter URL da foto
                url_api = f"https://dadosabertos.camara.leg.br/api/v2/deputados?nome={nome.replace(' ', '%20')}"
                response = requests.get(url_api, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    if data['dados']:
                        deputado = data['dados'][0]
                        url_foto = deputado.get('urlFoto', '')
                        
                        if url_foto:
                            # Baixar foto
                            foto_response = requests.get(url_foto, timeout=10)
                            if foto_response.status_code == 200:
                                with open(f'fotos/{i}.png', 'wb') as f:
                                    f.write(foto_response.content)
                                print(f"  ✓ Foto baixada: {i}.png")
                            else:
                                print(f"  ✗ Erro ao baixar foto")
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
    
    print("Download de fotos concluído!")

if __name__ == "__main__":
    baixar_fotos_deputados()