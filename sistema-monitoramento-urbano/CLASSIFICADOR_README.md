# 🏙️ Sistema de Classificação Inteligente de Problemas Urbanos

## 📋 Visão Geral

Sistema avançado de classificação de imagens usando **visão computacional e IA** para identificar automaticamente problemas urbanos a partir de fotos georreferenciadas.

### Características Principais

✅ **10 Categorias Específicas** de problemas urbanos  
✅ **Confiança Percentual** (0-100%)  
✅ **Descrições Automáticas** em português (BR)  
✅ **Mapeamento Semântico** avançado  
✅ **Modo Simulado** quando TensorFlow indisponível  
✅ **Análise Anti-fraude** integrada  
✅ **Estrutura Preparada** para treinamento próprio  

---

## 🎯 Categorias Suportadas

| ID | Categoria | Urgência | Descrição |
|---|---|---|---|
| 1 | **Buraco na rua** | Alta | Deterioração da via com cavidade no asfalto |
| 2 | **Buraco com água acumulada** | 🚨 Crítica | Buraco com água que aumenta riscos |
| 3 | **Buraco na calçada** | Alta | Danos na área de pedestres |
| 4 | **Rachadura no asfalto** | Média | Fissuras iniciais na via |
| 5 | **Rachadura em calçada** | Média | Fissuras no passeio público |
| 6 | **Alagamento** | 🚨 Crítica | Acúmulo anormal de água em via |
| 7 | **Afundamento de via** | 🚨 Crítica | Subsistência/colapso da estrutura |
| 8 | **Tampa de bueiro aberta** | 🚨 Crítica | Risco imediato de queda |
| 9 | **Lixo acumulado** | Alta | Resíduos em espaço público |
| 10 | **Não é problema urbano** | Informacional | Imagem não corresponde a problemas |

---

## 🏗️ Arquitetura do Sistema

### Fluxo de Processamento

```
[Imagem Enviada]
    ↓
[Validação Anti-fraude]
    ↓
[Pré-processamento (224x224)]
    ↓
[Extração de Features com MobileNetV2]
    ↓
[Mapeamento Semântico para Categorias Urbanas]
    ↓
[Cálculo de Confiança]
    ↓
[Geração de Descrição Automática]
    ↓
[Armazenamento e Relatório]
```

### Módulos Principais

#### 1️⃣ **classificador.py** - Núcleo de Classificação

Responsável por:
- Carregar modelo MobileNetV2 (pré-treinado em ImageNet)
- Mapear classes ImageNet → categorias urbanas
- Calcular confiança de classificação
- Interface padronizada de retorno

```python
from modelo.classificador import classificar_imagem

resultado = classificar_imagem(imagem_pil)
# RetIorna: ResultadoClassificacao(
#   categoria="Buraco na rua",
#   confianca=87.5,  # percentual
#   detalhes_modelo=[...],
#   descricao="..."
# )
```

**Características:**
- Suporta fallback para modo simulado sem TensorFlow
- Mapeamento semântico customizável
- NamedTuple para retorno estruturado
- Singleton pattern para eficiência

#### 2️⃣ **descricoes_automaticas.py** - Gerador de Descrições

Gera descrições estruturadas e detalhadas:

```python
from modelo.descricoes_automaticas import gerar_descricao

descricao_completa = gerar_descricao("Buraco na rua", detalhada=True)
descricao_simples = gerar_descricao("Buraco na rua", detalhada=False)
```

**Estrutura de Descrição:**
- 📋 **Descrição do problema** (O quê?)
- ⚠️ **Impacto** (Por quê é problema?)
- 🛠️ **Recomendações** (O quê fazer?)
- ⚙️ **Avisos e alertas** (Atenção especial?)
- 🔴 **Nível de urgência**

#### 3️⃣ **modelo_ia.py** - Interface de Compatibilidade

Mantém compatibilidade com código legado enquanto usa novo classificador:

```python
from modelo.modelo_ia import (
    classificar_problema_urbano,
    calcular_nivel_risco,
    calcular_acuracia_simulada,
    obter_descricao_problema
)

# Interface compatível com sistema antigo
categoria, confianca, detalhes = classificar_problema_urbano(imagem)
nivel_risco = calcular_nivel_risco(categoria, confianca)
```

---

## 🔌 Integração com Flask (app.py)

### Novos Endpoints

#### 1. Listar Categorias Suportadas

```bash
GET /api/categorias
```

**Resposta:**
```json
{
  "categorias": [
    "Buraco na rua",
    "Buraco com água acumulada",
    ...
  ],
  "total": 10,
  "descricao": "Lista de categorias de problemas urbanos detectáveis"
}
```

#### 2. Obter Descrição Completa

```bash
GET /api/descricoes/<categoria>
```

**Exemplo:**
```bash
curl "http://localhost:5000/api/descricoes/Buraco%20na%20rua"
```

**Resposta:**
```json
{
  "categoria": "Buraco na rua",
  "descricao_simples": "Foi identificado um buraco...",
  "descricao_detalhada": "╔════════════════════╗\n║  Buraco na Via...\n..."
}
```

#### 3. Analisar Imagem (Melhorado)

```bash
POST /api/analisar
Content-Type: multipart/form-data

{
  "imagem": <arquivo>,
  "latitude": -23.5505,
  "longitude": -46.6333
}
```

**Resposta Enriquecida:**
```json
{
  "id": "uuid",
  "tipo_problema": "Buraco na rua",
  "confianca_percentual": 87.5,
  "nivel_risco": "Alto",
  "descricao_automática": "Foi identificado um buraco...",
  "detalhes_modelo": [...],
  "relatorio_descritivo": "..."
}
```

