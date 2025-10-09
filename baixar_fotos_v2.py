#!/usr/bin/env python3
import requests
import csv
import os
from urllib.parse import urlparse

# Criar pasta fotos
if not os.path.exists('fotos'):
    os.makedirs('fotos')

print("Baixando fotos dos deputados...")

# Headers para simular um navegador
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# Ler CSV e baixar fotos
with open('deputados.csv', 'r', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    
    for i, row in enumerate(reader, 1):
        nome = row['nome']
        print(f"Deputado {i}: {nome}")
        
        try:
            # Buscar na API
            url = f"https://dadosabertos.camara.leg.br/api/v2/deputados?nome={nome.replace(' ', '%20')}"
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data['dados']:
                    deputado = data['dados'][0]
                    url_foto = deputado.get('urlFoto', '')
                    
                    if url_foto:
                        print(f"  URL: {url_foto}")
                        
                        # Tentar baixar a foto
                        foto_response = requests.get(url_foto, headers=headers, timeout=10)
                        print(f"  Status da foto: {foto_response.status_code}")
                        
                        if foto_response.status_code == 200:
                            # Verificar se é realmente uma imagem
                            content_type = foto_response.headers.get('content-type', '')
                            if 'image' in content_type:
                                with open(f'fotos/{i}.png', 'wb') as f:
                                    f.write(foto_response.content)
                                print(f"  ✓ Foto salva: {i}.png")
                            else:
                                print(f"  ✗ Não é uma imagem: {content_type}")
                        else:
                            print(f"  ✗ Erro HTTP: {foto_response.status_code}")
                    else:
                        print(f"  ✗ Sem URL de foto")
                else:
                    print(f"  ✗ Deputado não encontrado na API")
            else:
                print(f"  ✗ Erro na API: {response.status_code}")
                
        except Exception as e:
            print(f"  ✗ Erro: {e}")
        
        # Pausa entre requisições
        import time
        time.sleep(0.5)
        
        # Limitar a 10 deputados para teste
        if i >= 10:
            break

print("Download concluído!")