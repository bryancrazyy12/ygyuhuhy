"""
================================================================================
    EXEMPLOS PRÁTICOS - USANDO O NOVO SISTEMA DE CLASSIFICAÇÃO
================================================================================

Este arquivo contém exemplos de como usar o novo sistema de classificação
inteligente de problemas urbanos.

REQUERIMENTOS:
  - Flask rodando (python app.py)
  - Virtual environment ativado
  - Dependências instaladas (pip install -r requirements.txt)
"""

# ============================================================================
# EXEMPLO 1: Classificar Imagem Localmente
# ============================================================================

def exemplo_1_classificar_imagem_local():
    """Classificar uma imagem carregada localmente."""
    from PIL import Image
    from modelo.classificador import classificar_imagem
    
    # Carregar imagem
    imagem = Image.open("caminho/para/buraco.jpg").convert("RGB")
    
    # Classificar
    resultado = classificar_imagem(imagem)
    
    # Exibir resultado
    print(f"✓ Categoria: {resultado.categoria}")
    print(f"✓ Confiança: {resultado.confianca}%")
    print(f"✓ Descrição: {resultado.descricao}")
    print(f"✓ Detalhes Modelo:")
    for detalhe in resultado.detalhes_modelo:
        print(f"    - {detalhe['classe_imagenet']}: {detalhe['probabilidade']}")


# ============================================================================
# EXEMPLO 2: Usar o Classificador em Batch
# ============================================================================

def exemplo_2_processar_multiplas_imagens():
    """Processar múltiplas imagens em lote."""
    import os
    from pathlib import Path
    from PIL import Image
    from modelo.classificador import classificar_imagem
    
    # Diretório com imagens
    pasta_imagens = Path("dados/imagens_testes")
    
    # Processar cada imagem
    for arquivo in pasta_imagens.glob("*.jpg"):
        try:
            print(f"\n📸 Processando: {arquivo.name}")
            imagem = Image.open(arquivo).convert("RGB")
            resultado = classificar_imagem(imagem)
            
            print(f"   Categoria: {resultado.categoria}")
            print(f"   Confiança: {resultado.confianca}%")
            
        except Exception as e:
            print(f"   ❌ Erro: {e}")


# ============================================================================
# EXEMPLO 3: Obter Descrição Detalhada de Categoria
# ============================================================================

def exemplo_3_obter_descricoes():
    """Obter descrições completas para cada categoria."""
    from modelo.classificador import obter_categorias_suportadas, obter_descricao_categoria
    from modelo.descricoes_automaticas import gerar_descricao
    
    # Listar todas as categorias
    categorias = obter_categorias_suportadas()
    
    for categoria in categorias:
        print(f"\n{'='*70}")
        print(f"CATEGORIA: {categoria}")
        print(f"{'='*70}")
        
        # Descrição simples
        desc_simples = obter_descricao_categoria(categoria)
        print(f"\n📝 DESCRIÇÃO SIMPLES:\n{desc_simples}")
        
        # Descrição detalhada (quebra de linhas)
        desc_detalhada = gerar_descricao(categoria, detalhada=True)
        print(f"\n📋 DESCRIÇÃO DETALHADA:\n{desc_detalhada}")


# ============================================================================
# EXEMPLO 4: Integração com Flask - Requisição HTTP
# ============================================================================

def exemplo_4_requisicao_http():
    """Exemplo de como fazer requisição HTTP para o servidor Flask."""
    import requests
    
    # 1. Listar categorias
    print("1️⃣  LISTANDO CATEGORIAS...")
    response = requests.get("http://localhost:5000/api/categorias")
    categorias = response.json()
    print(f"   Total de categorias: {categorias['total']}")
    for cat in categorias['categorias']:
        print(f"   - {cat}")
    
    # 2. Obter descrição de uma categoria
    print("\n2️⃣  OBTENDO DESCRIÇÃO...")
    categoria_url = "Buraco%20na%20rua"
    response = requests.get(f"http://localhost:5000/api/descricoes/{categoria_url}")
    descricao = response.json()
    print(f"   Categoria: {descricao['categoria']}")
    print(f"   Descrição simples: {descricao['descricao_simples']}")
    
    # 3. Analisar imagem
    print("\n3️⃣  ANALISANDO IMAGEM...")
    with open("foto_buraco.jpg", "rb") as f:
        files = {"imagem": f}
        data = {
            "latitude": "-23.5505",
            "longitude": "-46.6333"
        }
        response = requests.post("http://localhost:5000/api/analisar", files=files, data=data)
    
    if response.status_code == 200:
        resultado = response.json()
        print(f"   ✓ ID: {resultado['id']}")
        print(f"   ✓ Tipo: {resultado['tipo_problema']}")
        print(f"   ✓ Confiança: {resultado['confianca_percentual']}%")
        print(f"   ✓ Risco: {resultado['nivel_risco']}")
    else:
        print(f"   ❌ Erro {response.status_code}: {response.text}")


# ============================================================================
# EXEMPLO 5: Validação e Tratamento de Erros
# ============================================================================

