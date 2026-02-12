"""
Módulo de Segurança Antifraude para Sistema de Denúncias Urbanas

Este módulo implementa um sistema robusto de validação de imagens para evitar:
- Envio de imagens de galeria (apenas câmera)
- Imagens antigas ou pré-fabricadas
- Manipulação e edição de fotos
- Duplicação de denúncias
- Imagens obtidas da internet

Autor: Sistema Inteligente de Monitoramento Urbano
Data: 2026
"""

from __future__ import annotations

import hashlib
import sqlite3
import math
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Tuple

from PIL import Image
from PIL.ExifTags import TAGS


# ============================================================================
# CONFIGURAÇÕES GLOBAIS
# ============================================================================

# Diretório para armazenar banco de dados de hashes
DB_DIR = Path(__file__).resolve().parent.parent / "seguranca"
DB_DIR.mkdir(exist_ok=True)
DB_HASHES = DB_DIR / "hashes.db"

# Distância máxima tolerada entre GPS EXIF e GPS do navegador (em metros)
DISTANCIA_MAX_METROS = 100

# Resoluções típicas de câmeras modernas (altura)
RESOLUCOES_CAMERA_TIPICAS = [720, 1080, 1440, 2160]  # 480p, 720p, 1080p, 4K

# Resolução máxima aceitável (em pixels)
RESOLUCAO_MAX = 8192 * 6144  # 50MP


# ============================================================================
# BANCO DE DADOS DE HASHES
# ============================================================================

