# Architecture Documentation

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    CRM iLabs + WhatsApp Sync                    │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────┐    ┌──────────────┐    ┌──────────────────┐   │
│  │  CRM iLabs  │◀──▶│  Sync Engine │◀──▶│  Evolution API   │   │
│  │  (Leads)    │    │  (Core)      │    │  (WhatsApp)      │   │
│  └─────────────┘    └──────────────┘    └──────────────────┘   │
│        ▲                  ▲                       ▲             │
│        │                  │                       │             │
│        ▼                  ▼                       ▼             │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              Shared Utilities                            │   │
│  │  • normalize.py    - Phone/JID normalization             │   │
│  │  • rate_limiter.py - Token bucket / sliding window       │   │
│  │  • reports.py      - Report generation                   │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow

### 1. Lead Sync (CRM → WhatsApp)
```
CRM.get_leads() → Normalize phones → Check WhatsApp contacts
                                    → Create/update WhatsApp contacts
                                    → Update CRM with WhatsApp metadata
```

### 2. Inbound Message (WhatsApp → CRM)
```
Webhook (messages.upsert) → Extract phone from JID
                          → Search CRM by phone
                          → Create lead if not exists
                          → Tag lead (source: whatsapp)
                          → Update lead metadata
```

### 3. Daily Report
```
Sync.check_connections() → CRM.get_stages() + counts
                        → WA.get_connection_state()
                        → Aggregate → Save report
```

## Rate Limiting Strategy

| Service | Limit | Implementation |
|---------|-------|----------------|
| CRM iLabs | 20 req/s | Token bucket (0.05s between requests) |
| Evolution API | 3 req/s | Token bucket (0.3s between requests) |
| Webhook processing | Async | Queue-based, non-blocking |

## Error Handling

- **CRM 401**: Auto-reauthenticate and retry once
- **WA 401**: Invalid API key - alert immediately
- **Network timeout**: Retry with exponential backoff (max 3)
- **Rate limit hit**: Wait and retry (handled by limiter)
- **Data validation**: Log and skip invalid records

## Security

- Credentials via environment variables only
- No secrets in code or git history
- Read-only mode by default (no sends, no writes)
- Webhook verification via API key header
- Phone normalization prevents PII leakage in logs
