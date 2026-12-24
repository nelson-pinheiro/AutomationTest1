# Como subir o Mock SEI no VPS da Hostinger

O `mock_sei` usa apenas a biblioteca padrão do Python 3 (sem banco de dados e sem dependências externas) e já possui layout responsivo para abrir direto no celular.

> **Credenciais padrão do Mock SEI:**
> - **Usuário:** `teste`
> - **Senha:** `teste123`
> - **Órgão:** `MGI`

---

## Opção 1 — Instalação em 1 único comando (recomendada)

Abra o **Terminal do navegador** no hPanel da Hostinger (ou conecte por SSH) e cole apenas esta linha:

```bash
curl -fsSL https://raw.githubusercontent.com/nelson-pinheiro/AutomationTest1/main/deploy/hostinger-vps/install.sh | bash
```

O script automaticamente:
- clona/atualiza o repositório em `/opt/AutomationTest1`;
- sobe com **Docker Compose** (ou cai automaticamente para **Python 3 + systemd** se não houver Docker);
- libera a porta `8080` no UFW (se o firewall estiver ativo);
- valida `/health` e exibe na tela o link pronto `http://IP_DO_SEU_VPS:8080/sip/login.php` para abrir no celular.

---

## Opção 2 — Deploy automático pelo GitHub Actions (1 clique no GitHub)

1. No repositório no GitHub, acesse **Settings → Secrets and variables → Actions → New repository secret** e cadastre:
   - `VPS_HOST`: IP público do seu VPS da Hostinger
   - `VPS_USER`: usuário SSH (ex.: `root`)
   - `VPS_SSH_KEY`: chave privada SSH autorizada no VPS
   - `VPS_PORT` *(opcional)*: porta SSH (padrão `22`)
2. Acesse a aba **Actions → Deploy Mock SEI (Hostinger VPS) → Run workflow**.

---

## Opção 3 — Manual com Docker Compose

```bash
git clone https://github.com/nelson-pinheiro/AutomationTest1.git
cd AutomationTest1
docker compose up -d --build
sudo ufw allow 8080/tcp
```

Acesse no celular: `http://IP_DO_SEU_VPS:8080/sip/login.php`

---

## Opcional — Usar domínio próprio com HTTPS (Nginx + Let's Encrypt)

1. Aponte um subdomínio (ex.: `sei-teste.seudominio.com.br`) no DNS para o IP do VPS.
2. Instale Nginx e Certbot:

```bash
sudo apt update && sudo apt install -y nginx certbot python3-certbot-nginx
```

3. Copie e ajuste o domínio em `deploy/hostinger-vps/nginx-mock-sei.conf`:

```bash
sudo cp /opt/AutomationTest1/deploy/hostinger-vps/nginx-mock-sei.conf /etc/nginx/sites-available/mock-sei
sudo nano /etc/nginx/sites-available/mock-sei
sudo ln -s /etc/nginx/sites-available/mock-sei /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

4. Gere o certificado HTTPS grátis:

```bash
sudo certbot --nginx -d sei-teste.seudominio.com.br
```

---

## Rodar os testes Playwright contra o seu VPS na Hostinger

No seu computador, basta criar um `.env` apontando para o VPS:

```dotenv
SEI_USE_MOCK=false
SEI_BASE_URL=http://IP_DO_SEU_VPS:8080
SEI_USER=teste
SEI_PASSWORD=teste123
SEI_ORGAO=MGI
```

E executar:

```bash
pytest --headed --slowmo 500
```