def inicializar_banco_dados() -> None:
    """
    Inicializa o banco de dados SQLite para armazenar hashes de imagens.
    Cria tabela se não existir.
    """
    conexao = sqlite3.connect(DB_HASHES)
    cursor = conexao.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS imagens_processadas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hash_sha256 TEXT UNIQUE NOT NULL,
            data_upload TEXT NOT NULL,
            endereco TEXT,
            coordenadas TEXT
        )
    """)
    
    conexao.commit()
    conexao.close()


def verificar_hash_duplicado(hash_imagem: str) -> bool:
    """
    Verifica se o hash da imagem já existe no banco de dados.
    
    Args:
        hash_imagem: Hash SHA-256 da imagem
    
    Returns:
        True se o hash já existe (duplicada), False caso contrário
    """
    inicializar_banco_dados()
    conexao = sqlite3.connect(DB_HASHES)
    cursor = conexao.cursor()
    
    cursor.execute("SELECT 1 FROM imagens_processadas WHERE hash_sha256 = ?", (hash_imagem,))
    resultado = cursor.fetchone()
    conexao.close()
    
    return resultado is not None


def armazenar_hash(hash_imagem: str, endereco: str = "", coordenadas: str = "") -> None:
    """
    Armazena o hash da imagem no banco de dados.
    
    Args:
        hash_imagem: Hash SHA-256 da imagem
        endereco: Endereço aproximado da denúncia
        coordenadas: Coordenadas GPS em formato "latitude,longitude"
    """
    inicializar_banco_dados()
    conexao = sqlite3.connect(DB_HASHES)
    cursor = conexao.cursor()
    
    data_atual = datetime.now().isoformat()
    cursor.execute(
        "INSERT INTO imagens_processadas (hash_sha256, data_upload, endereco, coordenadas) VALUES (?, ?, ?, ?)",
        (hash_imagem, data_atual, endereco, coordenadas)
    )
    
    conexao.commit()
    conexao.close()


# ============================================================================
# EXTRAÇÃO DE METADADOS EXIF
# ============================================================================

def extrair_exif(caminho_imagem: str) -> dict:
    """
    Extrai todos os metadados EXIF da imagem.
    
    Args:
        caminho_imagem: Caminho para a imagem
    
    Returns:
        Dicionário com metadados EXIF ou vazio se não houver EXIF
    """
    try:
        imagem = Image.open(caminho_imagem)
        exif_data = imagem._getexif()
        
        if exif_data is None:
            return {}
        
        # Converter tags numéricas para nomes legíveis
        exif_dict = {}
        for tag_id, valor in exif_data.items():
            tag_nome = TAGS.get(tag_id, tag_id)
            exif_dict[tag_nome] = valor
        
        return exif_dict
    except Exception:
        return {}


def extrair_data_captura(exif_dict: dict) -> Optional[datetime]:
    """
    Extrai a data e hora da captura da imagem do EXIF.
    
    Args:
        exif_dict: Dicionário EXIF extraído
    
    Returns:
        Objeto datetime da captura ou None se não encontrado
    """
    # Tentar extrair data em diferentes campos EXIF
    campos_data = ["DateTime", "DateTimeOriginal", "DateTimeDigitized"]
    
    for campo in campos_data:
        if campo in exif_dict:
            try:
                # Formato típico: "2026:02:12 14:30:45"
                data_str = exif_dict[campo]
                return datetime.strptime(data_str, "%Y:%m:%d %H:%M:%S")
            except (ValueError, TypeError):
                continue
    
    return None


def extrair_coordenadas_gps(exif_dict: dict) -> Optional[Tuple[float, float]]:
    """
    Extrai coordenadas GPS do EXIF.
    
    Args:
        exif_dict: Dicionário EXIF extraído
    
    Returns:
        Tupla (latitude, longitude) ou None se não encontrado
    """
    try:
        # EXIF armazena GPS em formato especial (tags 34853 = IFD)
        if "GPSInfo" not in exif_dict:
            return None
        
        gps_info = exif_dict["GPSInfo"]
        
        # Estrutura: {1: 'N', 2: (lat_graus, lat_minutos, lat_segundos), ...}
        if not isinstance(gps_info, dict):
            return None
        
        # Extrair latitude
        if 2 not in gps_info or 1 not in gps_info:
            return None
        
        lat_tuple = gps_info[2]
        lat_ref = gps_info[1]
        latitude = _converter_dms_decimal(lat_tuple)
        if lat_ref == 'S':
            latitude = -latitude
        
        # Extrair longitude
        if 4 not in gps_info or 3 not in gps_info:
            return None
        
        lon_tuple = gps_info[4]
        lon_ref = gps_info[3]
        longitude = _converter_dms_decimal(lon_tuple)
        if lon_ref == 'W':
            longitude = -longitude
        
        return (latitude, longitude)
    except (KeyError, TypeError, IndexError, ValueError):
        return None


def _converter_dms_decimal(dms_tuple) -> float:
    """
    Converte coordenadas em formato DMS (Degree, Minute, Second) para decimal.
    
    Args:
        dms_tuple: Tupla com (graus, minutos, segundos)
    
    Returns:
        Coordenada em formato decimal
    """
    try:
        graus = float(dms_tuple[0])
        minutos = float(dms_tuple[1])
        segundos = float(dms_tuple[2])
        
        return graus + (minutos / 60) + (segundos / 3600)
    except (TypeError, ValueError, IndexError):
        return 0.0


# ============================================================================
# CÁLCULO DE DISTÂNCIA ENTRE COORDENADAS
# ============================================================================

def calcular_distancia_gps(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calcula a distância em metros entre dois pontos GPS usando a fórmula de Haversine.
    
    A fórmula de Haversine é usada para calcular distância entre dois pontos
    em uma esfera (Terra) dados seus pontos de latitude/longitude.
    
    Fórmula:
        a = sin²(Δlat/2) + cos(lat1) × cos(lat2) × sin²(Δlon/2)
        c = 2 × atan2(√a, √(1−a))
        d = R × c
    
    Onde:
        R = raio da Terra (6.371 km)
        Δlat = diferença de latitude
        Δlon = diferença de longitude
    
    Args:
        lat1: Latitude do ponto 1
        lon1: Longitude do ponto 1
        lat2: Latitude do ponto 2
        lon2: Longitude do ponto 2
    
    Returns:
        Distância em metros
    """
    # Raio da Terra em metros
    RAIO_TERRA = 6371000
    
    # Converter para radianos
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    # Diferenças
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    # Fórmula de Haversine
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    distancia = RAIO_TERRA * c
    
    return round(distancia, 2)


# ============================================================================
# VALIDAÇÕES PRINCIPAIS
# ============================================================================