---

## 📊 Mapeamento Semântico

### Como Funciona

1. **Predição ImageNet**: MobileNetV2 retorna top-5 classes (ex: "pothole", "crack", "water")

2. **Palavras-chave**: Cada categoria urbana tem lista de palavras-chave
   ```python
   "Buraco na rua": [
       "pothole", "crater", "hole", "pit", "damage",
       "asphalt", "pavement", "road", ...
   ]
   ```

3. **Scoring**: Multiplicar probabilidade ImageNet × peso da posição × match
   ```
   Score = P(classe_imagenet) × (1.0 - idx × 0.15) × match_keywords
   ```

4. **Normalização**: Converter score para percentagem [0.35, 0.98]

### Futuro: Customização

```python
# Próximas versões permitirão:
# 1. Carregar mapeamento de arquivo JSON/BD
# 2. Customizar por cidade/região
# 3. Suporte a múltiplos idiomas
# 4. Ajustar pesos de confiança dinamicamente
```

---

## 🤖 Treinamento Próprio (Futuro)

### Estrutura Preparada

O sistema está pronto para expansão com treinamento fine-tuned:

```python
# Estrutura futura em modelo/treinamento/
├── dataset_preparacao.py     # Processar imagens locais
├── modelo_customizado.py     # Fine-tune em MobileNetV2
├── validacao_cruzada.py      # Validação de acurácia
└── exportar_modelo.py        # Salvar modelo treinado
```

### Como Fazer Fine-tune

```python
from modelo.treinamento import TreinadorCustomizado

treinador = TreinadorCustomizado(
    caminho_dataset="data/problemas_urbanos/",
    modelo_base="mobilenetv2",  # ou resnet50, efficientnet
    epocas=50
)

modelo_treinado = treinador.treinar()
treinador.salvar("modelos/problema_urbano_customizado.h5")
```

---

## 🧪 Testando o Sistema

### 1. Testar Endpoints

```bash
# Listar categorias
curl http://localhost:5000/api/categorias

# Obter descrição
curl "http://localhost:5000/api/descricoes/Buraco%20na%20rua"

# Analisar imagem
curl -X POST http://localhost:5000/api/analisar \
  -F "imagem=@foto_buraco.jpg" \
  -F "latitude=-23.5505" \
  -F "longitude=-46.6333"
```

### 2. Teste Programático

```python
from PIL import Image
from modelo.classificador import classificar_imagem

# Carregar imagem
img = Image.open("buraco.jpg").convert("RGB")

# Classificar
resultado = classificar_imagem(img)

print(f"Categoria: {resultado.categoria}")
print(f"Confiança: {resultado.confianca}%")
print(f"Descrição: {resultado.descricao}")
print(f"Detalhes Modelo: {resultado.detalhes_modelo}")
```

---

## ⚙️ Configuração e Deployment

### Dependências

```txt
Flask==3.0.3
Pillow==10.3.0
numpy==1.26.4
geopy==2.4.1
tensorflow==2.16.1 (opcional - não disponível em Alpine)
```

### Modo Simulado (Sem TensorFlow)

Quando TensorFlow não está disponível:
- Sistema usa predições aleatórias baseadas em distribuição Dirichlet
- Mantém mesma interface e estrutura
- Útil para testes e desenvolvimento

```
⚠️  TensorFlow não disponível. Usando modo simulado.
```

### Variáveis de Ambiente

```bash
export FLASK_ENV=development
export FLASK_DEBUG=1
export UPLOAD_FOLDER=/workspaces/ygyuhuhy/sistema-monitoramento-urbano/uploads
```

---

## 📈 Métricas e Monitoramento

### Acurácia Simulada

```python
acuracia = calcular_acuracia_simulada(total_amostras=150)
# Retorna: 0.8234 (82.34%)
```

Simulação de convergência:
- 0 amostras: 0%
- 50 amostras: ~68%
- 150 amostras: ~88%
- 1000+ amostras: ~90% (estabiliza)

### Estatísticas por Risco

```json
{
  "por_risco": {
    "Alto": 145,
    "Médio": 89,
    "Baixo": 34,
    "Crítico": 12
  }
}
```

---

## 🔐 Segurança e Validação

### Anti-fraude Integrado

- Análise de metadados EXIF
- Validação de GPS
- Detecção de manipulação
- Verificação de integridade

### Recomendações de Uso

1. ✅ Usar HTTPS em produção
2. ✅ Validar upload de arquivo
3. ✅ Limitar tamanho de imagem
4. ✅ Rate limiting em endpoints
5. ✅ Logs de todos os acessos

---

## 📚 Referências e Expansão

### Próximas Melhorias

- [ ] Suporte a YOLO para detecção de múltiplos problemas
- [ ] API de feedback para melhorar modelo
- [ ] Dashboard de estatísticas avançadas
- [ ] Integração com bases de dados municipais
- [ ] Mobile app com geolocalização automática
- [ ] WebSocket para análise em tempo real
- [ ] Exportação de mapas de calor

### Contato e Contribuições

Para adicionar novas categorias ou melhorar o mapeamento semântico:

1. Editar `classificador.py` → `PALAVRAS_CHAVE`
2. Editar `descricoes_automaticas.py` → `DESCRICOES_DETALHADAS`
3. Testar com imagens reais
4. Submeter pull request

---

## 📝 Licença

Projeto sob licença MIT. Desenvolvido para Porto Feliz - SP.

---

**Última atualização:** Fevereiro 2026  
**Versão:** 2.0 (Novos 10 Categorias + Descrições Automáticas)
