"""
================================================================================================
    MÓDULO DE IA - COMPATIBILIDADE COM NOVO SISTEMA
================================================================================================

Este módulo mantém compatibilidade com código legado enquanto usa o novo classificador.

Redirecionamento:
  - classificar_problema_urbano() → usa novo classificador.py
  - calcular_nivel_risco() → usa nova lógica
  - calcular_acuracia_simulada() → mantém compatibilidade

O novo sistema (classificador.py) oferece:
  - 10 categorias específicas de problemas urbanos
  - Mapeamento semântico aprimorado
  - Descrições automáticas
  - Estrutura para expansão futura
"""

from __future__ import annotations

import random
from PIL.Image import Image

# Importar novo classificador
from modelo.classificador import (
    classificar_imagem,
    obter_categorias_suportadas,
    obter_descricao_categoria,
)

# Categorias legadas (mantém compatibilidade)
CATEGORIAS = [
    "Buraco na via",
    "Acúmulo de lixo",
    "Fiação exposta",
    "Enchente",
    "Outro",
]

# Mapeamento de risco por categoria
PESO_BASE_RISCO = {
    "Buraco na rua": 0.80,
    "Buraco com água acumulada": 0.90,
    "Buraco na calçada": 0.78,
    "Rachadura no asfalto": 0.75,
    "Rachadura em calçada": 0.70,
    "Alagamento": 0.92,
    "Afundamento de via": 0.88,
    "Tampa de bueiro aberta": 0.95,
    "Lixo acumulado": 0.65,
    "Não é problema urbano": 0.20,
    # Categorias legadas
    "Buraco na via": 0.80,
    "Acúmulo de lixo": 0.65,
    "Fiação exposta": 0.88,
    "Enchente": 0.95,
    "Outro": 0.35,
}


def preprocessar_imagem(pil_image: Image):
    """
    Wrapper mantém compatibilidade com código antigo.
    Nova implementação está em classificador.py
    """
    pass  # Implementação movida para classificador.py


def classificar_problema_urbano(pil_image: Image) -> tuple:
    """
    Interface compatível com versão antiga mantendo novas funcionalidades.
    
    Usa novo classificador com 10 categorias específicas de problemas urbanos.
    
    Args:
        pil_image: Imagem PIL em modo RGB.
    
    Returns:
        Tupla com (categoria, probabilidade_0_a_1, detalhes_modelo).
    """
    resultado = classificar_imagem(pil_image)
    
    # Converter para dicts para detalhes (mantém compatibilidade)
    detalhes = [
        {
            "classe_imagenet": d["classe_imagenet"],
            "prob": d["probabilidade"]
        }
        for d in resultado.detalhes_modelo
    ]
    
    # Retornar no formato antigo (categoria, prob 0-1, detalhes)
    return (resultado.categoria, resultado.confianca / 100.0, detalhes)


def calcular_nivel_risco(categoria: str, probabilidade: float) -> str:
    """
    Combina risco base da categoria + confiança da IA para decisão final.
    
    Args:
        categoria: Categoria do problema urbano.
        probabilidade: Confiança da classificação (0-1).
    
    Returns:
        String com nível de risco: "Alto", "Médio" ou "Baixo".
    """
    risco_base = PESO_BASE_RISCO.get(categoria, 0.4)
    
    # Combinar risco base com confiança da IA
    # Risco base: 65% | Confiança: 35%
    risco_numerico = risco_base * 0.65 + probabilidade * 0.35
    
    # Classificar em níveis
    if risco_numerico >= 0.80:
        return "Alto"
    elif risco_numerico >= 0.60:
        return "Médio"
    else:
        return "Baixo"


def calcular_acuracia_simulada(total_amostras: int) -> float:
    """
    Estimativa simulada de acurácia para demonstração científica.
    
    Simula convergência de acurácia conforme aumenta número de amostras.
    - Poucas amostras (< 50): maior incerteza
    - Amostras moderadas (50-150): acurácia aumenta
    - Muitas amostras (> 150): estabiliza próximo a 90%
    
    Args:
        total_amostras: Número total de amostras processadas.
    
    Returns:
        Float representando acurácia estimada (0.65 a 0.90).
    """
    if total_amostras == 0:
        return 0.0
    
    # Base de acurácia começa em 68%
    base = 0.68 + min(total_amostras, 150) * 0.0012
    
    # Adiciona pequeno ruído para simular variação natural
    ruido = random.uniform(-0.015, 0.015)
    
    # Retorna em range [0.65, 0.90]
    return round(min(0.90, max(0.65, base + ruido)), 4)
