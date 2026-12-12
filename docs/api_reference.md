# API Reference

## CRM iLabs Client

### `ILabsCRMClient`

```python
async with ILabsCRMClient() as crm:
    # Authentication handled automatically
    leads = await crm.get_leads(page=1, per_page=50)
    lead = await crm.get_lead("lead-id")
    stages = await crm.get_stages()
    updated = await crm.update_lead_tags("lead-id", ["tag1", "tag2"])
    updated = await crm.update_lead_source("lead-id", "whatsapp")
```

### Lead Model
```python
@dataclass
class Lead:
    id: str
    name: str
    phone: str
    email: Optional[str]
    stage_id: Optional[str]
    stage_name: Optional[str]
    source_type: Optional[str]
    tags: List[str]
    assigned_to: Optional[str]
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    metadata: Dict[str, Any]
```

### Stage Model
```python
@dataclass
class Stage:
    id: str
    name: str
    order: int
    is_default: bool
```

## Evolution API Client

### `EvolutionAPIClient`

```python
async with EvolutionAPIClient() as wa:
    state = await wa.get_connection_state()
    qr = await wa.get_qr_code()
    await wa.send_text_message("558499999999", "Hello!")
    await wa.send_media_message("558499999999", "image", "https://...")
    messages = await wa.get_messages(limit=50)
    await wa.set_webhook("https://domain.com/webhook")
    groups = await wa.get_groups()
```

### InstanceState Model
```python
@dataclass
class InstanceState:
    instance: str
    state: str  # open, close, connecting
    owner: Optional[str]
    profile_name: Optional[str]
    profile_pic_url: Optional[str]
```

### WhatsAppMessage Model
```python
@dataclass
class WhatsAppMessage:
    key: Dict[str, Any]
    message: Dict[str, Any]
    message_timestamp: int
    instance_id: str
    source: str
```

## Sync Engine

### `CRMWhatsAppSync`

```python
sync = CRMWhatsAppSync(crm_client, wa_client)

# Check connections
results = await sync.check_connections()

# Sync leads
result = await sync.sync_leads_to_whatsapp(stage_filter="stage-id", limit=100)

# Process inbound webhook
lead = await sync.process_inbound_message(webhook_data)

# Daily report
report = await sync.daily_report()
```

### SyncResult Model
```python
@dataclass
class SyncResult:
    leads_processed: int
    leads_synced: int
    leads_created: int
    leads_updated: int
    errors: List[str]
```

## Normalization Utilities

```python
from normalize import normalize_phone, jid_to_phone, phone_to_jid

# Phone → 8 digits
normalize_phone("+55 84 99999-9999")  # "99999999"

# JID → Phone
jid_to_phone("558499999999@s.whatsapp.net")  # "99999999"

# Phone → JID
phone_to_jid("84999999999")  # "558499999999@s.whatsapp.net"
```

## Rate Limiter

```python
from rate_limiter import RateLimiter, SlidingWindowLimiter

# Token bucket
limiter = RateLimiter(rate=20, per=1.0)  # 20 req/s
await limiter.acquire()

# Sliding window (stricter)
limiter = SlidingWindowLimiter(max_requests=10, window_seconds=60)
await limiter.acquire()
```
