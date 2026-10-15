FROM node:20-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    iptables \
    dnsutils \
    ca-certificates \
    curl \
    git \
    ripgrep \
    tmux \
    procps \
    python3 \
    python3-pip \
    python3-venv \
    && rm -rf /var/lib/apt/lists/*

# Install Claude Code and Codex CLI globally
RUN npm install -g @anthropic-ai/claude-code @openai/codex

# Create non-root user
RUN useradd -m -s /bin/bash claudeuser

# Copy skill to claudeuser home
RUN mkdir -p /home/claudeuser/.claude/skills
COPY qabage-gherkin-llm /home/claudeuser/.claude/skills/qabage-gherkin-llm

# Configure Codex CLI. Credentials are seeded at runtime (see entrypoint.sh);
# auth.json is never baked into the image.
ENV CODEX_HOME=/home/claudeuser/.codex
RUN mkdir -p "$CODEX_HOME"
COPY codex/config.toml "$CODEX_HOME/config.toml"

# Make the QABAGE skill available to Codex as well (mirrors the Claude Code skill).
# Codex discovers any directory under $CODEX_HOME/skills/ that has a SKILL.md.
COPY qabage-gherkin-llm "$CODEX_HOME/skills/qabage-gherkin-llm"

# -------------------------------------------------------------
# PRE-BUILD SHARED ENVIRONMENT AT BUILD TIME
# -------------------------------------------------------------
RUN chown -R claudeuser:claudeuser /home/claudeuser
USER claudeuser
RUN python3 /home/claudeuser/.claude/skills/qabage-gherkin-llm/scripts/env.py setup --home /home/claudeuser/.gherkin-quality-metrics

USER root
WORKDIR /app

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]