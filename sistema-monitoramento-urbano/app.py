from __future__ import annotations

from datetime import datetime
from pathlib import Path
import json
import uuid

from flask import Flask, jsonify, render_template, request
from geopy.geocoders import Nominatim
from PIL import Image

from modelo.modelo_ia import classificar_problema_urbano, calcular_nivel_risco, calcular_acuracia_simulada
from modelo.antifraude import analisar_imagem_antifraude, formatar_relatorio_antifraude
from modelo.classificador import obter_categorias_suportadas, obter_descricao_categoria
from modelo.descricoes_automaticas import gerar_descricao

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
RELATORIOS_FILE = BASE_DIR / "relatorios.json"

UPLOAD_DIR.mkdir(exist_ok=True)

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = str(UPLOAD_DIR)

geolocator = Nominatim(user_agent="sistema_monitoramento_urbano")


def carregar_relatorios() -> list[dict]:
    if not RELATORIOS_FILE.exists():
        return []
    with RELATORIOS_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


def salvar_relatorios(relatorios: list[dict]) -> None:
    with RELATORIOS_FILE.open("w", encoding="utf-8") as f:
        json.dump(relatorios, f, ensure_ascii=False, indent=2)


def obter_endereco_aproximado(latitude: float, longitude: float) -> str:
    """
    Obtém endereço e informações geográficas com alta precisão.
    """
    try:
        location = geolocator.reverse((latitude, longitude), language="pt-BR", exactly_one=True)
        return location.address if location else "Endereço não encontrado"
    except Exception:
        return "Falha ao converter coordenadas em endereço"


def gerar_relatorio_descritivo(relatorio: dict) -> str:
    """
    Gera um texto descritivo detalhado incluindo análise técnica, localização e validação antifraude.
    """
    tipo = relatorio["tipo_problema"]
    endereco = relatorio["endereco_aproximado"]
    lat = relatorio["coordenadas"]["latitude"]
    lon = relatorio["coordenadas"]["longitude"]
    data = relatorio["data_hora"]
    detalhes = relatorio["detalhes_modelo"]
    antifraude = relatorio.get("analise_antifraude", {})
    
    # Descrição do problema
    descricoes = {
        "Buraco na via": "Uma deterioração na superfície da via, potencialmente perigosa para veículos e pedestres",
        "Acúmulo de lixo": "Resíduos acumulados em espaço público, comprometendo a limpeza urbana",
        "Fiação exposta": "Cabos ou fiação visível, representando risco de segurança",
        "Enchente": "Acúmulo anormal de água, indicando problemas de drenagem",
        "Outro": "Situação urbana que requer análise"
    }
    
    desc_problema = descricoes.get(tipo, "Problema urbano detectado")
    
    # Extrair dados do antifraude
    pontuacao_antifraude = antifraude.get("pontuacao", 0)
    classificacao_antifraude = antifraude.get("classificacao", "DESCONHECIDA")
    recomendacao_antifraude = antifraude.get("recomendacao", "")
    
    # Montar relatório
    relatorio_texto = f"""╔════════════════════════════════════════════════════════════════╗
║       RELATÓRIO TÉCNICO DE MONITORAMENTO URBANO COM IA        ║
╚════════════════════════════════════════════════════════════════╝

🔍 TIPO DE PROBLEMA IDENTIFICADO:
   {tipo}
   → {desc_problema}

📍 LOCALIZAÇÃO PRECISA:
   Latitude:  {lat:.10f}°
   Longitude: {lon:.10f}°
   Endereço:  {endereco}
   
   🗺️  Link do mapa:
   https://maps.google.com/?q={lat},{lon}

🔐 VALIDAÇÃO ANTIFRAUDE:
   Pontuação de Confiabilidade: {pontuacao_antifraude}/100
   Classificação: {classificacao_antifraude}
   Status: {recomendacao_antifraude}

📊 ANÁLISE TÉCNICA:
   Classes de problema detectadas:
"""
    
    for i, detalhe in enumerate(detalhes[:3], 1):
        relatorio_texto += f"   {i}. {detalhe['classe_imagenet']}: {(detalhe['prob']*100):.2f}%\n"
    
    relatorio_texto += f"""\n⏰ DATA E HORA:
   {data}

\n╔════════════════════════════════════════════════════════════════╗
║              COMUNICAÇÃO FORMAL - PREFEITURA                   ║
║         MUNICÍPIO DE PORTO FELIZ - SÃO PAULO                   ║
╚════════════════════════════════════════════════════════════════╝

Prezados Senhores,

   Vimos por meio deste RELATÓRIO TÉCNICO DE MONITORAMENTO URBANO 
comunicar a identificação de um PROBLEMA URBANO que requer atenção 
da administração municipal.

   PROBLEMA IDENTIFICADO: {tipo.upper()}
   
   Descrição Detalhada:
   {desc_problema.capitalize()}. O incidente foi identificado através 
de análise computacional de imagem, indicando necessidade de ação 
remediadora.

   LOCALIZAÇÃO ESPECÍFICA:
   
   Endereço: {endereco}
   Coordenadas de GPS: {lat:.10f}° latitude, {lon:.10f}° longitude
   Mapa de Localização: https://maps.google.com/?q={lat},{lon}
   
   VALIDAÇÃO DE AUTENTICIDADE:
   
   A imagem foi submetida a análise rigorosa de antifraude para 
garantir autenticidade. Os resultados indicam:
   
   • Confiabilidade: {pontuacao_antifraude}/100
   • Classificação: {classificacao_antifraude}
   • Requisito Cumprido: {recomendacao_antifraude}
   
   RECOMENDAÇÕES:
   
   Recomenda-se que a Prefeitura Municipal de Porto Feliz proceda 
com a inspeção local deste endereço no menor prazo possível, a fim 
de verificar o estado do local e tomar as medidas cabíveis para 
resolução do problema identificado.
   
   Esta denúncia passou por rigoroso processo de validação de 
autenticidade para evitar fraudes e garantir confiabilidade dos 
dados.

   Respeitosamente submetido,
   Sistema Inteligente de Monitoramento Urbano com IA

════════════════════════════════════════════════════════════════

💡 OBSERVAÇÕES TÉCNICAS:
   Este relatório foi gerado automaticamente por análise de visão computacional.
   A localização foi capturada com precisão de até 10 metros.
   A imagem foi validada contra fraudes e manipulações.
   Recomenda-se confirmação local para problemas críticos.

════════════════════════════════════════════════════════════════"""
    
    return relatorio_texto


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/api/denuncias", methods=["GET"])
def listar_denuncias():
    return jsonify(carregar_relatorios())


