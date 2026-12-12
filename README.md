# CRM iLabs + WhatsApp Integration Showcase

> **Sanitized portfolio version** — Real credentials, internal data, production URLs, and client PII removed.

## Visão Geral

Integração bidirecional entre CRM iLabs (imobiliária) e Evolution API (WhatsApp Business):
- **Sincronização de leads** — CRM → WhatsApp e WhatsApp → CRM
- **Processamento de tags** — Classificação automática de leads
- **Webhook handling** — Recebimento de mensagens WhatsApp em tempo real
- **Relatórios diários** — Status de leads, conversas pendentes, métricas
- **Rate limiting** — Respeito aos limites de API (0.05s CRM, 0.3s Evolution)

## Métricas de Produção (Sanitizadas)

| Métrica | Valor |
|---------|-------|
| Oportunidades processadas | 41.211+ |
| Contatos sincronizados | 36.500+ |
| Registros unificados | 89.986+ |
| Instâncias WhatsApp monitoradas | 3 |
| Uptime sincronização | 99.9% |

## Stack Tecnológica

| Camada | Tecnologia |
|--------|------------|
| **Language** | Python 3.11+ |
| **HTTP Client** | httpx (async) |
| **WhatsApp** | Evolution API v2.x |
| **CRM** | iLabs API REST |
| **Database** | PostgreSQL (opcional, local) |
| **Config** | python-dotenv |
| **CLI** | argparse |
| **Deploy** | systemd timers / cron |

## Arquitetura

```
┌─────────────┐     ┌─────────────┐     ┌─────────────────┐
│   CRM iLabs │────▶│   Sync      │────▶│ Evolution API   │
│  (Leads)    │     │  Engine     │     │  (WhatsApp)     │
└─────────────┘     └─────────────┘     └─────────────────┘
       ▲                                        │
       │                                        ▼
       │                                 ┌─────────────────┐
       └────────────────────────────────▶│   Webhook       │
                                         │  (Inbound Msg)  │
                                         └─────────────────┘
```

## Estrutura do Projeto

```
crm-imlabs-wa-showcase/
├── scripts/
│   ├── ilabs_client.py          # Cliente CRM iLabs (auth, leads, tags, stages)
│   ├── evolution_client.py      # Cliente Evolution API (instâncias, mensagens, webhook)
│   ├── sync_engine.py           # Motor de sincronização CRM ↔ WhatsApp
│   ├── workflows.py             # Workflows comuns (CLI)
│   ├── normalize.py             # Normalização de telefones, JIDs
│   ├── rate_limiter.py          # Rate limiting token bucket
│   └── reports.py               # Geração de relatórios diários
├── docs/
│   ├── architecture.md          # Arquitetura e fluxos
│   ├── api_reference.md         # Referência de endpoints
│   └── quickstart.md            # Guia rápido
├── data/                        # GITIGNORED — dados e segredos
│   └── .env.example             # Template de variáveis
├── reports/                     # Relatórios gerados (gitignored)
├── .env.example                 # Template de variáveis de ambiente
├── .gitignore
├── requirements.txt             # Dependências Python
├── pyproject.toml               # Config do projeto
├── Makefile                     # Comandos comuns
└── README.md
```

## Configuração Local

```bash
# Clone
git clone https://github.com/jr-lima/crm-imlabs-wa-showcase.git
cd crm-imlabs-wa-showcase

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edite .env com suas credenciais

# Test connections
make check-connections

# Run daily report
make daily-report
```

## Variáveis de Ambiente

Veja `.env.example` para template completo:

```bash
# CRM iLabs
CRM_IMLABS_EMAIL=seu@email.com
CRM_IMLABS_PASSWORD=suasenha
CRM_IMLABS_WORKSPACE_ID=3550
CRM_IMLABS_BASE_URL=https://api.crm.imlabs.com.br/v1

# Evolution API (WhatsApp)
EVOLUTION_API_URL=http://localhost:8080
EVOLUTION_API_KEY=sua_api_key
EVOLUTION_INSTANCE=natal-escola

# PostgreSQL (opcional)
PGHOST=localhost
PGPORT=5432
PGDATABASE=crm_whatsapp
PGUSER=postgres
PGPASSWORD=
```

## Principais Scripts

| Script | Descrição |
|--------|-----------|
| `make check-connections` | Testa conexões CRM + Evolution |
| `make daily-report` | Relatório diário de leads e WhatsApp |
| `make list-stages` | Lista stages do pipeline CRM |
| `make find-lead PHONE=84999999999` | Busca lead por telefone |
| `make sync-leads` | Sincroniza leads CRM → WhatsApp |
| `make process-tags` | Processa tags de classificação |

## Normalização de Telefone

```python
# Normaliza para últimos 8 dígitos (padrão Brasil)
normalize_phone("+55 84 99999-9999")  # "99999999"
normalize_phone("84999999999")        # "99999999"
normalize_phone("(84) 9999-9999")     # "99999999"

# JID WhatsApp → telefone
jid_to_phone("558499999999@s.whatsapp.net")  # "99999999"
```

## Rate Limiting

```python
# CRM iLabs: 0.05s entre requests
# Evolution API: 0.3s entre requests

from rate_limiter import RateLimiter

crm_limiter = RateLimiter(rate=20, per=1)      # 20 req/s
evolution_limiter = RateLimiter(rate=3, per=1) # 3 req/s
```

## Segurança

Este repositório é uma **versão sanitizada** para portfólio:
- ❌ Nenhuma credencial real (CRM iLabs, Evolution API, PostgreSQL)
- ❌ Nenhum ID de workspace real
- ❌ Nenhum dado de leads/contatos reais
- ❌ Nenhum relatório de produção real
- ❌ Nenhuma URL de produção interna
- ✅ Apenas estrutura, clientes de API, motor de sync e padrões

**Original:** Repositório privado `jr-lima/crm-imlabs-wa` (produção)

---

*Parte do portfólio de José Costa de Lima Jr — [github.com/jr-lima](https://github.com/jr-lima)*
