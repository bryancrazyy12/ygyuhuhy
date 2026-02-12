# Sistema Inteligente de Monitoramento Urbano com IA

Projeto científico demonstrativo para detecção automatizada de problemas urbanos via visão computacional, geolocalização e geração de relatório técnico para apoio à gestão municipal.

## 🎯 Objetivo científico
Desenvolver um sistema capaz de:
1. Receber imagem enviada por cidadão.
2. Validar autenticidade da imagem (módulo antifraude).
3. Associar coordenadas geográficas no momento da denúncia.
4. Classificar automaticamente o tipo de problema urbano com IA real (MobileNetV2).
5. Gerar relatório técnico formal para autoridades.
6. Exibir ocorrências em mapa interativo.
7. Consolidar estatísticas em dashboard.

## 🔐 Módulo Antifraude (Novo!)

Um sistema robusto de validação que impede:
- ❌ Envio de imagens de galeria (apenas câmera)
- ❌ Imagens antigas ou pré-fabricadas
- ❌ Manipulação e edição de fotos
- ❌ Duplicação de denúncias
- ❌ Imagens obtidas da internet

### Validações Implementadas

| Validação | Pontos | Descrição |
|-----------|--------|-----------|
| EXIF válido | 30 | Presença de metadados de câmera |
| Data recente | 20 | Captura nas últimas 24h |
| GPS compatível | 30 | Diferença ≤ 100m entre EXIF e navegador |
| Hash único | 20 | Sem duplicação anterior |
| Sem edição | 10 | Nenhum software de edição detectado |
| Compressão normal | 5 | Ratio ≤ 1.5 bytes/pixel |
| Resolução compatível | 5 | Aspecto ratio típico |
| Sem marca d'água | 3 | Sem logos ou watermarks |

### Classificação de Confiabilidade

```
80-100: ALTA CONFIABILIDADE ✅ → Aceita automaticamente
50-79:  MÉDIA CONFIABILIDADE ⚠️ → Requer revisão manual
0-49:   BAIXA CONFIABILIDADE ❌ → Rejeitada
```

### Como Funciona

1. **Extração de EXIF**: Lê metadados de câmera (data, GPS, software)
2. **Cálculo de Distância GPS**: Usa fórmula de Haversine para comparar coordenadas
3. **Detecção de Manipulação**: Procura por sinais de edição (Photoshop, GIMP, etc.)
4. **Anti-Duplicação**: Armazena hash SHA-256 em banco SQLite
5. **Análise de Compressão**: Detecta taxa de compressão anormal
6. **Validação de Resolução**: Rejeita resoluções incompatíveis com câmeras
7. **Busca Reversa**: Framework para integração com APIs externas

Para detalhes técnicos, consulte [ANTIFRAUDE.md](ANTIFRAUDE.md)

## 🧪 Metodologia

### 1) Aquisição dos dados de entrada
- O frontend coleta imagem + latitude/longitude (API de Geolocation do navegador).
- Os dados são enviados ao backend Flask por `fetch` em `multipart/form-data`.

### 2) Validação Antifraude
- A imagem passa por análise rigorosa de segurança antes de processamento.
- Extração de EXIF para validar origem, data e localização.
- Cálculo de hash SHA-256 para detecção de duplicatas.
- Análise de compressão e resolução para detectar imagens de internet.
- Se a imagem falhar (< 50/100 pontos), é rejeitada com HTTP 403.

### 3) Pré-processamento de imagem
- A imagem é redimensionada para `224x224`.
- Conversão para array e normalização com `preprocess_input` da MobileNetV2.

### 4) Inferência com IA
- O sistema usa **MobileNetV2 pré-treinada no ImageNet** (`weights='imagenet'`).
- São extraídas as top-5 classes previstas com probabilidade.
- Como ImageNet não contém classes urbanas específicas, aplica-se um **mapeamento semântico** para converter classes em categorias-alvo:
  - Buraco na via
  - Acúmulo de lixo
  - Fiação exposta
  - Enchente
  - Outro

### 5) Cálculo do nível de risco
- É usada uma combinação entre:
  - risco-base da categoria (prior de severidade), e
  - probabilidade retornada pela IA.
- Resultado categorizado em `Baixo`, `Médio` ou `Alto`.

### 6) Geocodificação reversa
- Coordenadas são convertidas em endereço aproximado com `geopy` + Nominatim.

### 7) Relatório técnico automático
Cada denúncia gera um relatório contendo:
- tipo de problema,
- probabilidade da IA,
- nível de risco,
- endereco aproximado,
- pontuação de confiabilidade antifraude,
- data/hora,
- coordenadas.

### 8) Avaliação de desempenho
- Foi implementado cálculo de **acurácia simulada** para cenário sem dataset rotulado local.
- A acurácia varia conforme o número de amostras analisadas, representando convergência esperada com validação humana progressiva.

## ✅ Justificativa científica
- **Transfer learning** com MobileNetV2 permite reaproveitar conhecimento visual robusto em contexto com poucos dados locais.
- A integração de geolocalização e relatório estruturado viabiliza resposta operacional por órgãos públicos.
- A visualização espacial via mapa melhora priorização de manutenção urbana.

## ⚠️ Limitações
- MobileNetV2 treinada no ImageNet não foi fine-tunada com dataset urbano específico.
- O mapeamento semântico pode gerar falsos positivos/negativos em cenários ambíguos.
- Acurácia exibida no dashboard é simulada para fins de prototipagem científica.
- Endereços dependem da disponibilidade/qualidade do serviço Nominatim.
- Módulo antifraude depende de EXIF válido (algumas câmeras podem remover metadados).
- O cálculo de busca reversa é um framework não integrado com APIs reais ainda.
- Banco de dados de hashes é local (não sincronizado entre múltiplos servidores).

## 🚀 Trabalhos futuros
- Treinamento supervisionado com dataset urbano rotulado real.
- Inclusão de segmentação de imagem para localização precisa do defeito.
- Detecção multimodal (imagem + texto da denúncia).
- Priorização inteligente por impacto populacional e histórico regional.
- Persistência robusta em banco relacional e trilha de auditoria.
- Integração com APIs de busca reversa reais (Google Images, TinEye, Yandex).
- Sincronização de hash entre múltiplos servidores para consistência.
- Análise de padrões de fraude com machine learning.
- Interface de revisão manual para imagens com confiabilidade média (50-79).

## 📁 Estrutura

```text
sistema-monitoramento-urbano/
│
├── app.py                          # Aplicação Flask principal
├── requirements.txt                # Dependências Python
├── README.md                       # Esta documentação
├── ANTIFRAUDE.md                   # Documentação detalhada do módulo antifraude
├── teste_antifraude.py             # Suite de testes interativa
│
├── modelo/
│   ├── __init__.py
│   ├── modelo_ia.py                # Classificação com MobileNetV2
│   └── antifraude.py               # Módulo de segurança antifraude
│
├── templates/
│   ├── index.html                  # Interface de denúncia
│   └── dashboard.html              # Dashboard de estatísticas
│
├── static/
│   ├── script.js                   # Lógica frontend
│   ├── dashboard.js                # Lógica dashboard
│   └── style.css                   # Estilos CSS
│
└── seguranca/
    └── hashes.db                   # Banco SQLite de hashes SHA-256 (criado automaticamente)
```

## ▶️ Como executar

```bash
cd sistema-monitoramento-urbano
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Acesse:
- `http://127.0.0.1:5000/` para envio e mapa.
- `http://127.0.0.1:5000/dashboard` para estatísticas.
