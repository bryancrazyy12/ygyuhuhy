"""
================================================================================
    GERADOR DE DESCRIÇÕES AUTOMÁTICAS
================================================================================

Módulo responsável por gerar descrições textuais detalhadas sobre problemas
urbanos identificados na imagem.

RECURSOS:
  - Descrições em português (pt-BR)
  - Contexto adaptativo baseado em categoria
  - Recomendações de ação
  - Avisos de segurança
  - Formatação estruturada

FUTURO:
  - Suporte a múltiplos idiomas
  - Descrições customizáveis por região
  - Integração com dados históricos
  - Análise de tendências de problemas
"""

from __future__ import annotations


class GeradorDescricoes:
    """
    Gera descrições textuais automáticas para problemas urbanos.
    
    Estrutura:
    - Descrição do problema (O quê?)
    - Impacto (Por quê é problema?)
    - Localização (Onde?)
    - Recomendação (O quê fazer?)
    - Avisos (Atenção especial?)
    """
    
    # Descrições detalhadas por categoria
    DESCRICOES_DETALHADAS = {
        "Buraco na rua": {
            "titulo": "Buraco na Via Pública",
            "descricao": (
                "Deterioração da superfície asfáltica da via, formando cavidade ou "
                "depressão no leito da rua. Este tipo de dano compromete a integridade "
                "estrutural da via e representa risco significativo."
            ),
            "impacto": (
                "Aumenta riscos de acidentes veiculares, danos a frotas de transporte, "
                "desconforto para passageiros, possíveis lesões corporais. Também facilita "
                "infiltração de água que agrava o problema."
            ),
            "recomendacoes": [
                "Isolamento da área para evitar acidentes",
                "Inspeção técnica com georradar para avaliar extensão do dano",
                "Reparo estrutural do pavimento",
                "Aplicação de massa asfáltica ou reconstrução da camada"
            ],
            "avisos": [
                "⚠️ RISCO DE ACIDENTE: Buracos podem causar perda de controle de veículo",
                "⚠️ CASCATA DE DANOS: Água acumulada acelera degradação"
            ],
            "urgencia": "Alta"
        },
        
        "Buraco com água acumulada": {
            "titulo": "Buraco na Via com Acúmulo de Água",
            "descricao": (
                "Pothole com presença de água estagnada. A combinação aumenta "
                "exponencialmente os riscos, pois a água mascara a profundidade do buraco "
                "e compromete sistemas de drenagem municipais."
            ),
            "impacto": (
                "Risco crítico de acidentes (condutor não vê profundidade). Proliferação "
                "de insetos vetores (dengue, zika). Contaminação de solo. Danos estruturais "
                "mais rápidos na via. Impacto em mobilidade urbana."
            ),
            "recomendacoes": [
                "URGENTE: Isolamento imediato da área com sinalização",
                "Drenagem e secagem do local",
                "Inspeção completa do sistema de drenagem",
                "Reparo estrutural completo",
                "Monitoramento pós-intervenção"
            ],
            "avisos": [
                "🚨 CRÍTICO: Risco elevado de acidentes graves",
                "⚠️ SAÚDE PÚBLICA: Água estagnada é vetor de doenças",
                "⚠️ CONTAMINAÇÃO: Possível contaminação do lençol freático"
            ],
            "urgencia": "Crítica"
        },
        
        "Buraco na calçada": {
            "titulo": "Buraco na Calçada/Passeio Público",
            "descricao": (
                "Deterioração no pavimento destinado a pedestres. Afeta principalmente "
                "mobilidade de pedestres, idosos, cadeirantes e pessoas com deficiência "
                "visual ou motora."
            ),
            "impacto": (
                "Exclusão de pessoas com deficiência. Risco de quedas e lesões. Violação "
                "de direitos de acessibilidade. Danos a cadeiras de rodas e bengalas. "
                "Impacto na mobilidade urbana acessível."
            ),
            "recomendacoes": [
                "Sinalização imediata e proteção da área",
                "Avaliação de acessibilidade",
                "Reparo prioritário (lei de acessibilidade)",
                "Garantir continuidade da accessed pedestres"
            ],
            "avisos": [
                "♿ ACESSIBILIDADE: Viola lei de acessibilidade",
                "⚠️ QUEDAS: Risco principalmente para idosos e pessoas com deficiência",
                "⚠️ MOBILIDADE: Impede circulação segura de pedestres"
            ],
            "urgencia": "Alta"
        },
        
        "Rachadura no asfalto": {
            "titulo": "Rachadura/Fissura no Asfalto da Via",
            "descricao": (
                "Fissuras ou rachaduras superficiais na camada asfáltica. Embora inicialmente "
                "pareça menor que um buraco, é estágio precoce de degradação estrutural e "
                "permite infiltração de água."
            ),
            "impacto": (
                "Degradação progressiva da via. Infiltração de água acelera danos estruturais. "
                "Risco de evolução para buracos maiores. Aumento de custos futuros se não "
                "reparado preventivamente."
            ),
            "recomendacoes": [
                "Manutenção preventiva (selagem de fissuras)",
                "Aplicação de massa ou massa asfáltica de vedação",
                "Monitoramento para detectar progressão",
                "Recapeamento se dano for extenso"
            ],
            "avisos": [
                "⚠️ PREVENTIVO: Reparar agora evita custos maiores depois",
                "💧 ÁGUA: Fissuras permitem infiltração que piora degradação"
            ],
            "urgencia": "Média"
        },
        
        "Rachadura em calçada": {
            "titulo": "Rachadura na Calçada/Passeio",
            "descricao": (
                "Fissuras no pavimento do passeio público. Afeta principalmente pedestres "
                "e se não reparado, evolui para buracos nas calçadas."
            ),
            "impacto": (
                "Risco de tropeços e quedas. Impacto visual urbano. Violação de padrões "
                "de acessibilidade. Degradação progressiva. Hazard para pessoas com "
                "mobilidade reduzida."
            ),
            "recomendacoes": [
                "Sinalização e proteção da área",
                "Avaliação estrutural",
                "Reparo com vedação de fissuras",
                "Recapeamento se necessário",
                "Melhorar drenagem se associado"
            ],
            "avisos": [
                "⚠️ QUEDA: Risco especial para idosos e crianças"
            ],
            "urgencia": "Média"
        },
        
        "Alagamento": {
            "titulo": "Alagamento em Via ou Área Pública",
            "descricao": (
                "Acúmulo anormal de água em via pública ou área urbana, frequentemente "
                "causado por deficiência de drenagem, chuvas intensas ou bloqueios de "
                "sistema de drenagem."
            ),
            "impacto": (
                "Impedimento ao trânsito. Proliferação de insetos vetores. Contaminação "
                "de solo e água. Risco de doenças (dengue, leptospirose, cólera). "
                "Danos a propriedades privadas e públicas. Impacto em lojas e residências "
                "próximas."
            ),
            "recomendacoes": [
                "Investigação imediata de causa (bloqueios, sistema de drenagem)",
                "Desobstrução de sarjetas e bueiros",
                "Limpeza e manutenção de sistema de drenagem",
                "Isolamento da área para evitar contaminação",
                "Tratamento sanitário da água",
                "Análise de drenagem municipal"
            ],
            "avisos": [
                "🚨 SAÚDE PÚBLICA: Alto risco de epidemia",
                "💧 CONTAMINAÇÃO: Risco microbiológico elevado",
                "⚠️ TRÂNSITO: Impedimento total ou parcial da via"
            ],
            "urgencia": "Crítica"
        },
        
        "Afundamento de via": {
            "titulo": "Afundamento ou Subsistência da Via",
            "descricao": (
                "Depressão em grade área da via, não localizada, indicando problemas "
                "estruturais profundos. Pode indicar colapso de tubulações subterrâneas, "
                "erosão, ou falha de fundação."
            ),
            "impacto": (
                "Risco crítico de acidentes graves (capotamento, perda de controle). "
                "Indicador de problemas estruturais sérios. Pode evoluir para colapso "
                "total da via. Risco de danos a infraestruturas subterrâneas."
            ),
            "recomendacoes": [
                "🚨 ISOLAMENTO IMEDIATO da área com sinalização e tapume",
                "Interdição da via se necessário",
                "Inspeção completa com georradar",
                "Investigação de redes subterrâneas",
                "Diagnóstico de causa raiz",
                "Reconstrução estrutural profunda"
            ],
            "avisos": [
                "🚨 CRÍTICO: Risco de colapso total da estrutura",
                "⚠️ INFRAESTRUTURA: Pode afetar redes subterrâneas",
                "⚠️ SEGURANÇA: Potencial para acidentes muito graves"
            ],
            "urgencia": "Crítica"
        },
        
        "Tampa de bueiro aberta": {
            "titulo": "Tampa de Bueiro ou Acesso Aberto/Faltante",
            "descricao": (
                "Tampa de acesso de rede de água, esgoto ou drenagem sem cobertura. "
                "Representa perigo imediato de queda e acesso não controlado a redes "
                "subterrâneas."
            ),
            "impacto": (
                "Risco imediato de queda para pedestre ou motociclista. Risco de morte. "
                "Contaminação de redes. Vazamentos. Possibilidade de envenenamento por gases. "
                "Acesso de animais e contaminantes às redes."
            ),
            "recomendacoes": [
                "🚨 FECHAMENTO IMEDIATO com sinalização de perigo",
                "Isolamento físico da área",
                "Localização de responsável pela manutenção da rede",
                "Verificação imediata de integridade da rede",
                "Reposição de tampa e vedação"
            ],
            "avisos": [
                "🚨 MORTE: Risco de queda fatal",
                "☠️ GASES: Possível acúmulo de gases tóxicos",
                "⚠️ CONTAMINAÇÃO: Risco de contaminação microbiológica"
            ],
            "urgencia": "Crítica"
        },
        
        "Lixo acumulado": {
            "titulo": "Acúmulo de Lixo em Via ou Área Pública",
            "descricao": (
                "Resíduos sólidos acumulados em espaço público. Resulta em degradação "
                "visual, risco sanitário e compromete limpeza urbana."
            ),
            "impacto": (
                "Poluição visual. Proliferação de roedores e insetos vetores. Contaminação "
                "do solo. Risco sanitário. Impacto em qualidade de vida urbana. Atração "
                "de pessoas em situação de rua e catadores informais."
            ),
            "recomendacoes": [
                "Recolhimento imediato de resíduos",
                "Limpeza e higienização da área",
                "Investigação de origem do lixo",
                "Aplicação de desinfeção",
                "Identificação de ponto de descarte irregular",
                "Implementação de coleta seletiva se aplicável"
            ],
            "avisos": [
                "⚠️ SAÚDE: Risco de proliferação de vetores",
                "🦟 DENGUE/ZIKA: Criadouros potenciais de mosquitos"
            ],
            "urgencia": "Alta"
        },
        
        "Não é problema urbano": {
            "titulo": "Imagem Não Corresponde a Problema Urbano",
            "descricao": (
                "A imagem analisada não corresponde a um problema urbano detectável nos "
                "padrões do sistema. Para uma denúncia válida, favor enviar foto clara "
                "e bem iluminada de problema urbano material."
            ),
            "impacto": (
                "Denúncia não processada. Para uso do sistema, necessário conformidade "
                "com categorias aceitáveis."
            ),
            "recomendacoes": [
                "Tirar foto mais clara e bem iluminada",
                "Garantir que problema urbano seja visível",
                "Reenviar imagem com melhor ângulo",
                "Consultar exemplos de problemas válidos"
            ],
            "avisos": [
                "ℹ️ DICA: Tire foto de dia, bem iluminada, com foco claro"
            ],
            "urgencia": "Informacional"
        }
    }
    
    @classmethod
    def gerar_descricao_completa(cls, categoria: str) -> str:
        """
        Gera descrição completa e estruturada para uma categoria.
        
        Args:
            categoria: Nome da categoria.
        
        Returns:
            String formatada com descrição completa.
        """
        dados = cls.DESCRICOES_DETALHADAS.get(categoria, {})
        if not dados:
            return f"Problema urbano identificado: {categoria}"
        
        texto = f"""
╔════════════════════════════════════════════════════════════════╗
║  {dados['titulo'].center(60)}  ║
╚════════════════════════════════════════════════════════════════╝

📋 DESCRIÇÃO DO PROBLEMA:
{cls._formatar_paragrafo(dados['descricao'])}

⚠️  IMPACTO:
{cls._formatar_paragrafo(dados['impacto'])}

🛠️  RECOMENDAÇÕES:
{cls._formatar_lista(dados['recomendacoes'])}

⚙️ AVISOS E ALERTAS:
{cls._formatar_lista(dados['avisos'])}

🔴 NÍVEL DE URGÊNCIA: {dados['urgencia']}
"""
        return texto
    
    @classmethod
    def gerar_descricao_simples(cls, categoria: str) -> str:
        """
        Gera descrição simples em uma linha.
        
        Args:
            categoria: Nome da categoria.
        
        Returns:
            String com descrição simples.
        """
        dados = cls.DESCRICOES_DETALHADAS.get(categoria, {})
        return dados.get('descricao', f"Problema identificado: {categoria}")
    
    @staticmethod
    def _formatar_paragrafo(texto: str, largura: int = 60) -> str:
        """Formata parágrafo com quebra de linhas."""
        palavras = texto.split()
        linhas = []
        linha_atual = ""
        
        for palavra in palavras:
            if len(linha_atual) + len(palavra) + 1 <= largura:
                linha_atual += palavra + " "
            else:
                if linha_atual:
                    linhas.append(linha_atual.strip())
                linha_atual = palavra + " "
        
        if linha_atual:
            linhas.append(linha_atual.strip())
        
        return "\n".join(f"  {linha}" for linha in linhas)
    
    @staticmethod
    def _formatar_lista(itens: list[str]) -> str:
        """Formata lista de itens."""
        return "\n".join(f"  • {item}" for item in itens)


def gerar_descricao(categoria: str, detalhada: bool = True) -> str:
    """
    Interface pública para gerar descrição.
    
    Args:
        categoria: Categoria do problema.
        detalhada: Se True, retorna descrição completa; se False, simples.
    
    Returns:
        String com descrição.
    """
    if detalhada:
        return GeradorDescricoes.gerar_descricao_completa(categoria)
    else:
        return GeradorDescricoes.gerar_descricao_simples(categoria)
