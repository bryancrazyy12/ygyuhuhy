# ═══════════════════════════════════════════════════════════════════════════════
# Dockerfile para GitHub Codespaces
# Sistema Inteligente de Monitoramento Urbano com IA
# ═══════════════════════════════════════════════════════════════════════════════

FROM mcr.microsoft.com/devcontainers/python:3.12-bullseye

# ═══════════════════════════════════════════════════════════════════════════════
# Metadata
# ═══════════════════════════════════════════════════════════════════════════════

LABEL maintainer="Sistema Monitoramento Urbano"
LABEL description="Dev Container para Sistema Inteligente de Monitoramento Urbano"

# ═══════════════════════════════════════════════════════════════════════════════
# Configurar shell
# ═══════════════════════════════════════════════════════════════════════════════

SHELL ["/bin/bash", "-c"]

# ═══════════════════════════════════════════════════════════════════════════════
# Atualizar pacotes base
# ═══════════════════════════════════════════════════════════════════════════════

RUN apt-get update && apt-get upgrade -y \
    && apt-get install -y --no-install-recommends \
        git \
        curl \
        wget \
        build-essential \
        libssl-dev \
        libffi-dev \
        sqlite3 \
        nano \
        vim \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# ═══════════════════════════════════════════════════════════════════════════════
# Python - Garantir versão correta
# ═══════════════════════════════════════════════════════════════════════════════

RUN python3 --version && \
    pip install --upgrade pip setuptools wheel

# ═══════════════════════════════════════════════════════════════════════════════
# Configuração de diretório de trabalho
# ═══════════════════════════════════════════════════════════════════════════════

WORKDIR /workspaces/ygyuhuhy

# ═══════════════════════════════════════════════════════════════════════════════
# Expor portas (documentação, configurado no devcontainer.json)
# ═══════════════════════════════════════════════════════════════════════════════

EXPOSE 5000 8000

# ═══════════════════════════════════════════════════════════════════════════════
# Variáveis de ambiente
# ═══════════════════════════════════════════════════════════════════════════════

ENV PYTHONUNBUFFERED=1 \
    FLASK_ENV=development \
    FLASK_DEBUG=1 \
    PYTHONPATH=/workspaces/ygyuhuhy

# ═══════════════════════════════════════════════════════════════════════════════
# Comando padrão
# ═══════════════════════════════════════════════════════════════════════════════

CMD ["/bin/bash"]