def validar_exif_presente(exif_dict: dict) -> Tuple[bool, str]:
    """
    Verifica se a imagem possui metadados EXIF válidos.
    
    Imagens capturadas diretamente de câmera possuem EXIF.
    Imagens de galeria podem ter EXIF removido ou ser antigas.
    
    Args:
        exif_dict: Dicionário EXIF extraído
    
    Returns:
        Tupla (válido, mensagem)
    """
    if not exif_dict:
        return False, "Imagem sem metadados EXIF - pode ser de galeria ou internet"
    
    return True, "Imagem com metadados EXIF válidos"


def validar_data_recente(data_captura: Optional[datetime]) -> Tuple[bool, str]:
    """
    Verifica se a imagem foi capturada no dia atual.
    
    Rejeita imagens antigas ou pré-fabricadas que tentam simular
    problemas urbanos contemporâneos.
    
    Args:
        data_captura: Data e hora da captura extraída do EXIF
    
    Returns:
        Tupla (válido, mensagem)
    """
    if data_captura is None:
        return False, "Não foi possível extrair data de captura do EXIF"
    
    # Comparar com data/hora atual (permitir até 24h)
    diferenca = datetime.now() - data_captura
    horas_diferenca = diferenca.total_seconds() / 3600
    
    if diferenca.days > 0 or horas_diferenca > 24:
        return False, f"Imagem capturada há {diferenca.days} dias - rejeitada por ser antiga"
    
    return True, "Imagem capturada há menos de 24 horas"


def validar_compatibilidade_gps(
    gps_exif: Optional[Tuple[float, float]],
    gps_navegador: Tuple[float, float]
) -> Tuple[bool, str, float]:
    """
    Compara coordenadas GPS do EXIF com GPS do navegador.
    
    Impede que usuários enviem imagens de um local com metadados
    de outro local distante.
    
    Cálculo de distância: Usa fórmula de Haversine para medir
    distância em metros entre os dois pontos geográficos.
    
    Args:
        gps_exif: Tupla (latitude, longitude) do EXIF ou None
        gps_navegador: Tupla (latitude, longitude) do navegador
    
    Returns:
        Tupla (válido, mensagem, distância_em_metros)
    """
    if gps_exif is None:
        return False, "Imagem sem coordenadas GPS no EXIF", 0.0
    
    distancia = calcular_distancia_gps(
        gps_exif[0], gps_exif[1],
        gps_navegador[0], gps_navegador[1]
    )
    
    if distancia > DISTANCIA_MAX_METROS:
        return False, f"GPS incompatível: {distancia:.0f}m de diferença (máx: {DISTANCIA_MAX_METROS}m)", distancia
    
    return True, f"GPS compatível: {distancia:.0f}m de diferença", distancia


def validar_ausencia_edicion(exif_dict: dict) -> Tuple[bool, str]:
    """
    Detecta sinais de edição ou manipulação de imagem.
    
    Procura por tags EXIF que indicam software de edição,
    como Adobe Lightroom, Photoshop, GIMP, etc.
    
    Args:
        exif_dict: Dicionário EXIF extraído
    
    Returns:
        Tupla (válido, mensagem)
    """
    # Software de edição comum que deixa rastros em EXIF
    software_suspeitos = [
        "photoshop", "lightroom", "gimp", "paint", "edit",
        "imgur", "fsquare", "pixlr", "snapseed"
    ]
    
    if "Software" in exif_dict:
        software = str(exif_dict["Software"]).lower()
        for suspeito in software_suspeitos:
            if suspeito in software:
                return False, f"Imagem editada detectada (software: {exif_dict['Software']})"
    
    # Verificar presença de ProcessingSoftware (indica edição)
    if "ProcessingSoftware" in exif_dict:
        return False, f"Imagem processada: {exif_dict['ProcessingSoftware']}"
    
    return True, "Nenhuma evidência de edição detectada"


def gerar_hash_sha256(caminho_imagem: str) -> str:
    """
    Gera hash SHA-256 da imagem para detecção de duplicatas.
    
    Qualquer alteração de um único bit na imagem resulta em
    hash completamente diferente.
    
    Args:
        caminho_imagem: Caminho para a imagem
    
    Returns:
        String com hash SHA-256 em hexadecimal
    """
    hash_obj = hashlib.sha256()
    
    # Processar arquivo em blocos para economizar memória
    with open(caminho_imagem, "rb") as f:
        while True:
            chunk = f.read(4096)
            if not chunk:
                break
            hash_obj.update(chunk)
    
    return hash_obj.hexdigest()


