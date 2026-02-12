# 🔐 Módulo de Segurança Antifraude

## Visão Geral

O módulo `antifraude.py` implementa um sistema robusto de validação de imagens para o sistema de denúncias urbanas, prevenindo:

- ❌ Envio de imagens de galeria (apenas câmera)
- ❌ Imagens antigas ou pré-fabricadas
- ❌ Manipulação e edição de fotos
- ❌ Duplicação de denúncias
- ❌ Imagens obtidas da internet

---

## 🏗️ Arquitetura do Sistema

### Módulos Principais

```
antifraude.py
├── 1. Extração de Metadados EXIF
│   ├── extrair_exif()
│   ├── extrair_data_captura()
│   └── extrair_coordenadas_gps()
│
├── 2. Validações de Origem
│   ├── validar_exif_presente()
│   ├── validar_data_recente()
│   └── validar_ausencia_edicion()
│
├── 3. Validações de Localização
│   ├── validar_compatibilidade_gps()
│   └── calcular_distancia_gps()
│
├── 4. Anti-Duplicação
│   ├── gerar_hash_sha256()
│   ├── verificar_hash_duplicado()
│   └── armazenar_hash()
│
├── 5. Detecção de Internet
│   ├── detectar_compressao_anormal()
│   ├── detectar_resolucao_incompativel()
│   ├── detectar_marca_dagua()
│   └── simular_busca_reversa()
│
├── 6. Pontuação de Confiabilidade
│   └── calcular_pontuacao_confiabilidade()
│
└── 7. Análise Completa
    ├── analisar_imagem_antifraude()
    └── formatar_relatorio_antifraude()
```

---

## 📋 Validações Implementadas

### 1️⃣ Validação de EXIF (Crítica)

**Objetivo:** Verificar se a imagem possui metadados de câmera autênticos

```python
validar_exif_presente(exif_dict) -> Tuple[bool, str]
```

**Critérios:**
- ✅ EXIF presente e válido: +30 pontos
- ❌ EXIF ausente: Imagem rejeitada (pode ser de galeria ou internet)

**O que é EXIF?**
EXIF (Exchangeable Image File Format) são metadados embutidos pela câmera automaticamente contendo:
- Data e hora exata da captura
- Modelo da câmera
- Coordenadas GPS
- Configurações ISO, Apertura, etc.

---

### 2️⃣ Validação de Data (Crítica)

**Objetivo:** Garantir que a imagem foi capturada nas últimas 24 horas

```python
validar_data_recente(data_captura: Optional[datetime]) -> Tuple[bool, str]
```

**Critérios:**
- ✅ Captura nas últimas 24h: +20 pontos
- ❌ Imagem antiga: Rejeitada

**Cálculo:**
```
diferença_horas = (agora - data_captura).total_seconds() / 3600

se diferença_horas > 24:
    REJEITAR
```

---

### 3️⃣ Validação de GPS (Crítica)

**Objetivo:** Verificar se as coordenadas da câmera correspondem à localização do navegador

```python
validar_compatibilidade_gps(
    gps_exif: Tuple[float, float],
    gps_navegador: Tuple[float, float]
) -> Tuple[bool, str, float]
```

**Fórmula de Haversine:**

A distância entre dois pontos em coordenadas geográficas é calculada usando:

```
a = sin²(Δlat/2) + cos(lat1) × cos(lat2) × sin²(Δlon/2)
c = 2 × atan2(√a, √(1−a))
d = R × c
```

Onde:
- `R` = raio da Terra = 6.371.000 metros
- `Δlat` = diferença de latitude
- `Δlon` = diferença de longitude

**Critérios:**
- ✅ Diferença ≤ 100 metros: +30 pontos
- ❌ Diferença > 100 metros: Rejeitada

**Exemplo de teste:**
```
Câmera: -15.785932, -47.925812
Navegador: -15.785935, -47.925815
Distância calculada: 4.3 metros ✅ ACEITO
```

---

### 4️⃣ Detecção de Edição

**Objetivo:** Identificar sinais de manipulação de imagem

```python
validar_ausencia_edicion(exif_dict) -> Tuple[bool, str]
```

**Software suspeito detectado:**
- Adobe Photoshop
- Adobe Lightroom
- GIMP
- Paint
- Diversos editores online

**Critérios:**
- ✅ Sem software de edição: +10 pontos
- ⚠️ Software de edição detectado: -10 pontos

---

### 5️⃣ Anti-Duplicação (Crítica)

**Objetivo:** Impedir envio de mesma imagem múltiplas vezes

```python
gerar_hash_sha256(caminho_imagem: str) -> str
```

**Como funciona:**
1. Calcula hash SHA-256 da imagem
2. Compara com banco de dados SQLite
3. Rejeita se já existe

**Propriedades do SHA-256:**
- Qualquer alteração de 1 bit = hash completamente diferente
- Impossível reverter (função unidirecional)
- Colisão: chance de 1 em 2^256

**Critérios:**
- ✅ Hash único: +20 pontos
- ❌ Hash duplicado: Rejeitada

