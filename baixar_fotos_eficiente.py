#!/usr/bin/env python3
import requests
import csv
import os
import time

# Criar pasta fotos
if not os.path.exists('fotos'):
    os.makedirs('fotos')

print("Baixando fotos de todos os deputados (versão eficiente)...")

# Headers para simular um navegador
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# Primeiro, buscar todos os deputados de uma vez
print("Buscando lista completa de deputados...")
url_deputados = "https://dadosabertos.camara.leg.br/api/v2/deputados"
response = requests.get(url_deputados, headers=headers, timeout=30)

if response.status_code != 200:
    print(f"Erro ao buscar deputados: {response.status_code}")
    exit(1)

deputados_api = response.json()['dados']
print(f"Encontrados {len(deputados_api)} deputados na API")

# Criar dicionário para busca rápida por nome
deputados_dict = {}
for dep in deputados_api:
    deputados_dict[dep['nome']] = dep

# Ler CSV e baixar fotos
with open('deputados.csv', 'r', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    
    total_deputados = 0
    fotos_baixadas = 0
    
    for i, row in enumerate(reader, 1):
        nome = row['nome']
        total_deputados += 1
        
        if i % 50 == 0:
            print(f"Progresso: {i}/{total_deputados} deputados processados...")
        
        try:
            # Buscar deputado no dicionário
            if nome in deputados_dict:
                deputado = deputados_dict[nome]
                url_foto = deputado.get('urlFoto', '')
                
                if url_foto:
                    # Baixar a foto
                    foto_response = requests.get(url_foto, headers=headers, timeout=10)
                    
                    if foto_response.status_code == 200:
                        content_type = foto_response.headers.get('content-type', '')
                        if 'image' in content_type:
                            with open(f'fotos/{i}.png', 'wb') as f:
                                f.write(foto_response.content)
                            fotos_baixadas += 1
                        else:
                            # Criar arquivo vazio se não for imagem
                            with open(f'fotos/{i}.png', 'wb') as f:
                                f.write(b'')
                    else:
                        # Criar arquivo vazio se erro no download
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
                
        except Exception as e:
            # Criar arquivo vazio em caso de erro
            with open(f'fotos/{i}.png', 'wb') as f:
                f.write(b'')
        
        # Pausa menor entre requisições
        time.sleep(0.1)

print(f"Download concluído!")
print(f"Total de deputados: {total_deputados}")
print(f"Fotos baixadas com sucesso: {fotos_baixadas}")
print(f"Arquivos criados na pasta fotos: {len(os.listdir('fotos'))}")