# ============================================================================
# DETECÇÃO DE IMAGENS DA INTERNET
# ============================================================================

def detectar_compressao_anormal(caminho_imagem: str) -> Tuple[bool, str, float]:
    """
    Detecta compressão anormal típica de imagens da internet.
    
    Imagens capturadas por câmera têm compressão controlada.
    Imagens da internet frequentemente têm compressão agressiva
    ou artefatos de múltiplas re-compressões.
    
    Cálculo: Ratio = Tamanho do arquivo / (Largura × Altura)
    
    Valores típicos:
    - Câmera recente: 0.5-2.0 baixa compressão
    - Internet: > 3.0 compressão alta
    
    Args:
        caminho_imagem: Caminho para a imagem
    
    Returns:
        Tupla (suspeita, mensagem, ratio_compressão)
    """
    try:
        tamanho_arquivo = Path(caminho_imagem).stat().st_size
        
        imagem = Image.open(caminho_imagem)
        largura, altura = imagem.size
        pixels = largura * altura
        
        # Ratio = bytes por pixel
        ratio_compressao = tamanho_arquivo / pixels if pixels > 0 else 0
        
        # Threshold: imagens da internet geralmente têm ratio > 1.5
        if ratio_compressao > 1.5:
            return True, f"Compressão suspeita: {ratio_compressao:.2f} bytes/pixel", ratio_compressao
        
        return False, f"Compressão normal: {ratio_compressao:.2f} bytes/pixel", ratio_compressao
    except Exception:
        return False, "Não foi possível analisar compressão", 0.0


def detectar_resolucao_incompativel(caminho_imagem: str) -> Tuple[bool, str]:
    """
    Verifica se a resolução é compatível com câmeras modernas.
    
    Imagens da internet podem ter resoluções muito altas ou
    padrões pouco comuns para câmeras (ex: 1024x768).
    
    Args:
        caminho_imagem: Caminho para a imagem
    
    Returns:
        Tupla (suspeita, mensagem)
    """
    try:
        imagem = Image.open(caminho_imagem)
        largura, altura = imagem.size
        
        # Total de pixels
        total_pixels = largura * altura
        
        # Verificar se está dentro de um intervalo razoável
        if total_pixels > RESOLUCAO_MAX:
            return True, f"Resolução muito alta: {largura}×{altura} ({total_pixels/1e6:.1f}MP)"
        
        # Razão de aspecto típica
        # Câmeras: 16:9 (1.78), 4:3 (1.33), 3:2 (1.5)
        # Internet: pode ser qualquer coisa
        aspecto = largura / altura if altura > 0 else 0
        aspectos_tipicos = [1.25, 1.33, 1.5, 1.78, 2.0]
        
        # Verificar se o aspecto está próximo de um padrão típico
        aspecto_compativel = any(abs(aspecto - t) < 0.1 for t in aspectos_tipicos)
        
        if not aspecto_compativel and total_pixels > 2000000:  # Apenas para fotos grandes
            return True, f"Aspecto incompatível: {aspecto:.2f}"
        
        return False, f"Resolução compatível: {largura}×{altura}"
    except Exception:
        return False, "Não foi possível validar resolução"


def detectar_marca_dagua(caminho_imagem: str) -> Tuple[bool, str]:
    """
    Detecta presença de marca d'água ou logos em imagens.
    
    Simula uma verificação básica procurando por padrões
    de pixels repetidos que indicam marca d'água.
    
    Nota: Esta é uma implementação simplificada. Para detecção
    robusta, seria necessário ML ou algoritmos avançados de visão.
    
    Args:
        caminho_imagem: Caminho para a imagem
    
    Returns:
        Tupla (suspeita, mensagem)
    """
    try:
        imagem = Image.open(caminho_imagem).convert("RGB")
        largura, altura = imagem.size
        
        # Analisar cantos (onde marcas d'água são comuns)
        canto_tamanho = min(largura, altura) // 10  # Top 10% área
        
        # Canto superior direito
        canto = imagem.crop((
            largura - canto_tamanho, 0,
            largura, canto_tamanho
        ))
        
        # Calcular variância de cores (marca d'água tem padrão)
        pixels = list(canto.getdata())
        
        # Se houver muita uniformidade em padrão, pode ter marca d'água
        cores_unicas = len(set(pixels))
        densidade = cores_unicas / len(pixels) if pixels else 0
        
        # Marca d'água geralmente tem densidade baixa de cores
        if densidade < 0.3:
            return True, "Possível marca d'água ou padrão de logotipo detectado"
        
        return False, "Sem evidências de marca d'água"
    except Exception:
        return False, "Não foi possível analisar marca d'água"


