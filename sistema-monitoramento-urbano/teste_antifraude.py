"""
Exemplos de Teste do Módulo Antifraude

Execute este arquivo para testar as funcionalidades do módulo antifraude
com imagens de exemplo ou sua própria câmera.

Uso:
    python teste_antifraude.py
"""

from pathlib import Path
from datetime import datetime
from modelo.antifraude import (
    analisar_imagem_antifraude,
    formatar_relatorio_antifraude,
    extrair_exif,
    extrair_data_captura,
    extrair_coordenadas_gps,
    calcular_distancia_gps,
    gerar_hash_sha256,
    inicializar_banco_dados
)


def teste_exif_basico():
    """Teste de extração básica de EXIF"""
    print("\n" + "="*70)
    print("TESTE 1: Extração Básica de EXIF")
    print("="*70)
    
    # Caminho de uma imagem
    caminho = input("Digite o caminho da imagem: ").strip()
    
    if not Path(caminho).exists():
        print("❌ Arquivo não encontrado")
        return
    
    exif = extrair_exif(caminho)
    
    if not exif:
        print("⚠️ Imagem sem EXIF")
        return
    
    print("\n✅ EXIF encontrado:")
    for chave, valor in list(exif.items())[:10]:
        print(f"  • {chave}: {valor}")
    
    # Data
    data = extrair_data_captura(exif)
    print(f"\n📅 Data de Captura: {data}")
    
    # GPS
    gps = extrair_coordenadas_gps(exif)
    print(f"🗺️  Coordenadas GPS: {gps}")


def teste_distancia_gps():
    """Teste de cálculo de distância entre coordenadas"""
    print("\n" + "="*70)
    print("TESTE 2: Cálculo de Distância GPS (Haversine)")
    print("="*70)
    
    # Exemplos de teste
    testes = [
        {
            "nome": "Porto Feliz - Mesmo Local",
            "lat1": -15.785932,
            "lon1": -47.925812,
            "lat2": -15.785935,
            "lon2": -47.925815,
        },
        {
            "nome": "Porto Feliz - Próximo (50m)",
            "lat1": -15.785932,
            "lon1": -47.925812,
            "lat2": -15.784732,
            "lon2": -47.926812,
        },
        {
            "nome": "Porto Feliz - Distante (2km)",
            "lat1": -15.785932,
            "lon1": -47.925812,
            "lat2": -15.800000,
            "lon2": -47.950000,
        },
        {
            "nome": "Santos SP - Outra cidade",
            "lat1": -15.785932,  # Porto Feliz
            "lon1": -47.925812,
            "lat2": -23.961389,   # Santos
            "lon2": -46.333611,
        }
    ]
    
    print("\nCalculando distâncias entre pontos:")
    for teste in testes:
        dist = calcular_distancia_gps(teste["lat1"], teste["lon1"], teste["lat2"], teste["lon2"])
        status = "✅" if dist <= 100 else "❌" if dist > 100 else "⚠️"
        print(f"\n{status} {teste['nome']}")
        print(f"   Ponto 1: {teste['lat1']:.6f}, {teste['lon1']:.6f}")
        print(f"   Ponto 2: {teste['lat2']:.6f}, {teste['lon2']:.6f}")
        print(f"   Distância: {dist:.2f} metros")


def teste_hash_imagem():
    """Teste de geração de hash SHA-256"""
    print("\n" + "="*70)
    print("TESTE 3: Geração de Hash SHA-256")
    print("="*70)
    
    caminho = input("\nDigite o caminho da imagem: ").strip()
    
    if not Path(caminho).exists():
        print("❌ Arquivo não encontrado")
        return
    
    hash_imagem = gerar_hash_sha256(caminho)
    
    print(f"\n✅ Hash SHA-256 gerado:")
    print(f"   {hash_imagem}")
    print(f"\nComprimento: {len(hash_imagem)} caracteres")
    print("Padrão: hexadecimal (0-9, a-f)")


def teste_analise_completa():
    """Teste de análise antifraude completa"""
    print("\n" + "="*70)
    print("TESTE 4: Análise Completa de Antifraude")
    print("="*70)
    
    caminho = input("\nDigite o caminho da imagem: ").strip()
    
    if not Path(caminho).exists():
        print("❌ Arquivo não encontrado")
        return
    
    print("\nDigite as coordenadas GPS do navegador:")
    try:
        lat = float(input("Latitude: "))
        lon = float(input("Longitude: "))
    except ValueError:
        print("❌ Coordenadas inválidas")
        return
    
    gps_navegador = (lat, lon)
    
    print("\n⏳ Analisando imagem...")
    resultado = analisar_imagem_antifraude(caminho, gps_navegador)
    
    print("\n" + formatar_relatorio_antifraude(resultado))


def teste_banco_dados():
    """Teste do banco de dados de hashes"""
    print("\n" + "="*70)
    print("TESTE 5: Banco de Dados de Hashes")
    print("="*70)
    
    inicializar_banco_dados()
    
    import sqlite3
    from pathlib import Path as PathlibPath
    
    db_dir = PathlibPath(__file__).resolve().parent
    db_path = db_dir / "seguranca" / "hashes.db"
    
    print(f"\n📁 Banco de dados: {db_path}")
    
    if db_path.exists():
        conexao = sqlite3.connect(db_path)
        cursor = conexao.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM imagens_processadas")
        total = cursor.fetchone()[0]
        
        print(f"✅ Banco inicializado")
        print(f"📊 Total de imagens armazenadas: {total}")
        
        if total > 0:
            print("\n📋 Últimas 5 imagens:")
            cursor.execute("""
                SELECT hash_sha256, data_upload, endereco 
                FROM imagens_processadas 
                ORDER BY data_upload DESC 
                LIMIT 5
            """)
            
            for i, (hash_val, data, endereco) in enumerate(cursor.fetchall(), 1):
                print(f"\n{i}. {hash_val[:16]}...")
                print(f"   Data: {data}")
                print(f"   Local: {endereco}")
        
        conexao.close()
    else:
        print("❌ Banco não encontrado")


def menu_principal():
    """Menu interativo de testes"""
    while True:
        print("\n" + "="*70)
        print("TESTES DO MÓDULO ANTIFRAUDE - SISTEMA DE MONITORAMENTO URBANO")
        print("="*70)
        print("\nEscolha um teste:")
        print("  1. Extrair EXIF de uma imagem")
        print("  2. Calcular distância entre coordenadas GPS")
        print("  3. Gerar hash SHA-256 de imagem")
        print("  4. Análise completa de antifraude")
        print("  5. Ver banco de dados de hashes")
        print("  0. Sair")
        
        escolha = input("\nOpção: ").strip()
        
        if escolha == "1":
            teste_exif_basico()
        elif escolha == "2":
            teste_distancia_gps()
        elif escolha == "3":
            teste_hash_imagem()
        elif escolha == "4":
            teste_analise_completa()
        elif escolha == "5":
            teste_banco_dados()
        elif escolha == "0":
            print("\n✅ Saindo...")
            break
        else:
            print("❌ Opção inválida")


if __name__ == "__main__":
    print("\n" + "="*70)
    print("🔐 SUITE DE TESTES - MÓDULO ANTIFRAUDE")
    print("="*70)
    
    menu_principal()
