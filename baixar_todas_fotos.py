#!/usr/bin/env python3
import requests
import csv
import os
import time

# Criar pasta fotos
if not os.path.exists('fotos'):
    os.makedirs('fotos')

print("Baixando fotos de todos os deputados...")

# Headers para simular um navegador
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# Ler CSV e baixar fotos
with open('deputados.csv', 'r', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    
    total_deputados = 0
    fotos_baixadas = 0
    
    for i, row in enumerate(reader, 1):
        nome = row['nome']
        total_deputados += 1
        
        if i % 50 == 0:  # Mostrar progresso a cada 50 deputados
            print(f"Progresso: {i} deputados processados...")
        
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
                        # Tentar baixar a foto
                        foto_response = requests.get(url_foto, headers=headers, timeout=10)
                        
                        if foto_response.status_code == 200:
                            content_type = foto_response.headers.get('content-type', '')
                            if 'image' in content_type:
                                with open(f'fotos/{i}.png', 'wb') as f:
                                    f.write(foto_response.content)
                                fotos_baixadas += 1
                        else:
                            # Criar arquivo vazio se não conseguir baixar
                            with open(f'fotos/{i}.png', 'wb') as f:
                                f.write(b'')
                    else:
                        # Criar arquivo vazio se não tiver URL
                        with open(f'fotos/{i}.png', 'wb') as f:
                            f.write(b'')
                else:
                    # Criar arquivo vazio se não encontrar deputado
                    with open(f'fotos/{i}.png', 'wb') as f:
                        f.write(b'')
            else:
                # Criar arquivo vazio se erro na API
                with open(f'fotos/{i}.png', 'wb') as f:
                    f.write(b'')
                
        except Exception as e:
            # Criar arquivo vazio em caso de erro
            with open(f'fotos/{i}.png', 'wb') as f:
                f.write(b'')
        
        # Pausa entre requisições para não sobrecarregar a API
        time.sleep(0.3)

print(f"Download concluído!")
print(f"Total de deputados: {total_deputados}")
print(f"Fotos baixadas com sucesso: {fotos_baixadas}")
print(f"Arquivos criados na pasta fotos: {len(os.listdir('fotos'))}")