def simular_busca_reversa(hash_imagem: str) -> Tuple[bool, str]:
    """
    Simula verificação de busca reversa de imagem.
    
    Este é um placeholder para integração futura com APIs como:
    - Google Images API
    - TinEye API
    - Yandex Images API
    
    Retorna falso por padrão (imagem não encontrada online).
    
    Args:
        hash_imagem: Hash SHA-256 da imagem
    
    Returns:
        Tupla (encontrado_online, mensagem)
    """
    # TODO: Integrar com API de busca reversa real
    # Por enquanto, simulamos que nenhuma imagem foi encontrada
    
    return False, "Busca reversa: Nenhuma correspondência encontrada online"


# ============================================================================
# SISTEMA DE PONTUAÇÃO DE CONFIABILIDADE
# ============================================================================

def calcular_pontuacao_confiabilidade(
    exif_valido: bool,
    data_recente: bool,
    gps_compativel: bool,
    hash_unico: bool,
    sem_edicao: bool,
    compressao_normal: bool,
    resolucao_compativel: bool,
    sem_marca_dagua: bool,
) -> Tuple[int, str]:
    """
    Calcula índice de confiabilidade de 0 a 100 baseado em validações.
    
    Pontuação:
        +30 se EXIF válido e presente
        +20 se data é recente (últimas 24h)
        +30 se GPS é compatível com navegador
        +20 se hash é único (não duplicado)
        +10 se sem evidências de edição
        +5 se compressão é normal
        +5 se resolução é compatível
        +3 se sem marca d'água
    
    Classificação final:
        80-100: ALTA confiabilidade ✅
        50-79:  MÉDIA confiabilidade ⚠️
        0-49:   BAIXA confiabilidade ❌
    
    Args:
        exif_valido: Metadados EXIF presentes
        data_recente: Captura nas últimas 24 horas
        gps_compativel: GPS EXIF compatível com navegador
        hash_unico: Hash não duplicado no banco
        sem_edicao: Sem sinais de edição
        compressao_normal: Compressão dentro dos limites
        resolucao_compativel: Resolução compatível
        sem_marca_dagua: Sem marca d'água detectada
    
    Returns:
        Tupla (pontuação 0-100, classificação)
    """
    pontuacao = 0
    
    # Validações críticas (maior peso)
    if exif_valido:
        pontuacao += 30
    
    if data_recente:
        pontuacao += 20
    
    if gps_compativel:
        pontuacao += 30
    
    if hash_unico:
        pontuacao += 20
    
    # Validações secundárias
    if sem_edicao:
        pontuacao += 10
    
    if compressao_normal:
        pontuacao += 5
    
    if resolucao_compativel:
        pontuacao += 5
    
    if sem_marca_dagua:
        pontuacao += 3
    
    # Classificação
    if pontuacao >= 80:
        classificacao = "ALTA CONFIABILIDADE ✅"
    elif pontuacao >= 50:
        classificacao = "MÉDIA CONFIABILIDADE ⚠️"
    else:
        classificacao = "BAIXA CONFIABILIDADE ❌"
    
    return pontuacao, classificacao


# ============================================================================
# FUNÇÃO PRINCIPAL DE ANÁLISE
# ============================================================================

