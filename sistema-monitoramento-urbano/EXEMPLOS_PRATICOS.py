"""
EXEMPLOS PRÁTICOS - MÓDULO ANTIFRAUDE

Este arquivo contém exemplos de como usar o módulo antifraude em sua aplicação.
Copie os trechos de código conforme necessário.
"""


# ═══════════════════════════════════════════════════════════════════════════════
# EXEMPLO 1: Uso Básico
# ═══════════════════════════════════════════════════════════════════════════════

from modelo.antifraude import analisar_imagem_antifraude

# Dados da análise
caminho_imagem = "/uploads/denuncia_001.jpg"
latitude = -15.785932
longitude = -47.925812

# Executar análise
resultado = analisar_imagem_antifraude(
    caminho_imagem=caminho_imagem,
    gps_navegador=(latitude, longitude)
)

# Verificar se passou
if resultado["aceita"]:
    print("✅ Imagem autenticada! Processando denúncia...")
else:
    print(f"❌ {resultado['recomendacao']}")
    print(f"   Pontuação: {resultado['pontuacao']}/100")


# ═══════════════════════════════════════════════════════════════════════════════
# EXEMPLO 2: Acesso aos Detalhes
# ═══════════════════════════════════════════════════════════════════════════════

resultado = analisar_imagem_antifraude(caminho_imagem, (latitude, longitude))

# Pontuação
print(f"Pontuação: {resultado['pontuacao']}/100")
print(f"Classificação: {resultado['classificacao']}")

# Detalhes das validações
print("\nValidações:")
for validacao, passou in resultado["validacoes"].items():
    status = "✅" if passou else "❌"
    print(f"  {status} {validacao}")

# Detalhes técnicos
print("\nDetalhes técnicos:")
for chave, valor in resultado["detalhes"].items():
    print(f"  • {chave}: {valor}")


# ═══════════════════════════════════════════════════════════════════════════════
# EXEMPLO 3: Integração com Flask (conforme implementado)
# ═══════════════════════════════════════════════════════════════════════════════

from flask import Flask, request, jsonify
from modelo.antifraude import analisar_imagem_antifraude

app = Flask(__name__)

@app.route("/api/analisar", methods=["POST"])
def analisar_imagem():
    # Receber arquivo e coordenadas
    imagem_file = request.files["imagem"]
    latitude = request.form.get("latitude", type=float)
    longitude = request.form.get("longitude", type=float)
    
    # Salvar temporariamente
    caminho = f"/tmp/{imagem_file.filename}"
    imagem_file.save(caminho)
    
    # Análise antifraude
    resultado = analisar_imagem_antifraude(caminho, (latitude, longitude))
    
    # Se rejeitada
    if not resultado["aceita"]:
        return jsonify({
            "erro": resultado["recomendacao"],
            "detalhes": resultado["detalhes"],
            "pontuacao": resultado["pontuacao"]
        }), 403
    
    # Se aprovada
    print(f"✅ Imagem aprovada com {resultado['pontuacao']}/100 pontos")
    return jsonify(resultado), 200


# ═══════════════════════════════════════════════════════════════════════════════
# EXEMPLO 4: Formatação de Relatório para Exibição
# ═══════════════════════════════════════════════════════════════════════════════

from modelo.antifraude import formatar_relatorio_antifraude

resultado = analisar_imagem_antifraude(caminho_imagem, (latitude, longitude))
relatorio_formatado = formatar_relatorio_antifraude(resultado)

print(relatorio_formatado)
# Saída: Relatório completo formatado com emojis e detalhes


# ═══════════════════════════════════════════════════════════════════════════════
# EXEMPLO 5: Extrair Componentes Individuais
# ═══════════════════════════════════════════════════════════════════════════════

from modelo.antifraude import (
    extrair_exif,
    extrair_data_captura,
    extrair_coordenadas_gps,
    gerar_hash_sha256,
    calcular_distancia_gps
)

# EXIF
exif = extrair_exif(caminho_imagem)
print(f"Metadados EXIF: {len(exif)} campos encontrados")

# Data
data_captura = extrair_data_captura(exif)
print(f"Data de captura: {data_captura}")

# GPS
gps_exif = extrair_coordenadas_gps(exif)
print(f"GPS EXIF: {gps_exif}")

# Hash
hash_imagem = gerar_hash_sha256(caminho_imagem)
print(f"SHA-256: {hash_imagem}")

# Distância
if gps_exif:
    distancia = calcular_distancia_gps(
        gps_exif[0], gps_exif[1],
        latitude, longitude
    )
    print(f"Distância: {distancia} metros")


# ═══════════════════════════════════════════════════════════════════════════════
# EXEMPLO 6: Verificar Banco de Dados de Hashes
# ═══════════════════════════════════════════════════════════════════════════════

from modelo.antifraude import verificar_hash_duplicado, armazenar_hash
import sqlite3
from pathlib import Path

