"""
================================================================================
    CLASSIFICADOR INTELIGENTE DE PROBLEMAS URBANOS
================================================================================

Módulo responsável pela classificação de imagens em categorias de problemas 
urbanos usando visão computacional.

ARQUITETURA:
  - Usa pré-treinamento em ImageNet (MobileNetV2) como extrator de features
  - Mapeamento semântico: aproxima classes ImageNet a categorias urbanas
  - Suporta teste com modo simulado (quando TensorFlow não está disponível)
  - Estruturado para futura expansão com treinamento fine-tuned

CATEGORIAS SUPORTADAS:
  1. Buraco na rua
  2. Buraco com água acumulada
  3. Buraco na calçada
  4. Rachadura no asfalto
  5. Rachadura em calçada
  6. Alagamento
  7. Afundamento de via
  8. Tampa de bueiro aberta
  9. Lixo acumulado
  10. Não é problema urbano

SAÍDA:
  - Categoria identificada (string)
  - Confiança percentual (0-100%)
  - Detalhes técnicos para auditoria
  - Descrição automática gerada
"""

from __future__ import annotations

from collections import defaultdict
from typing import NamedTuple
import numpy as np
from PIL.Image import Image


class ResultadoClassificacao(NamedTuple):
    """Estrutura padronizada de retorno de classificação."""
    categoria: str
    confianca: float  # 0-100
    detalhes_modelo: list[dict]
    descricao: str


class MapeamentoSemantico:
    """
    Define as relações semânticas entre classes ImageNet e problemas urbanos.
    
    Estratégia:
    - Palavras-chave para cada categoria
    - Pesos de confiança base
    - Fatores de ajuste por característica visual
    
    Futuro:
    - Carregar de arquivo externo (JSON)
    - Suportar múltiplos idiomas
    - Permitir customização por cidade/região
    """
    
    # Palavras-chave que associam classes ImageNet a problemas urbanos
    PALAVRAS_CHAVE = {
        "Buraco na rua": [
            "pothole", "crater", "hole", "pit", "damage", "asphalt",
            "pavement", "road", "surface", "break", "crack", "fracture"
        ],
        "Buraco com água acumulada": [
            "pothole", "water", "puddle", "flooding", "wet", "moisture",
            "accumulated_water", "swamp", "marsh"
        ],
        "Buraco na calçada": [
            "pothole", "sidewalk", "pavement", "pedestrian", "walkway",
            "damage", "crack", "break", "deterioration"
        ],
        "Rachadura no asfalto": [
            "crack", "fracture", "fissure", "asphalt", "damage",
            "pavement", "road", "surface", "deterioration"
        ],
        "Rachadura em calçada": [
            "crack", "fracture", "sidewalk", "pavement", "pedestrian",
            "damage", "deterioration", "concrete"
        ],
        "Alagamento": [
            "flood", "flooding", "water", "overflow", "inundation",
            "swamp", "marsh", "lake", "pond", "wet", "moisture"
        ],
        "Afundamento de via": [
            "subsidence", "sinking", "depression", "cavity", "pit",
            "damage", "road", "via", "asphalt", "collapse"
        ],
        "Tampa de bueiro aberta": [
            "manhole", "grate", "drain", "sewer", "metal", "underground",
            "open", "uncovered", "hazard", "danger"
        ],
        "Lixo acumulado": [
            "trash", "garbage", "waste", "litter", "refuse", "debris",
            "bin", "dump", "junk", "rubbish", "plastic_bag"
        ],
    }
    
    # Pesos base de confiança para cada categoria
    PESO_BASE_CONFIANCA = {
        "Buraco na rua": 0.85,
        "Buraco com água acumulada": 0.90,
        "Buraco na calçada": 0.82,
        "Rachadura no asfalto": 0.78,
        "Rachadura em calçada": 0.75,
        "Alagamento": 0.92,
        "Afundamento de via": 0.88,
        "Tampa de bueiro aberta": 0.86,
        "Lixo acumulado": 0.80,
    }
    
    # Descrições automáticas por categoria
    DESCRICOES_AUTOMATICAS = {
        "Buraco na rua": (
            "Foi identificado um buraco na via pública, "
            "que representa risco de acidentes para veículos e pedestres. "
            "Área necessita de reparo imediato."
        ),
        "Buraco com água acumulada": (
            "Foi identificado um buraco na via pública com acúmulo de água, "
            "potencializando o risco de acidentes e proliferação de doenças. "
            "Recomenda-se intervenção urgente."
        ),
        "Buraco na calçada": (
            "Foram detectados danos na calçada com formação de buracos, "
            "comprometendo a segurança de pedestres. "
            "Necessário reparo da infraestrutura."
        ),
        "Rachadura no asfalto": (
            "Foi identificada rachadura significativa no asfalto da via. "
            "A degradação progressiva necessita de manutenção preventiva "
            "para evitar danos estruturais maiores."
        ),
        "Rachadura em calçada": (
            "Detectada rachadura na estrutura da calçada. "
            "O dano compromete a mobilidade segura de pedestres, "
            "especialmente de pessoas com deficiência ou mobilidade reduzida."
        ),
        "Alagamento": (
            "Foi identificado alagamento em via pública, indicando "
            "possível problema de drenagem da área. "
            "Represente impedimento ao trânsito e risco de saúde pública."
        ),
        "Afundamento de via": (
            "Detectado afundamento ou subsistência da via. "
            "Representa risco crítico de acidentes. "
            "Recomenda-se interdição provisória da área para inspeção técnica."
        ),
        "Tampa de bueiro aberta": (
            "Foi detectada tampa de bueiro ou acesso de rede sem cobertura. "
            "Representa risco imediato de acidentes graves. "
            "Recomenda-se intervenção emergencial."
        ),
        "Lixo acumulado": (
            "Foram identificados resíduos acumulados no espaço público. "
            "O acúmulo de lixo compromete a saúde pública e a estética urbana. "
            "Necessário recolhimento imediato."
        ),
        "Não é problema urbano": (
            "A imagem analisada não corresponde a problema urbano detectável. "
            "Para uma denúncia válida, favor enviar imagem clara de problema "
            "urbano real (buraco, rachadura, alagamento, lixo, etc)."
        ),
    }
    
    @classmethod
    def obter_descricao(cls, categoria: str) -> str:
        """Retorna descrição automática para uma categoria."""
        return cls.DESCRICOES_AUTOMATICAS.get(
            categoria,
            "Problema urbano identificado. Recomenda-se análise local."
        )
    
    @classmethod
    def obter_peso_base(cls, categoria: str) -> float:
        """Retorna peso base de confiança para uma categoria."""
        return cls.PESO_BASE_CONFIANCA.get(categoria, 0.5)