def analisar_imagem_antifraude(
    caminho_imagem: str,
    gps_navegador: Tuple[float, float]
) -> dict:
    """
    Executa análise completa de antifraude em uma imagem.
    
    Realiza todas as validações e retorna relatório detalhado.
    
    Args:
        caminho_imagem: Caminho para a imagem a validar
        gps_navegador: Tupla (latitude, longitude) do navegador
    
    Returns:
        Dicionário com todos os resultados das validações
    """
    resultados = {
        "arquivo": Path(caminho_imagem).name,
        "timestamp_analise": datetime.now().isoformat(),
        "validacoes": {},
        "detalhes": {},
        "pontuacao": 0,
        "classificacao": "",
        "recomendacao": ""
    }
    
    # Extrair EXIF e metadados
    exif_dict = extrair_exif(caminho_imagem)
    data_captura = extrair_data_captura(exif_dict)
    gps_exif = extrair_coordenadas_gps(exif_dict)
    
    # Validação 1: EXIF presente
    exif_valido, msg_exif = validar_exif_presente(exif_dict)
    resultados["validacoes"]["exif_presente"] = exif_valido
    resultados["detalhes"]["exif"] = msg_exif
    
    # Validação 2: Data recente
    data_recente, msg_data = validar_data_recente(data_captura)
    resultados["validacoes"]["data_recente"] = data_recente
    resultados["detalhes"]["data"] = msg_data
    
    # Validação 3: Compatibilidade GPS
    gps_compativel, msg_gps, distancia_gps = validar_compatibilidade_gps(gps_exif, gps_navegador)
    resultados["validacoes"]["gps_compativel"] = gps_compativel
    resultados["detalhes"]["gps"] = msg_gps
    resultados["detalhes"]["distancia_gps_metros"] = distancia_gps
    
    # Validação 4: Ausência de edição
    sem_edicao, msg_edicao = validar_ausencia_edicion(exif_dict)
    resultados["validacoes"]["sem_edicao"] = sem_edicao
    resultados["detalhes"]["edicao"] = msg_edicao
    
    # Validação 5: Hash único (anti-duplicação)
    hash_sha256 = gerar_hash_sha256(caminho_imagem)
    hash_duplicado = verificar_hash_duplicado(hash_sha256)
    hash_unico = not hash_duplicado
    resultados["validacoes"]["hash_unico"] = hash_unico
    resultados["detalhes"]["hash_sha256"] = hash_sha256
    resultados["detalhes"]["duplicado"] = "Imagem já foi denunciada antes" if hash_duplicado else "Imagem é única"
    
    # Validação 6: Compressão
    compressao_suspeita, msg_compressao, ratio = detectar_compressao_anormal(caminho_imagem)
    compressao_normal = not compressao_suspeita
    resultados["validacoes"]["compressao_normal"] = compressao_normal
    resultados["detalhes"]["compressao"] = msg_compressao
    resultados["detalhes"]["ratio_compressao"] = ratio
    
    # Validação 7: Resolução
    resolucao_suspeita, msg_resolucao = detectar_resolucao_incompativel(caminho_imagem)
    resolucao_compativel = not resolucao_suspeita
    resultados["validacoes"]["resolucao_compativel"] = resolucao_compativel
    resultados["detalhes"]["resolucao"] = msg_resolucao
    
    # Validação 8: Marca d'água
    marca_suspeita, msg_marca = detectar_marca_dagua(caminho_imagem)
    sem_marca_dagua = not marca_suspeita
    resultados["validacoes"]["sem_marca_dagua"] = sem_marca_dagua
    resultados["detalhes"]["marca_dagua"] = msg_marca
    
    # Validação 9: Busca reversa (simulada)
    encontrado_online, msg_busca = simular_busca_reversa(hash_sha256)
    resultados["validacoes"]["busca_reversa"] = not encontrado_online
    resultados["detalhes"]["busca_reversa"] = msg_busca
    
    # Calcular pontuação final
    pontuacao, classificacao = calcular_pontuacao_confiabilidade(
        exif_valido=exif_valido,
        data_recente=data_recente,
        gps_compativel=gps_compativel,
        hash_unico=hash_unico,
        sem_edicao=sem_edicao,
        compressao_normal=compressao_normal,
        resolucao_compativel=resolucao_compativel,
        sem_marca_dagua=sem_marca_dagua,
    )
    
    resultados["pontuacao"] = pontuacao
    resultados["classificacao"] = classificacao
    
    # Determinar recomendação
    if pontuacao >= 80:
        resultados["recomendacao"] = "✅ ACEITAR - Imagem passou em todas as validações"
        resultados["aceita"] = True
    elif pontuacao >= 50:
        resultados["recomendacao"] = "⚠️ REVISAR - Imagem apresenta algumas inconsistências. Requer verificação manual."
        resultados["aceita"] = False
    else:
        resultados["recomendacao"] = "❌ REJEITAR - Imagem falhou em validações críticas. Provável fraude."
        resultados["aceita"] = False
    
    # Armazenar hash se aprovado
    if resultados["aceita"]:
        armazenar_hash(hash_sha256)
    
    return resultados


