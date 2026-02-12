#!/bin/bash

# ═══════════════════════════════════════════════════════════════════════════════
# Script de Setup para GitHub Codespaces
# ═══════════════════════════════════════════════════════════════════════════════
# Este script é executado automaticamente após a criação do container
# Instala dependências e configura o ambiente

set -e  # Sair em caso de erro

echo "🚀 Iniciando setup do Codespaces..."

# ═══════════════════════════════════════════════════════════════════════════════
# 1. Atualizar pacotes do sistema
# ═══════════════════════════════════════════════════════════════════════════════

echo "📦 Atualizando pacotes do sistema..."
apt-get update -qq
apt-get upgrade -y -qq

# ═══════════════════════════════════════════════════════════════════════════════
# 2. Instalar dependências do sistema (se necessário)
# ═══════════════════════════════════════════════════════════════════════════════

echo "📚 Instalando dependências do sistema..."
apt-get install -y -qq \
    git \
    curl \
    wget \
    build-essential \
    libssl-dev \
    libffi-dev \
    2>/dev/null || true

# ═══════════════════════════════════════════════════════════════════════════════
# 3. Instalar Python 3.12 (já deve estar instalado, mas garantir)
# ═══════════════════════════════════════════════════════════════════════════════

echo "🐍 Verificando Python 3.12..."
python3 --version

# ═══════════════════════════════════════════════════════════════════════════════
# 4. Criar ambiente virtual (se não existir)
# ═══════════════════════════════════════════════════════════════════════════════

if [ ! -d "/workspaces/ygyuhuhy/.venv" ]; then
    echo "🔧 Criando ambiente virtual..."
    cd /workspaces/ygyuhuhy
    python3 -m venv .venv
else
    echo "✅ Ambiente virtual já existe"
fi

# ═══════════════════════════════════════════════════════════════════════════════
# 5. Ativar ambiente virtual
# ═══════════════════════════════════════════════════════════════════════════════

echo "🔌 Ativando ambiente virtual..."
source /workspaces/ygyuhuhy/.venv/bin/activate

# ═══════════════════════════════════════════════════════════════════════════════
# 6. Atualizar pip, setuptools, wheel
# ═══════════════════════════════════════════════════════════════════════════════

echo "⬆️  Atualizando pip..."
pip install --upgrade pip setuptools wheel -q

# ═══════════════════════════════════════════════════════════════════════════════
# 7. Instalar dependências do projeto
# ═══════════════════════════════════════════════════════════════════════════════

echo "📦 Instalando dependências do projeto..."
if [ -f "/workspaces/ygyuhuhy/sistema-monitoramento-urbano/requirements.txt" ]; then
    pip install -r /workspaces/ygyuhuhy/sistema-monitoramento-urbano/requirements.txt -q
    echo "✅ Dependências instaladas"
else
    echo "⚠️  requirements.txt não encontrado"
fi

# ═══════════════════════════════════════════════════════════════════════════════
# 8. Configurar Git (opcional, usar do host)
# ═══════════════════════════════════════════════════════════════════════════════

echo "🔐 Configurando Git..."
if [ -f "$HOME/.gitconfig" ]; then
    echo "✅ Gitconfig já configurado"
else
    echo "⚠️  Configure seu Git com 'git config --global user.name' e 'git config --global user.email'"
fi

# ═══════════════════════════════════════════════════════════════════════════════
# 9. Informações finais
# ═══════════════════════════════════════════════════════════════════════════════

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║          ✅ Setup Concluído com Sucesso!                      ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "📝 Informações:"
echo "   • Python: $(python3 --version)"
echo "   • Pip: $(pip --version)"
echo "   • Venv: /workspaces/ygyuhuhy/.venv"
echo "   • Projeto: /workspaces/ygyuhuhy/sistema-monitoramento-urbano"
echo ""
echo "🌐 Portas Configuradas:"
echo "   • 5000 (Flask) - Pública 🌍"
echo "   • 8000 (Dev) - Pública 🌍"
echo ""
echo "🚀 Para iniciar o servidor:"
echo "   cd /workspaces/ygyuhuhy/sistema-monitoramento-urbano"
echo "   python app.py"
echo ""
echo "💡 Dica: A porta 5000 será aberta automaticamente no navegador!"
echo ""