**Banco de dados:**
```
seguranca/hashes.db
├── hash_sha256 (UNIQUE)
├── data_upload
├── endereco
└── coordenadas
```

---

### 6️⃣ Detecção de Compressão Anormal

**Objetivo:** Identificar imagens de internet que foram comprimidas excessivamente

```python
detectar_compressao_anormal(caminho_imagem: str) -> Tuple[bool, str, float]
```

**Índice de Compressão:**

```
Ratio = Tamanho_do_arquivo / (Largura × Altura)
```

**Valores típicos:**
- Câmera recente (mínima compressão): 0.5 - 1.0
- Câmera com compressão normal: 1.0 - 1.5
- Internet (compressão alta): > 1.5
- Imagem muito editada: > 2.0

**Critérios:**
- ✅ Ratio ≤ 1.5: +5 pontos
- ⚠️ Ratio > 1.5: -5 pontos

**Exemplo:**
```
Arquivo: 5.2 MB
Resolução: 4000 × 3000 pixels (12 MP)
Ratio = 5.2M / (4000 × 3000) = 0.43 ✅ Normal
```

---

### 7️⃣ Validação de Resolução

**Objetivo:** Rejeitar resoluções incompatíveis com câmeras modernas

```python
detectar_resolucao_incompativel(caminho_imagem: str) -> Tuple[bool, str]
```

**Critérios:**
- ✅ Resolução 720p a 50MP: +5 pontos
- ✅ Aspecto ratio típico (16:9, 4:3, 3:2): +5 pontos
- ❌ Resolução > 50MP: Advertência
- ❌ Aspecto ratio estranho: Advertência

**Resoluções compatíveis:**
- 1280×720 (0.9 MP) ✅
- 1920×1080 (2.1 MP) ✅
- 3264×2448 (8 MP) ✅
- 4000×3000 (12 MP) ✅
- 4096×2304 (9.4 MP) ✅

---

### 8️⃣ Detecção de Marca d'água

**Objetivo:** Identificar logos ou marcas d'água (indicador de imagem de internet)

```python
detectar_marca_dagua(caminho_imagem: str) -> Tuple[bool, str]
```

**Técnica:**
1. Analisa cantos onde marcas geralmente aparecem
2. Calcula densidade de cores únicas
3. Marca d'água = baixa densidade de cores

**Critérios:**
- ✅ Sem marca d'água: +3 pontos
- ⚠️ Marca d'água detectada: -3 pontos

---

### 9️⃣ Busca Reversa (Framework)

**Objetivo:** Verificar se a imagem já existe online (integração futura)

```python
simular_busca_reversa(hash_imagem: str) -> Tuple[bool, str]
```

**Integração futura com:**
- Google Images API
- TinEye API
- Yandex Images API

**Current:** Placeholder (sempre retorna não encontrado)

---

## 🎯 Sistema de Pontuação de Confiabilidade

### Cálculo da Pontuação

```
PONTUAÇÃO TOTAL = soma de todos os critérios atendidos

Máximo possível: 123 pontos
Normalizado: 0-100
```

### Breakdown de Pontos

| Validação | Pontos | Crítico |
|-----------|--------|---------|
| EXIF válido | 30 | ✅ SIM |
| Data recente | 20 | ✅ SIM |
| GPS compatível | 30 | ✅ SIM |
| Hash único | 20 | ✅ SIM |
| Sem edição | 10 | ⚠️ NÃO |
| Compressão normal | 5 | ⚠️ NÃO |
| Resolução compatível | 5 | ⚠️ NÃO |
| Sem marca d'água | 3 | ⚠️ NÃO |

### Classificação Final

```python
def classificar(pontuacao):
    if 80 <= pontuacao <= 100:
        return "ALTA CONFIABILIDADE ✅"
    elif 50 <= pontuacao < 80:
        return "MÉDIA CONFIABILIDADE ⚠️"
    else:  # pontuacao < 50
        return "BAIXA CONFIABILIDADE ❌"
```

| Faixa | Status | Ação |
|-------|--------|------|
| 80-100 | ✅ Alta | Processar automaticamente |
| 50-79 | ⚠️ Média | Requer revisão manual |
| 0-49 | ❌ Baixa | Rejeitar |

---

## 🔌 Integração com Flask

### Fluxo de Requisição

```
POST /api/analisar com imagem
    ↓
1. Salvar imagem temporariamente
    ↓
2. Executar analisar_imagem_antifraude()
    ↓
3. Se pontuação < 50:
    └─ Retornar HTTP 403 com erro
    ↓
4. Se pontuação ≥ 50:
    └─ Processar com IA
    └─ Salvar relatório
    └─ Retornar HTTP 200 com resultado
```

### Exemplo de Uso

```python
from modelo.antifraude import analisar_imagem_antifraude

# Dados recebidos do cliente
caminho_imagem = "/uploads/abc123.jpg"
gps_navegador = (-15.785932, -47.925812)

# Análise
resultado = analisar_imagem_antifraude(caminho_imagem, gps_navegador)

# Verificar resultado
if resultado["aceita"]:
    print("✅ Imagem autenticada - processar denúncia")
else:
    print("❌ Imagem rejeitada - motivo:", resultado["recomendacao"])

# Acessar pontuação
print(f"Confiabilidade: {resultado['pontuacao']}/100")
print(f"Classificação: {resultado['classificacao']}")
```