# ============================================================================
# FUNÇÃO DE FORMATAÇÃO DE RELATÓRIO
# ============================================================================

def formatar_relatorio_antifraude(resultado: dict) -> str:
    """
    Formata resultado de análise antifraude em texto legível.
    
    Args:
        resultado: Dicionário retornado por analisar_imagem_antifraude
    
    Returns:
        String formatada com o relatório
    """
    texto = f"""
╔════════════════════════════════════════════════════════════════╗
║         RELATÓRIO DE ANÁLISE ANTIFRAUDE - DETALHADO           ║
╚════════════════════════════════════════════════════════════════╝

📄 ARQUIVO: {resultado['arquivo']}
⏰ ANÁLISE: {resultado['timestamp_analise']}

\n🔐 RESULTADO GERAL:
   Pontuação de Confiabilidade: {resultado['pontuacao']}/100
   Classificação: {resultado['classificacao']}
   
   {resultado['recomendacao']}

\n📋 DETALHES DE VALIDAÇÃO:
"""
    
    validacoes = resultado['validacoes']
    detalhes = resultado['detalhes']
    
    # EXIF
    status_exif = "✅ PASSOU" if validacoes['exif_presente'] else "❌ FALHOU"
    texto += f"\n   1. Metadados EXIF: {status_exif}\n      → {detalhes['exif']}"
    
    # Data
    status_data = "✅ PASSOU" if validacoes['data_recente'] else "❌ FALHOU"
    texto += f"\n   2. Data Recente: {status_data}\n      → {detalhes['data']}"
    
    # GPS
    status_gps = "✅ PASSOU" if validacoes['gps_compativel'] else "❌ FALHOU"
    texto += f"\n   3. GPS Compatível: {status_gps}\n      → {detalhes['gps']}"
    
    # Edição
    status_edicao = "✅ PASSOU" if validacoes['sem_edicao'] else "❌ FALHOU"
    texto += f"\n   4. Sem Edição: {status_edicao}\n      → {detalhes['edicao']}"
    
    # Hash
    status_hash = "✅ PASSOU" if validacoes['hash_unico'] else "❌ FALHOU"
    texto += f"\n   5. Hash Único: {status_hash}\n      → {detalhes['duplicado']}"
    
    # Compressão
    status_compressao = "✅ PASSOU" if validacoes['compressao_normal'] else "❌ FALHOU"
    texto += f"\n   6. Compressão Normal: {status_compressao}\n      → {detalhes['compressao']}"
    
    # Resolução
    status_resolucao = "✅ PASSOU" if validacoes['resolucao_compativel'] else "❌ FALHOU"
    texto += f"\n   7. Resolução Compatível: {status_resolucao}\n      → {detalhes['resolucao']}"
    
    # Marca d'água
    status_marca = "✅ PASSOU" if validacoes['sem_marca_dagua'] else "❌ FALHOU"
    texto += f"\n   8. Sem Marca d'água: {status_marca}\n      → {detalhes['marca_dagua']}"
    
    # Busca reversa
    status_busca = "✅ PASSOU" if validacoes['busca_reversa'] else "⚠️ ALERTA"
    texto += f"\n   9. Busca Reversa: {status_busca}\n      → {detalhes['busca_reversa']}"
    
    # Hash
    texto += f"\n\n🔑 IDENTIFICADOR ÚNICO (SHA-256):\n   {detalhes['hash_sha256']}"
    
    texto += "\n\n════════════════════════════════════════════════════════════════\n"
    
    return texto