class Classificador:
    """
    Classificador principal de problemas urbanos.
    
    Responsabilidades:
    - Carregar modelo de IA
    - Processar imagens
    - Mapear predições para categorias urbanas
    - Retornar resultados estruturados
    """
    
    def __init__(self):
        """Inicializa o classificador e o modelo de visão computacional."""
        self._inicializar_modelo()
    
    def _inicializar_modelo(self):
        """Tenta carregar TensorFlow, fallback para modo simulado."""
        try:
            from tensorflow.keras.applications.mobilenet_v2 import (
                MobileNetV2,
                decode_predictions,
                preprocess_input,
            )
            from tensorflow.keras.preprocessing import image as keras_image
            
            self.modelo = MobileNetV2(weights="imagenet")
            self.usar_tensorflow = True
            self.decode_predictions = decode_predictions
            self.preprocess_input = preprocess_input
            self.keras_image = keras_image
            print("✓ TensorFlow carregado com sucesso")
            
        except ImportError:
            # Modo simulado para ambientes sem TensorFlow
            self.usar_tensorflow = False
            print("⚠️  TensorFlow não disponível. Usando modo simulado.")
            
            # Mocks para funcionalidades
            self.modelo = None
            self.decode_predictions = self._mock_decode_predictions
            self.preprocess_input = lambda x: x / 255.0
            
            # Mock keras_image
            class MockKerasImage:
                @staticmethod
                def img_to_array(x):
                    return np.array(x).astype('float32')
            
            self.keras_image = MockKerasImage()
    
    def _mock_decode_predictions(self, predictions, top=5):
        """Simula retorno de decode_predictions quando TensorFlow não está disponível."""
        top_indices = np.argsort(predictions[0])[-top:][::-1]
        decoded = [(i, f"class_{i}", float(predictions[0][i])) for i in top_indices]
        return [decoded]
    
    def preprocessar_imagem(self, imagem_pil: Image) -> np.ndarray:
        """
        Pré-processa imagem para entrada em MobileNetV2.
        
        Args:
            imagem_pil: Imagem PIL aberta.
        
        Returns:
            Array numpy normalizado (224x224x3).
        """
        # Redimensionar para tamanho esperado por MobileNetV2
        imagem_pil = imagem_pil.resize((224, 224))
        
        # Converter para array numpy
        arr = self.keras_image.img_to_array(imagem_pil)
        
        # Adicionar dimensão de batch
        arr = np.expand_dims(arr, axis=0)
        
        # Normalizar para padrão MobileNetV2
        return self.preprocess_input(arr)
    
    def classificar(self, imagem_pil: Image) -> ResultadoClassificacao:
        """
        Classifica imagem em categoria de problema urbano.
        
        Arquitetura de decisão:
        1. Extrai features usando MobileNetV2
        2. Obtém top-5 predições ImageNet
        3. Mapeia para categorias urbanas usando palavras-chave semânticas
        4. Aplica pesos posicionais (primeiras predições têm mais peso)
        5. Normaliza confiança final
        
        Args:
            imagem_pil: Imagem PIL em RGB.
        
        Returns:
            ResultadoClassificacao com categoria, confiança e descrição.
        """
        # Pré-processar imagem
        imagem_processada = self.preprocessar_imagem(imagem_pil)
        
        # Fazer predição com modelo
        if self.usar_tensorflow:
            predicoes = self.modelo.predict(imagem_processada, verbose=0)
        else:
            # Modo simulado: gera predições aleatórias
            predicoes = np.random.dirichlet(np.ones(1000)) * 0.15
            predicoes = np.expand_dims(predicoes, axis=0)
        
        # Decodificar top-5 predições
        decoded = self.decode_predictions(predicoes, top=5)[0]
        
        # Mapear para categorias urbanas
        score_por_categoria = defaultdict(float)
        detalhes_modelo = []
        
        for idx, item in enumerate(decoded):
            # Extrair informações
            if self.usar_tensorflow:
                _, classe_imagenet, probabilidade = item
            else:
                _, classe_imagenet, probabilidade = item
            
            # Armazenar detalhes para auditoria
            detalhes_modelo.append({
                "classe_imagenet": classe_imagenet,
                "probabilidade": round(float(probabilidade), 4)
            })
            
            classe_lower = classe_imagenet.lower()
            
            # Peso decrescente por posição (melhores predições têm mais peso)
            peso_posicao = 1.0 - (idx * 0.15)
            
            # Verificar correspondência com categorias urbanas
            correspondeu = False
            for categoria, palavras_chave in MapeamentoSemantico.PALAVRAS_CHAVE.items():
                if any(palavra in classe_lower for palavra in palavras_chave):
                    score_por_categoria[categoria] += float(probabilidade) * peso_posicao
                    correspondeu = True
            
            # Se não correspondeu, aumentar peso de "Não é problema urbano"
            if not correspondeu:
                score_por_categoria["Não é problema urbano"] += float(probabilidade) * 0.3 * peso_posicao
        
        # Se nenhuma categoria foi encontrada, retornar "Não é problema urbano"
        if not score_por_categoria:
            categoria = "Não é problema urbano"
            confianca = 0.35
        else:
            # Selecionar categoria com maior score
            categoria, score = max(score_por_categoria.items(), key=lambda kv: kv[1])
            
            # Normalizar confiança em range [0.35, 0.98]
            # Score pode ter valores altos, normalizamos para percentagem
            confianca = min(0.98, max(0.35, score / 2.0))
        
        # Gerar descrição automática
        descricao = MapeamentoSemantico.obter_descricao(categoria)
        
        # Retornar resultado estruturado
        return ResultadoClassificacao(
            categoria=categoria,
            confianca=round(confianca * 100, 1),  # Converter a percentual
            detalhes_modelo=detalhes_modelo,
            descricao=descricao
        )


# ============================================================================
# FUNÇÕES PÚBLICAS - Interface simplificada
# ============================================================================

# Instância global do classificador (singleton pattern)
_classificador_instancia: Classificador | None = None


def _obter_classificador() -> Classificador:
    """Retorna instância única do classificador."""
    global _classificador_instancia
    if _classificador_instancia is None:
        _classificador_instancia = Classificador()
    return _classificador_instancia


def classificar_imagem(imagem_pil: Image) -> ResultadoClassificacao:
    """
    Interface pública para classificar uma imagem.
    
    Args:
        imagem_pil: Imagem PIL em modo RGB.
    
    Returns:
        ResultadoClassificacao com categoria, confiança e descrição.
    """
    classificador = _obter_classificador()
    return classificador.classificar(imagem_pil)


def obter_categorias_suportadas() -> list[str]:
    """Retorna lista de categorias suportadas."""
    categorias = list(MapeamentoSemantico.PALAVRAS_CHAVE.keys())
    categorias.append("Não é problema urbano")
    return categorias


def obter_descricao_categoria(categoria: str) -> str:
    """Retorna descrição para uma categoria específica."""
    return MapeamentoSemantico.obter_descricao(categoria)
