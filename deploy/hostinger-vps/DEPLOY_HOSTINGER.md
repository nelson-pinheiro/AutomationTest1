# Como subir o Mock SEI no VPS da Hostinger

O `mock_sei` usa apenas a biblioteca padrão do Python 3 (sem banco de dados e sem dependências externas) e já possui layout responsivo para abrir direto no celular.

> **Credenciais padrão do Mock SEI:**
> - **Usuário:** `teste`
> - **Senha:** `teste123`
> - **Órgão:** `MGI`

---

## Opção 1 — Com Docker Compose (mais rápida)

Conecte no seu VPS via SSH (ou pelo **Terminal do navegador** no hPanel da Hostinger):

```bash
git clone https://github.com/nelson-pinheiro/AutomationTest1.git
cd AutomationTest1
docker compose up -d --build
```

Libere a porta `8080` no firewall (se o UFW estiver ativo):

```bash
sudo ufw allow 8080/tcp
```

Pronto! Abra no navegador do celular:

```text
http://IP_DO_SEU_VPS:8080/sip/login.php
```

Para verificar se está saudável:

```bash
curl http://127.0.0.1:8080/health
# {"status":"ok"}
```

---

## Opção 2 — Sem Docker (Python 3 + systemd no Ubuntu/Debian)

```bash
sudo git clone https://github.com/nelson-pinheiro/AutomationTest1.git /opt/AutomationTest1
sudo cp /opt/AutomationTest1/deploy/hostinger-vps/mock-sei.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now mock-sei
sudo systemctl status mock-sei
```

Libere a porta `8080` no firewall (se aplicável):

```bash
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

*(Dica de segurança: ao usar Nginx, altere o `docker-compose.yml` para `"127.0.0.1:8080:8080"` ou `--host 127.0.0.1` no `systemd` e feche a porta 8080 no UFW.)*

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