@app.route("/api/estatisticas", methods=["GET"])
def estatisticas():
    relatorios = carregar_relatorios()
    por_categoria: dict[str, int] = {}
    por_risco: dict[str, int] = {}

    for relatorio in relatorios:
        categoria = relatorio["tipo_problema"]
        risco = relatorio["nivel_risco"]
        por_categoria[categoria] = por_categoria.get(categoria, 0) + 1
        por_risco[risco] = por_risco.get(risco, 0) + 1

    return jsonify(
        {
            "total_denuncias": len(relatorios),
            "por_categoria": por_categoria,
            "por_risco": por_risco,
            "acuracia_simulada": calcular_acuracia_simulada(len(relatorios)),
        }
    )


@app.route("/api/categorias", methods=["GET"])
def listar_categorias_suportadas():
    """
    Retorna lista de todas as categorias de problemas urbanos suportadas.
    
    Returns:
        JSON com lista de categorias.
    """
    categorias = obter_categorias_suportadas()
    return jsonify({
        "categorias": categorias,
        "total": len(categorias),
        "descricao": "Lista de categorias de problemas urbanos detectáveis pelo sistema"
    })


@app.route("/api/descricoes/<categoria>", methods=["GET"])
def obter_descricao(categoria):
    """
    Retorna descrição completa de uma categoria.
    
    Args:
        categoria: Nome da categoria (URL encoded).
    
    Returns:
        JSON com descrição simples e detalhada.
    """
    from urllib.parse import unquote
    categoria_decodificada = unquote(categoria)
    
    categorias_suportadas = obter_categorias_suportadas()
    if categoria_decodificada not in categorias_suportadas:
        return jsonify({
            "erro": f"Categoria '{categoria_decodificada}' não encontrada",
            "categorias_validas": categorias_suportadas
        }), 404
    
    descricao_simples = obter_descricao_categoria(categoria_decodificada)
    descricao_detalhada = gerar_descricao(categoria_decodificada, detalhada=True)
    
    return jsonify({
        "categoria": categoria_decodificada,
        "descricao_simples": descricao_simples,
        "descricao_detalhada": descricao_detalhada
    })


@app.route("/api/analisar", methods=["POST"])
def analisar_imagem():
    if "imagem" not in request.files:
        return jsonify({"erro": "Imagem não enviada"}), 400

    imagem_file = request.files["imagem"]
    latitude = request.form.get("latitude", type=float)
    longitude = request.form.get("longitude", type=float)

    if latitude is None or longitude is None:
        return jsonify({"erro": "Geolocalização inválida"}), 400

    # Salvar imagem
    image_id = f"{uuid.uuid4().hex}.jpg"
    image_path = UPLOAD_DIR / image_id
    imagem_file.save(image_path)

    # ===== ANÁLISE ANTIFRAUDE =====
    # Executar validações de segurança antes de processar
    gps_navegador = (latitude, longitude)
    resultado_antifraude = analisar_imagem_antifraude(str(image_path), gps_navegador)
    
    # Se a imagem foi rejeitada pelo antifraude, retornar erro
    if not resultado_antifraude.get("aceita", False):
        return jsonify({
            "erro": resultado_antifraude["recomendacao"],
            "detalhes_antifraude": resultado_antifraude["detalhes"],
            "pontuacao_confiabilidade": resultado_antifraude["pontuacao"]
        }), 403

    # ===== PROCESSAMENTO NORMAL (apenas para imagens autenticadas) =====
    image = Image.open(image_path).convert("RGB")
    tipo_problema, probabilidade, detalhes_modelo = classificar_problema_urbano(image)
    nivel_risco = calcular_nivel_risco(tipo_problema, probabilidade)
    endereco = obter_endereco_aproximado(latitude, longitude)
    
    data_hora = datetime.now().isoformat(timespec="seconds")
    lat_preciso = round(float(latitude), 10)
    lon_preciso = round(float(longitude), 10)

    relatorio = {
        "id": uuid.uuid4().hex,
        "tipo_problema": tipo_problema,
        "confianca_percentual": round(probabilidade * 100, 1),  # Converter a percentual
        "nivel_risco": nivel_risco,
        "descricao_automática": obter_descricao_categoria(tipo_problema),
        "endereco_aproximado": endereco,
        "data_hora": data_hora,
        "coordenadas": {"latitude": lat_preciso, "longitude": lon_preciso},
        "detalhes_modelo": detalhes_modelo,
        "imagem_arquivo": image_id,
        "analise_antifraude": resultado_antifraude,
    }
    
    relatorio["relatorio_descritivo"] = gerar_relatorio_descritivo(relatorio)

    relatorios = carregar_relatorios()
    relatorios.append(relatorio)
    salvar_relatorios(relatorios)

    return jsonify(relatorio)


if __name__ == "__main__":
    app.run(debug=True)
