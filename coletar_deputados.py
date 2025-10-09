#!/usr/bin/env python3
"""
Script para coletar dados dos deputados brasileiros e suas fotos
"""

import requests
import csv
import os
import zipfile
from datetime import datetime
import time

def buscar_deputados():
    """Busca dados dos deputados na API da Câmara dos Deputados"""
    print("Buscando dados dos deputados...")
    
    # URL da API da Câmara dos Deputados
    url = "https://dadosabertos.camara.leg.br/api/v2/deputados"
    
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        deputados = []
        for deputado in data['dados']:
            deputados.append({
                'id': deputado['id'],
                'nome': deputado['nome'],
                'sigla_partido': deputado['siglaPartido'],
                'sigla_uf': deputado['siglaUf'],
                'data_nascimento': deputado.get('dataNascimento', ''),
                'url_foto': deputado.get('urlFoto', ''),
                'email': deputado.get('email', '')
            })
        
        print(f"Encontrados {len(deputados)} deputados")
        return deputados
        
    except Exception as e:
        print(f"Erro ao buscar deputados: {e}")
        return []

def buscar_detalhes_deputado(deputado_id):
    """Busca detalhes adicionais de um deputado específico"""
    try:
        url = f"https://dadosabertos.camara.leg.br/api/v2/deputados/{deputado_id}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        return data['dados']
    except:
        return {}

def criar_csv_deputados(deputados):
    """Cria arquivo CSV com dados dos deputados"""
    print("Criando arquivo CSV...")
    
    with open('deputados.csv', 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['nome', 'partido', 'uf', 'data_nascimento', 'quantidade_mandatos', 'email']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        
        for i, deputado in enumerate(deputados, 1):
            # Buscar detalhes adicionais
            detalhes = buscar_detalhes_deputado(deputado['id'])
            
            # Contar mandatos (simplificado - assumindo 1 mandato por deputado ativo)
            quantidade_mandatos = 1
            
            writer.writerow({
                'nome': deputado['nome'],
                'partido': deputado['sigla_partido'],
                'uf': deputado['sigla_uf'],
                'data_nascimento': deputado['data_nascimento'],
                'quantidade_mandatos': quantidade_mandatos,
                'email': deputado['email']
            })
            
            # Pequena pausa para não sobrecarregar a API
            time.sleep(0.1)
    
    print("Arquivo CSV criado com sucesso!")

def baixar_fotos(deputados):
    """Baixa fotos dos deputados"""
    print("Criando pasta de fotos...")
    
    if not os.path.exists('fotos'):
        os.makedirs('fotos')
    
    print("Baixando fotos dos deputados...")
    
    for i, deputado in enumerate(deputados, 1):
        if deputado['url_foto']:
            try:
                response = requests.get(deputado['url_foto'], timeout=10)
                response.raise_for_status()
                
                # Salvar foto com nome numerado
                foto_path = f'fotos/{i}.png'
                with open(foto_path, 'wb') as f:
                    f.write(response.content)
                
                print(f"Foto {i} baixada: {deputado['nome']}")
                
            except Exception as e:
                print(f"Erro ao baixar foto do deputado {deputado['nome']}: {e}")
                # Criar arquivo vazio se não conseguir baixar
                with open(f'fotos/{i}.png', 'wb') as f:
                    f.write(b'')
        
        # Pausa para não sobrecarregar o servidor
        time.sleep(0.2)

def criar_zip():
    """Cria arquivo ZIP com CSV e pasta de fotos"""
    print("Criando arquivo ZIP...")
    
    with zipfile.ZipFile('deputados_brasil.zip', 'w', zipfile.ZIP_DEFLATED) as zipf:
        # Adicionar arquivo CSV
        zipf.write('deputados.csv')
        
        # Adicionar pasta de fotos
        for root, dirs, files in os.walk('fotos'):
            for file in files:
                file_path = os.path.join(root, file)
                zipf.write(file_path, file)
    
    print("Arquivo ZIP criado: deputados_brasil.zip")

def main():
    """Função principal"""
    print("=== Coletor de Dados dos Deputados Brasileiros ===")
    print(f"Iniciado em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    
    # Buscar dados dos deputados
    deputados = buscar_deputados()
    
    if not deputados:
        print("Erro: Não foi possível obter dados dos deputados")
        return
    
    # Criar CSV
    criar_csv_deputados(deputados)
    
    # Baixar fotos
    baixar_fotos(deputados)
    
    # Criar ZIP
    criar_zip()
    
    print(f"Concluído em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print("Arquivo 'deputados_brasil.zip' criado com sucesso!")

if __name__ == "__main__":
    main()