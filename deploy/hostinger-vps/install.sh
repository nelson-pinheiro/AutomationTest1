#!/usr/bin/env bash
set -euo pipefail

REPO_URL="${REPO_URL:-https://github.com/nelson-pinheiro/AutomationTest1.git}"
INSTALL_DIR="${INSTALL_DIR:-/opt/AutomationTest1}"
PORT="${MOCK_SEI_PORT:-8080}"

if [ "$(id -u)" -ne 0 ]; then
  SUDO="sudo"
else
  SUDO=""
fi

echo "==> Instalando/atualizando Mock SEI em ${INSTALL_DIR} (porta ${PORT})..."

if ! command -v git >/dev/null 2>&1 || ! command -v curl >/dev/null 2>&1; then
  if command -v apt-get >/dev/null 2>&1; then
    ${SUDO} apt-get update -qq
    ${SUDO} apt-get install -y -qq git curl
  fi
fi

if [ -d "${INSTALL_DIR}/.git" ]; then
  ${SUDO} git -C "${INSTALL_DIR}" fetch origin main
  ${SUDO} git -C "${INSTALL_DIR}" reset --hard origin/main
else
  ${SUDO} git clone --depth 1 "${REPO_URL}" "${INSTALL_DIR}"
fi

if command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
  echo "==> Subindo via Docker Compose..."
  (cd "${INSTALL_DIR}" && MOCK_SEI_PORT="${PORT}" ${SUDO} docker compose up -d --build)
else
  echo "==> Docker Compose não detectado; subindo via Python 3 + systemd..."
  if ! command -v python3 >/dev/null 2>&1 && command -v apt-get >/dev/null 2>&1; then
    ${SUDO} apt-get update -qq
    ${SUDO} apt-get install -y -qq python3
  fi
  ${SUDO} sed "s|--port 8080|--port ${PORT}|g; s|/opt/AutomationTest1|${INSTALL_DIR}|g" \
    "${INSTALL_DIR}/deploy/hostinger-vps/mock-sei.service" \
    | ${SUDO} tee /etc/systemd/system/mock-sei.service >/dev/null
  ${SUDO} systemctl daemon-reload
  ${SUDO} systemctl enable --now mock-sei
  ${SUDO} systemctl restart mock-sei
fi

if command -v ufw >/dev/null 2>&1; then
  if ${SUDO} ufw status | grep -q "Status: active"; then
    echo "==> Liberando porta ${PORT}/tcp no UFW..."
    ${SUDO} ufw allow "${PORT}/tcp" >/dev/null
  fi
fi

echo "==> Verificando saúde do serviço..."
for i in $(seq 1 15); do
  if curl -fsS "http://127.0.0.1:${PORT}/health" >/dev/null 2>&1; then
    break
  fi
  sleep 1
done

if ! curl -fsS "http://127.0.0.1:${PORT}/health" >/dev/null 2>&1; then
  echo "ERRO: O Mock SEI não respondeu em http://127.0.0.1:${PORT}/health" >&2
  exit 1
fi

PUBLIC_IP="$(curl -4 -fsS --max-time 4 https://ifconfig.me 2>/dev/null || hostname -I | awk '{print $1}')"

echo ""
echo "============================================================"
echo " Mock SEI online com sucesso!"
echo " Abra no celular: http://${PUBLIC_IP}:${PORT}/sip/login.php"
echo " Usuário: teste | Senha: teste123 | Órgão: MGI"
echo "============================================================"