# Gerar hash
hash_imagem = gerar_hash_sha256(caminho_imagem)

# Verificar se já existe
if verificar_hash_duplicado(hash_imagem):
    print("⚠️ Imagem já foi denunciada antes!")
else:
    print("✅ Imagem é única")
    
    # Armazenar no banco
    armazenar_hash(
        hash_imagem=hash_imagem,
        endereco="Rua Principal, 123 - Porto Feliz, SP",
        coordenadas=f"{latitude},{longitude}"
    )
    print("✅ Hash armazenado no banco")

# Listar todas as imagens no banco
db_path = Path(__file__).parent / "seguranca" / "hashes.db"
conexao = sqlite3.connect(db_path)
cursor = conexao.cursor()

cursor.execute("SELECT COUNT(*) FROM imagens_processadas")
total = cursor.fetchone()[0]
print(f"\nTotal de imagens no banco: {total}")

conexao.close()


# ═══════════════════════════════════════════════════════════════════════════════
# EXEMPLO 7: Validações Individuais
# ═══════════════════════════════════════════════════════════════════════════════

from modelo.antifraude import (
    validar_exif_presente,
    validar_data_recente,
    validar_compatibilidade_gps,
    validar_ausencia_edicion,
    detectar_compressao_anormal,
    detectar_resolucao_incompativel,
    detectar_marca_dagua
)

exif = extrair_exif(caminho_imagem)

# EXIF
valido, msg = validar_exif_presente(exif)
print(f"EXIF: {'✅' if valido else '❌'} {msg}")

# Data
data = extrair_data_captura(exif)
valido, msg = validar_data_recente(data)
print(f"Data: {'✅' if valido else '❌'} {msg}")

# GPS
gps_exif = extrair_coordenadas_gps(exif)
valido, msg, dist = validar_compatibilidade_gps(gps_exif, (latitude, longitude))
print(f"GPS: {'✅' if valido else '❌'} {msg}")

# Edição
valido, msg = validar_ausencia_edicion(exif)
print(f"Edição: {'✅' if valido else '❌'} {msg}")

# Compressão
suspeita, msg, ratio = detectar_compressao_anormal(caminho_imagem)
print(f"Compressão: {'⚠️' if suspeita else '✅'} {msg}")

# Resolução
suspeita, msg = detectar_resolucao_incompativel(caminho_imagem)
print(f"Resolução: {'⚠️' if suspeita else '✅'} {msg}")

# Marca d'água
suspeita, msg = detectar_marca_dagua(caminho_imagem)
print(f"Marca d'água: {'⚠️' if suspeita else '✅'} {msg}")


# ═══════════════════════════════════════════════════════════════════════════════
# EXEMPLO 8: Tratamento de Erros (Try/Except)
# ═══════════════════════════════════════════════════════════════════════════════

try:
    resultado = analisar_imagem_antifraude(
        caminho_imagem="arquivo_inexistente.jpg",
        gps_navegador=(-15.785932, -47.925812)
    )
except FileNotFoundError:
    print("❌ Arquivo não encontrado")
except Exception as e:
    print(f"❌ Erro: {e}")


# ═══════════════════════════════════════════════════════════════════════════════
# EXEMPLO 9: Usar Resultado em Relatório (Flask)
# ═══════════════════════════════════════════════════════════════════════════════

resultado = analisar_imagem_antifraude(caminho_imagem, (latitude, longitude))

# Criar relatório para o banco de dados
relatorio = {
    "tipo_problema": "Buraco na via",
    "coordenadas": {"latitude": latitude, "longitude": longitude},
    "endereco": "Rua Principal, 123",
    "data_hora": "2026-02-12T14:30:45",
    "analise_antifraude": resultado,
    "pontuacao_confiabilidade": resultado["pontuacao"],
    "classificacao": resultado["classificacao"]
}

# Salvar em JSON
import json
with open("denuncia_001.json", "w") as f:
    json.dump(relatorio, f, indent=2, ensure_ascii=False)


# ═══════════════════════════════════════════════════════════════════════════════
# EXEMPLO 10: Integração Completa (Exemplo Real)
# ═══════════════════════════════════════════════════════════════════════════════

def processar_denuncia_completa(arquivo_imagem, lat, lon):
    """
    Processa uma denúncia completa com validação antifraude
    """
    
    # 1. Análise antifraude
    print("1️⃣ Analisando segurança da imagem...")
    resultado = analisar_imagem_antifraude(arquivo_imagem, (lat, lon))
    
    # 2. Verificar resultado
    print(f"   Pontuação: {resultado['pontuacao']}/100")
    print(f"   Status: {resultado['classificacao']}")
    
    if not resultado["aceita"]:
        print(f"   ❌ Rejeitada: {resultado['recomendacao']}")
        return None
    
    print("   ✅ Aprovada!")
    
    # 3. Se aprovada, processar com IA (exemplo pseudocódigo)
    print("\n2️⃣ Classificando problema...")
    # tipo_problema, prob, detalhes = classificar_problema_urbano(imagem)
    
    # 4. Gerar relatório
    print("\n3️⃣ Gerando relatório...")
    relatorio_formatado = formatar_relatorio_antifraude(resultado)
    
    # 5. Salvar no banco
    print("\n4️⃣ Salvando denúncia...")
    hash_imagem = resultado["detalhes"]["hash_sha256"]
    
    return {
        "sucesso": True,
        "hash": hash_imagem,
        "pontuacao": resultado["pontuacao"],
        "detalhes": resultado
    }

