# 🚀 GUIA DE INSTALAÇÃO RÁPIDA

## ⚡ Setup em 5 Minutos

### 1. Ativar Virtual Environment
```bash
source /workspaces/ygyuhuhy/venv/bin/activate
```

### 2. Navegar ao Diretório
```bash
cd /workspaces/ygyuhuhy/sistema-monitoramento-urbano
```

### 3. Instalar Dependências (se necessário)
```bash
pip install -r requirements.txt
```

### 4. Iniciar o Servidor
```bash
python app.py
```

Você verá:
```
⚠️  TensorFlow não disponível. Usando modo simulado.
 * Serving Flask app 'app'
 * Running on http://127.0.0.1:5000
```

### 5. Acessar a Aplicação
- **Web UI**: http://localhost:5000
- **Dashboard**: http://localhost:5000/dashboard

---

## 🧪 Testar a API Imediatamente

### Listar Categorias Suportadas
```bash
curl http://localhost:5000/api/categorias
```

### Obter Descrição de uma Categoria
```bash
curl "http://localhost:5000/api/descricoes/Buraco%20na%20rua"
```

### Analisar Imagem
```bash
curl -X POST http://localhost:5000/api/analisar \
  -F "imagem=@sua_foto.jpg" \
  -F "latitude=-23.5505" \
  -F "longitude=-46.6333"
```

---

## 📚 Documentação

1. **[CLASSIFICADOR_README.md](CLASSIFICADOR_README.md)** - Documentação completa
2. **[EXEMPLOS_CLASSIFICADOR.py](EXEMPLOS_CLASSIFICADOR.py)** - 8 exemplos práticos
3. **[SUMARIO_IMPLEMENTACAO.md](SUMARIO_IMPLEMENTACAO.md)** - Resumo técnico

---

## 🐛 Troubleshooting

### Porta 5000 em uso?
```bash
lsof -i :5000
kill -9 <PID>
```

### TensorFlow não disponível (Normal)
O sistema funciona em **modo simulado** - não há problema!

### Erro de importação?
```bash
# Garantir que está no venv correto
which python  # Deve ser /workspaces/ygyuhuhy/venv/bin/python

# Reinstalar dependências
pip install --upgrade -r requirements.txt
```

---

## ✅ Verificação Rápida

Tudo funcionando se você conseguir:
```bash
✓ POST /api/analisar → Retorna 200 + resposta JSON
✓ GET /api/categorias → Retorna lista de 10 categorias
✓ GET /api/descricoes/Buraco%20na%20rua → Retorna descrição
```

---

## 🎓 Próximos Passos

1. Revisar **CLASSIFICADOR_README.md** para arquitetura
2. Executar exemplos em **EXEMPLOS_CLASSIFICADOR.py**
3. Testar endpoints com curl ou Postman
4. Explorar dashboard em http://localhost:5000/dashboard

---

**Pronto para usar! 🎉**