def exemplo_5_tratamento_erros():
    """Demonstra como tratar erros e validações."""
    from modelo.classificador import obter_categorias_suportadas
    
    categoria_teste = "Categoria Inexistente"
    categorias_validas = obter_categorias_suportadas()
    
    if categoria_teste in categorias_validas:
        print(f"✓ Categoria válida: {categoria_teste}")
    else:
        print(f"❌ Categoria não encontrada: {categoria_teste}")
        print(f"Categorias válidas:")
        for cat in categorias_validas:
            print(f"   - {cat}")


# ============================================================================
# EXEMPLO 6: Análise com Compatibilidade Legada
# ============================================================================

def exemplo_6_compatibilidade_legada():
    """Demonstra compatibilidade com código legado."""
    from PIL import Image
    from modelo.modelo_ia import (
        classificar_problema_urbano,
        calcular_nivel_risco,
        calcular_acuracia_simulada
    )
    
    # Carregar imagem
    imagem = Image.open("caminho/para/imagem.jpg").convert("RGB")
    
    # Interface legada ainda funciona
    categoria, confianca, detalhes = classificar_problema_urbano(imagem)
    
    print(f"Categoria: {categoria}")
    print(f"Confiança: {confianca} (0-1)")
    print(f"Detalhes: {detalhes}")
    
    # Calcular nível de risco
    nivel = calcular_nivel_risco(categoria, confianca)
    print(f"Nível de Risco: {nivel}")
    
    # Acurácia simulada
    acuracia = calcular_acuracia_simulada(total_amostras=100)
    print(f"Acurácia Simulada: {acuracia}")


# ============================================================================
# EXEMPLO 7: Pipeline Completo de Análise
# ============================================================================

def exemplo_7_pipeline_completo():
    """Demonstra o pipeline completo de análise."""
    from PIL import Image
    from pathlib import Path
    from modelo.classificador import classificar_imagem
    from modelo.descricoes_automaticas import gerar_descricao
    import json
    
    # Carregar imagem
    imagem = Image.open("teste.jpg").convert("RGB")
    
    # 1. Classificar
    resultado = classificar_imagem(imagem)
    
    # 2. Gerar descrição completa
    descricao_completa = gerar_descricao(resultado.categoria, detalhada=True)
    
    # 3. Montar relatório
    relatorio = {
        "categoria": resultado.categoria,
        "confianca": resultado.confianca,
        "descricao": descricao_completa,
        "detalhes_modelo": resultado.detalhes_modelo
    }
    
    # 4. Salvar resultado
    caminho_saida = Path("relatorial.json")
    with open(caminho_saida, "w", encoding="utf-8") as f:
        json.dump(relatorio, f, ensure_ascii=False, indent=2)
    
    print(f"✓ Relatório salvo em: {caminho_saida}")


# ============================================================================
# EXEMPLO 8: Monitoramento e Estatísticas
# ============================================================================

def exemplo_8_estatisticas_sistema():
    """Demonstra como obter estatísticas do sistema via API."""
    import requests
    
    # Obter estatísticas
    response = requests.get("http://localhost:5000/api/estatisticas")
    stats = response.json()
    
    print("📊 ESTATÍSTICAS DO SISTEMA")
    print(f"   Total de Denúncias: {stats['total_denuncias']}")
    print(f"   Acurácia Simulada: {stats['acuracia_simulada']}")
    print(f"\n   Por Categoria:")
    for cat, count in stats['por_categoria'].items():
        print(f"      - {cat}: {count}")
    print(f"\n   Por Nível de Risco:")
    for risco, count in stats['por_risco'].items():
        print(f"      - {risco}: {count}")


# ============================================================================
# EXECUTAR EXEMPLOS
# ============================================================================

if __name__ == "__main__":
    import sys
    
    exemplos = {
        "1": ("Classificar imagem local", exemplo_1_classificar_imagem_local),
        "2": ("Processar múltiplas imagens", exemplo_2_processar_multiplas_imagens),
        "3": ("Obter descrições detalhadas", exemplo_3_obter_descricoes),
        "4": ("Requisição HTTP", exemplo_4_requisicao_http),
        "5": ("Tratamento de erros", exemplo_5_tratamento_erros),
        "6": ("Compatibilidade legada", exemplo_6_compatibilidade_legada),
        "7": ("Pipeline completo", exemplo_7_pipeline_completo),
        "8": ("Estatísticas do sistema", exemplo_8_estatisticas_sistema),
    }
    
    print("\n🎯 EXEMPLOS DISPONÍVEIS:")
    for num, (desc, _) in exemplos.items():
        print(f"   {num}. {desc}")
    print(f"   q. Sair")
    
    while True:
        escolha = input("\nEscolha um exemplo (1-8 ou q): ").strip()
        
        if escolha == "q":
            print("Saindo...")
            break
        
        if escolha in exemplos:
            nome, funcao = exemplos[escolha]
            print(f"\n{'='*70}")
            print(f"EXECUTANDO: {nome.upper()}")
            print(f"{'='*70}\n")
            try:
                funcao()
            except Exception as e:
                print(f"❌ Erro: {e}")
            print(f"\n{'='*70}\n")
        else:
            print("❌ Opção inválida!")
