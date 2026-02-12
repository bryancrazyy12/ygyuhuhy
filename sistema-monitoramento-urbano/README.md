# Sistema Inteligente de Monitoramento Urbano com IA

Projeto científico demonstrativo para detecção automatizada de problemas urbanos via visão computacional, geolocalização e geração de relatório técnico para apoio à gestão municipal.

## 🎯 Objetivo científico
Desenvolver um sistema capaz de:
1. Receber imagem enviada por cidadão.
2. Associar coordenadas geográficas no momento da denúncia.
3. Classificar automaticamente o tipo de problema urbano com IA real (MobileNetV2).
4. Estimar nível de risco com base em categoria e confiança do modelo.
5. Gerar relatório técnico formal para autoridades.
6. Exibir ocorrências em mapa interativo.
7. Consolidar estatísticas em dashboard.

## 🧪 Metodologia

### 1) Aquisição dos dados de entrada
- O frontend coleta imagem + latitude/longitude (API de Geolocation do navegador).
- Os dados são enviados ao backend Flask por `fetch` em `multipart/form-data`.

### 2) Pré-processamento de imagem
- A imagem é redimensionada para `224x224`.
- Conversão para array e normalização com `preprocess_input` da MobileNetV2.

### 3) Inferência com IA
- O sistema usa **MobileNetV2 pré-treinada no ImageNet** (`weights='imagenet'`).
- São extraídas as top-5 classes previstas com probabilidade.
- Como ImageNet não contém classes urbanas específicas, aplica-se um **mapeamento semântico** para converter classes em categorias-alvo:
  - Buraco na via
  - Acúmulo de lixo
  - Fiação exposta
  - Enchente
  - Outro

### 4) Cálculo do nível de risco
- É usada uma combinação entre:
  - risco-base da categoria (prior de severidade), e
  - probabilidade retornada pela IA.
- Resultado categorizado em `Baixo`, `Médio` ou `Alto`.

### 5) Geocodificação reversa
- Coordenadas são convertidas em endereço aproximado com `geopy` + Nominatim.

### 6) Relatório técnico automático
Cada denúncia gera um relatório contendo:
- tipo de problema,
- probabilidade da IA,
- nível de risco,
- endereço aproximado,
- data/hora,
- coordenadas.

### 7) Avaliação de desempenho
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

## 🚀 Trabalhos futuros
- Treinamento supervisionado com dataset urbano rotulado real.
- Inclusão de segmentação de imagem para localização precisa do defeito.
- Detecção multimodal (imagem + texto da denúncia).
- Priorização inteligente por impacto populacional e histórico regional.
- Persistência robusta em banco relacional e trilha de auditoria.

## 📁 Estrutura

```text
sistema-monitoramento-urbano/
│
├── app.py
├── modelo/
│   └── modelo_ia.py
├── requirements.txt
├── README.md
│
├── templates/
│   ├── index.html
│   └── dashboard.html
│
└── static/
    ├── script.js
    ├── style.css
    └── dashboard.js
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
