"""
Módulo de IA para classificação de problemas urbanos.

Este arquivo usa MobileNetV2 pré-treinado em ImageNet como extrator de semântica visual.
Como ImageNet não possui classes urbanas exatas (buraco, fiação exposta etc.),
é aplicado um mapeamento científico por similaridade semântica entre classes previstas
pela rede e categorias do domínio urbano.
"""

from __future__ import annotations

from collections import defaultdict
import random

import numpy as np
from tensorflow.keras.applications.mobilenet_v2 import (
    MobileNetV2,
    decode_predictions,
    preprocess_input,
)
from tensorflow.keras.preprocessing import image as keras_image

# Carregamento único do modelo para evitar overhead por requisição.
MODEL = MobileNetV2(weights="imagenet")

CATEGORIAS = [
    "Buraco na via",
    "Acúmulo de lixo",
    "Fiação exposta",
    "Enchente",
    "Outro",
]

# Palavras-chave semânticas para aproximar classes ImageNet ao problema urbano.
MAPEAMENTO_SEMANTICO = {
    "Buraco na via": ["crater", "quarry", "valley", "stone_wall", "sandbar"],
    "Acúmulo de lixo": ["trash", "garbage_truck", "plastic_bag", "bin", "carton"],
    "Fiação exposta": ["pole", "electric", "chain", "cable", "wire"],
    "Enchente": ["seashore", "lakeside", "breakwater", "water", "dam"],
}

PESO_BASE_RISCO = {
    "Buraco na via": 0.75,
    "Acúmulo de lixo": 0.6,
    "Fiação exposta": 0.85,
    "Enchente": 0.95,
    "Outro": 0.4,
}


def preprocessar_imagem(pil_image):
    """Pré-processamento: redimensiona para 224x224 e normaliza para MobileNetV2."""
    pil_image = pil_image.resize((224, 224))
    arr = keras_image.img_to_array(pil_image)
    arr = np.expand_dims(arr, axis=0)
    return preprocess_input(arr)


def classificar_problema_urbano(pil_image):
    """
    Executa inferência em MobileNetV2 e adapta o resultado para categorias urbanas.

    Retorna:
      - categoria urbana
      - probabilidade (0-1)
      - detalhes das top-3 classes ImageNet para auditoria técnica
    """
    processed = preprocessar_imagem(pil_image)
    preds = MODEL.predict(processed, verbose=0)
    decoded = decode_predictions(preds, top=5)[0]

    score_por_categoria = defaultdict(float)
    detalhes_modelo = []

    for (_, class_name, prob) in decoded:
        detalhes_modelo.append({"classe_imagenet": class_name, "prob": round(float(prob), 4)})
        class_name_lower = class_name.lower()
        matched = False
        for categoria, chaves in MAPEAMENTO_SEMANTICO.items():
            if any(chave in class_name_lower for chave in chaves):
                score_por_categoria[categoria] += float(prob)
                matched = True
        if not matched:
            score_por_categoria["Outro"] += float(prob) * 0.7

    if not score_por_categoria:
        return "Outro", 0.3, detalhes_modelo

    categoria_escolhida, prob_escolhida = max(score_por_categoria.items(), key=lambda kv: kv[1])

    # Ajuste de probabilidade para permanecer em [0.35, 0.99], mantendo estabilidade.
    prob_normalizada = min(0.99, max(0.35, prob_escolhida))
    return categoria_escolhida, prob_normalizada, detalhes_modelo


def calcular_nivel_risco(categoria: str, probabilidade: float) -> str:
    """Combina risco base da categoria + confiança da IA para decidir nível final."""
    risco_num = PESO_BASE_RISCO.get(categoria, 0.4) * 0.65 + probabilidade * 0.35
    if risco_num >= 0.82:
        return "Alto"
    if risco_num >= 0.62:
        return "Médio"
    return "Baixo"


def calcular_acuracia_simulada(total_amostras: int) -> float:
    """
    Estimativa simulada de acurácia para demonstração científica.

    Cenário: assume validação humana em amostras recentes.
    Com poucas amostras, maior incerteza; com mais amostras, convergência.
    """
    if total_amostras == 0:
        return 0.0

    base = 0.68 + min(total_amostras, 150) * 0.0012
    ruído = random.uniform(-0.015, 0.015)
    return round(min(0.9, max(0.65, base + ruído)), 4)
