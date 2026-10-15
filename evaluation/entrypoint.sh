#!/bin/bash
set -e

# Ensure permissions for workspace and home directory
chown -R claudeuser:claudeuser /app /home/claudeuser

# -------------------------------------------------------------
# CODEX AUTHENTICATION (ChatGPT account)
# -------------------------------------------------------------
# The host ~/.codex directory is mounted read-only at /seed/codex. Copy the
# auth file into CODEX_HOME so Codex runs as the signed-in ChatGPT account.
# Token refreshes happen in place inside the container.
if [ -f /seed/codex/auth.json ]; then
    cp /seed/codex/auth.json "$CODEX_HOME/auth.json"
    chown claudeuser:claudeuser "$CODEX_HOME/auth.json"
    chmod 600 "$CODEX_HOME/auth.json"
    echo "Codex credentials seeded from /seed/codex/auth.json."
else
    echo "WARNING: /seed/codex/auth.json not found; run 'codex login --device-auth' inside the container."
fi

# -------------------------------------------------------------
# AUTOMATED NETWORK FIREWALL SETUP
# -------------------------------------------------------------
iptables -F
iptables -P OUTPUT DROP

# Allow localhost & DNS lookups
iptables -A OUTPUT -o lo -j ACCEPT
iptables -A OUTPUT -p udp --dport 53 -j ACCEPT
iptables -A OUTPUT -p tcp --dport 53 -j ACCEPT

# Mirror the IPv4 lockdown for IPv6, otherwise traffic could bypass it.
IPV6_OK=0
if command -v ip6tables >/dev/null 2>&1 && ip6tables -L OUTPUT >/dev/null 2>&1; then
    ip6tables -F
    ip6tables -P OUTPUT DROP
    ip6tables -A OUTPUT -o lo -j ACCEPT
    ip6tables -A OUTPUT -p udp --dport 53 -j ACCEPT
    ip6tables -A OUTPUT -p tcp --dport 53 -j ACCEPT
    IPV6_OK=1
else
    echo "WARNING: ip6tables unavailable; IPv6 egress is NOT filtered."
fi

allow_domain() {
    local domain=$1 port=${2:-443} ips ip
    if [ -n "$domain" ]; then
        echo "Allowing egress to: $domain:$port"
        # A bare IP resolves through getent as-is; a hostname resolves to its A/AAAA records.
        ips=$(getent ahosts "$domain" | awk '{print $1}' | sort -u || true)
        for ip in $ips; do
            case "$ip" in
                *:*)
                    if [ "$IPV6_OK" = "1" ]; then
                        ip6tables -A OUTPUT -p tcp -d "$ip" --dport "$port" -j ACCEPT
                    fi
                    ;;
                *)
                    iptables -A OUTPUT -p tcp -d "$ip" --dport "$port" -j ACCEPT
                    ;;
            esac
        done
    fi
}

# Model inference and account endpoints
allow_domain "openrouter.ai"    # Claude Code -> OpenRouter
allow_domain "chatgpt.com"      # Codex inference (ChatGPT subscription)
allow_domain "auth.openai.com"  # Codex OAuth token refresh
allow_domain "api.openai.com"   # Codex / OpenAI API fallback
allow_domain "100.71.204.98" 8888          # QWen 3.8 Flash Next DGX (HTTP inference)

echo "Firewall active. OpenRouter and OpenAI egress allowed."

# Execute CMD passed from Docker Compose (e.g., tail -f /dev/null)
exec "$@"