# Usar funcão
resultado = processar_denuncia_completa(
    "banheiro_quebrado.jpg",
    -15.785932,
    -47.925812
)

if resultado:
    print(f"\n✅ Denúncia processada com sucesso!")
    print(f"   Hash: {resultado['hash'][:16]}...")


# ═══════════════════════════════════════════════════════════════════════════════
# EXEMPLO 11: Monitoramento e Logging
# ═══════════════════════════════════════════════════════════════════════════════

import logging
from datetime import datetime

# Configurar logging
logging.basicConfig(
    filename="antifraude.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

resultado = analisar_imagem_antifraude(caminho_imagem, (latitude, longitude))

# Log de análise
if resultado["aceita"]:
    logging.info(f"ACEITA: {resultado['detalhes']['hash_sha256'][:16]} ({resultado['pontuacao']}/100)")
else:
    logging.warning(f"REJEITADA: Pontuação {resultado['pontuacao']}/100 - {resultado['recomendacao']}")


# ═══════════════════════════════════════════════════════════════════════════════
# EXEMPLO 12: Teste Automatizado (Pytest)
# ═══════════════════════════════════════════════════════════════════════════════

"""
# conftest.py ou test_antifraude.py

import pytest
from modelo.antifraude import analisar_imagem_antifraude

def test_imagem_valida():
    resultado = analisar_imagem_antifraude(
        "imagens_teste/foto_valida.jpg",
        (-15.785932, -47.925812)
    )
    assert resultado["pontuacao"] >= 80
    assert resultado["aceita"] == True

def test_imagem_rejeitada():
    resultado = analisar_imagem_antifraude(
        "imagens_teste/foto_internet.jpg",
        (-15.785932, -47.925812)
    )
    assert resultado["pontuacao"] < 50
    assert resultado["aceita"] == False

def test_hash_duplicado():
    resultado1 = analisar_imagem_antifraude(
        "imagens_teste/mesma_foto_1.jpg",
        (-15.785932, -47.925812)
    )
    resultado2 = analisar_imagem_antifraude(
        "imagens_teste/mesma_foto_duplicada.jpg",
        (-15.785932, -47.925812)
    )
    assert resultado1["detalhes"]["duplicado"] != resultado2["detalhes"]["duplicado"]

# Executar testes:
# pytest test_antifraude.py -v
"""


# ═══════════════════════════════════════════════════════════════════════════════
# EXEMPLO 13: API RESTful Completa
# ═══════════════════════════════════════════════════════════════════════════════

"""
# routes/api.py

from flask import Blueprint, request, jsonify
from modelo.antifraude import analisar_imagem_antifraude, formatar_relatorio_antifraude
import os

api = Blueprint('api', __name__, url_prefix='/api')

UPLOAD_DIR = 'uploads'
os.makedirs(UPLOAD_DIR, exist_ok=True)

@api.route('/analisar', methods=['POST'])
def analisar():
    '''Analisar imagem com antifraude'''
    
    # Validações básicas
    if 'imagem' not in request.files:
        return jsonify({'erro': 'Imagem não enviada'}), 400
    
    lat = request.form.get('latitude', type=float)
    lon = request.form.get('longitude', type=float)
    
    if lat is None or lon is None:
        return jsonify({'erro': 'Coordenadas inválidas'}), 400
    
    # Salvar arquivo
    imagem = request.files['imagem']
    filename = f"{uuid.uuid4().hex}.jpg"
    filepath = os.path.join(UPLOAD_DIR, filename)
    imagem.save(filepath)
    
    # Análise antifraude
    resultado = analisar_imagem_antifraude(filepath, (lat, lon))
    
    # Retornar resultado
    if resultado['aceita']:
        return jsonify(resultado), 200
    else:
        return jsonify({
            'erro': resultado['recomendacao'],
            'detalhes': resultado['detalhes'],
            'pontuacao': resultado['pontuacao']
        }), 403

@api.route('/relatorio/<hash>', methods=['GET'])
def obter_relatorio(hash):
    '''Obter relatório formatado de uma análise'''
    # ... lógica para carregar análise do banco ...
    return jsonify({'relatorio': relatorio_formatado}), 200
"""

# ═══════════════════════════════════════════════════════════════════════════════