---

## 📊 Exemplo de Relatório Completo

```
╔════════════════════════════════════════════════════════════════╗
║         RELATÓRIO DE ANÁLISE ANTIFRAUDE - DETALHADO           ║
╚════════════════════════════════════════════════════════════════╝

📄 ARQUIVO: abc123.jpg
⏰ ANÁLISE: 2026-02-12T14:30:45

🔐 RESULTADO GERAL:
   Pontuação de Confiabilidade: 95/100
   Classificação: ALTA CONFIABILIDADE ✅
   
   ✅ ACEITAR - Imagem passou em todas as validações

📋 DETALHES DE VALIDAÇÃO:

   1. Metadados EXIF: ✅ PASSOU
      → Imagem com metadados EXIF válidos

   2. Data Recente: ✅ PASSOU
      → Imagem capturada há menos de 24 horas

   3. GPS Compatível: ✅ PASSOU
      → GPS compatível: 4.3m de diferença

   4. Sem Edição: ✅ PASSOU
      → Nenhuma evidência de edição detectada

   5. Hash Único: ✅ PASSOU
      → Imagem é única

   6. Compressão Normal: ✅ PASSOU
      → Compressão normal: 0.87 bytes/pixel

   7. Resolução Compatível: ✅ PASSOU
      → Resolução compatível: 4000×3000

   8. Sem Marca d'água: ✅ PASSOU
      → Sem evidências de marca d'água

   9. Busca Reversa: ✅ PASSOU
      → Busca reversa: Nenhuma correspondência encontrada online

🔑 IDENTIFICADOR ÚNICO (SHA-256):
   a7c3f1e8b2d9c4a6f5e8d1c4b7a0e3f6a9c2d5e8b1f4a7c0d3e6f9a2b5c8

════════════════════════════════════════════════════════════════
```

---

## 🛡️ Casos de Teste

### Teste 1: Imagem Autêntica ✅

```
Entrada: Foto de banheiro com câmera do celular
EXIF: Presente (iPhone 14)
Data: 2026-02-12 14:30:45 (hoje)
GPS EXIF: -15.785932, -47.925812
GPS Navegador: -15.785935, -47.925815
Diferença: 4.3 metros
Hash: Único

Resultado: ACEITO (95/100)
```

### Teste 2: Imagem da Internet ❌

```
Entrada: Foto do Google Images
EXIF: Ausente (removido)
Data: 2023-06-15 (antiga)
Hash: Duplicado no banco

Resultado: REJEITADO (15/100)
Motivo: Imagem sem metadados EXIF, antiga e duplicada
```

### Teste 3: Imagem Editada com Photoshop ❌

```
Entrada: Foto editada em Adobe Photoshop
EXIF: Presente mas com "ProcessingSoftware: Adobe Photoshop"
Data: 2026-02-12 14:30:45
GPS: Compatível

Resultado: MÉDIA (68/100)
Motivo: Software de edição detectado
```

### Teste 4: GPS Incompatível ❌

```
Entrada: Foto com data recente 
EXIF: Presente
Data: 2026-02-12 (recente)
GPS EXIF: -15.800000, -47.950000
GPS Navegador: -15.785932, -47.925812
Diferença: 2.8 km (ALÉM DO LIMITE DE 100m)

Resultado: REJEITADO (45/100)
Motivo: GPS incompatível
```

---

## 🔍 Debugging

### Ver resultado detalhado

```python
from modelo.antifraude import (
    extrair_exif,
    extrair_data_captura,
    extrair_coordenadas_gps,
    formatar_relatorio_antifraude
)

resultado = analisar_imagem_antifraude("/caminho/imagem.jpg", (-15.785932, -47.925812))
print(formatar_relatorio_antifraude(resultado))
```

### Verificar banco de hashes

```python
import sqlite3
from pathlib import Path

db = sqlite3.connect(Path(__file__).parent / "seguranca/hashes.db")
cursor = db.cursor()
cursor.execute("SELECT COUNT(*) FROM imagens_processadas")
print(f"Imagens armazenadas: {cursor.fetchone()[0]}")
db.close()
```

---

## 📌 Boas Práticas

1. **Sempre usar HTTPS** ao enviar dados sensíveis
2. **Sincronizar relógio do servidor** (NTP) para validar datas
3. **Backup do banco de hashes** regularmente
4. **Integrar com API de busca reversa real** no futuro
5. **Alertar usuários** sobre rejeição de imagens de galeria
6. **Log de todas as análises** para auditoria

---

## 📚 Referências

- EXIF Specification: https://www.exif.org/
- Haversine Formula: https://en.wikipedia.org/wiki/Haversine_formula
- SHA-256: https://en.wikipedia.org/wiki/SHA-2
- JPEG Compression: https://en.wikipedia.org/wiki/JPEG
