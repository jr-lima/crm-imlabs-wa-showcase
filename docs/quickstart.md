# Quickstart Guide

## Prerequisites

- Python 3.11+
- CRM iLabs account with API access
- Evolution API instance running
- PostgreSQL (optional, for local storage)

## Installation

```bash
# Clone
git clone https://github.com/jr-lima/crm-imlabs-wa-showcase.git
cd crm-imlabs-wa-showcase

# Virtual environment
python -m venv venv
source venv/bin/activate

# Dependencies
pip install -r requirements.txt
```

## Configuration

```bash
# Copy template
cp .env.example .env

# Edit with your credentials
nano .env
```

Required variables:
```bash
CRM_IMLABS_EMAIL=your@email.com
CRM_IMLABS_PASSWORD=yourpassword
CRM_IMLABS_WORKSPACE_ID=3550
EVOLUTION_API_URL=http://your-host:8080
EVOLUTION_API_KEY=your-api-key
EVOLUTION_INSTANCE=your-instance
```

## Usage

### Test Connections
```bash
make check-connections
# or
python -m scripts.workflows check-connections
```

### Daily Report
```bash
make daily-report
```

### List Pipeline Stages
```bash
make list-stages
```

### Find Lead by Phone
```bash
make find-lead PHONE=84999999999
```

### Sync Leads to WhatsApp
```bash
make sync-leads
```

### Process Tags
```bash
make process-tags
```

## As Library

```python
import asyncio
from scripts.ilabs_client import ILabsCRMClient
from scripts.evolution_client import EvolutionAPIClient
from scripts.sync_engine import CRMWhatsAppSync

async def main():
    async with ILabsCRMClient() as crm, EvolutionAPIClient() as wa:
        sync = CRMWhatsAppSync(crm, wa)
        
        # Check connections
        results = await sync.check_connections()
        print(results)
        
        # Daily report
        report = await sync.daily_report()
        print(report)

asyncio.run(main())
```

## Development

### Run Tests
```bash
make test
```

### Lint Code
```bash
make lint
```

### Type Check
```bash
make typecheck
```

## Project Structure

```
scripts/
├── ilabs_client.py      # CRM iLabs API client
├── evolution_client.py  # Evolution API client
├── sync_engine.py       # Bidirectional sync logic
├── workflows.py         # CLI workflows
├── normalize.py         # Phone/JID normalization
├── rate_limiter.py      # Rate limiting
└── reports.py           # Report generation
```

## Common Patterns

### Pagination
```python
# CRM iLabs uses page/per_page
leads = await crm.get_leads(page=1, per_page=50)
# Check response for pagination info
```

### Rate Limiting
```python
# Always use limiters for external APIs
await crm_limiter.acquire()
await wa_limiter.acquire()
```

### Phone Normalization
```python
# Always normalize before comparing
from normalize import normalize_phone, jid_to_phone

crm_phone = normalize_phone(lead.phone)
wa_phone = jid_to_phone(message.key.remoteJid)
if crm_phone == wa_phone:
    # Match found
```

## Deployment

### systemd Timer (Production)
```ini
# /etc/systemd/system/crm-whatsapp-sync.service
[Unit]
Description=CRM WhatsApp Sync
After=network.target

[Service]
Type=oneshot
WorkingDirectory=/opt/crm-imlabs-wa
ExecStart=/opt/crm-imlabs-wa/venv/bin/python -m scripts.workflows sync-leads
User=crm-sync
EnvironmentFile=/opt/crm-imlabs-wa/.env

# /etc/systemd/system/crm-whatsapp-sync.timer
[Unit]
Description=Run CRM WhatsApp Sync every 15 minutes

[Timer]
OnCalendar=*:0/15
Persistent=true

[Install]
WantedBy=timers.target
```

```bash
sudo systemctl enable --now crm-whatsapp-sync.timer
```

### Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "-m", "scripts.workflows", "sync-leads"]
```
