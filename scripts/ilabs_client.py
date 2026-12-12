"""CRM iLabs API Client"""
import asyncio
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from datetime import datetime

import httpx
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ILabsSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )
    
    CRM_IMLABS_EMAIL: str
    CRM_IMLABS_PASSWORD: str
    CRM_IMLABS_WORKSPACE_ID: int = 3550
    CRM_IMLABS_BASE_URL: str = "https://api.crm.imlabs.com.br/v1"


@dataclass
class Lead:
    id: str
    name: str
    phone: str
    email: Optional[str] = None
    stage_id: Optional[str] = None
    stage_name: Optional[str] = None
    source_type: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    assigned_to: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


@dataclass
class Stage:
    id: str
    name: str
    order: int
    is_default: bool = False


class ILabsCRMClient:
    """Client for CRM iLabs API"""
    
    def __init__(self, settings: Optional[ILabsSettings] = None):
        self.settings = settings or ILabsSettings()
        self.client: Optional[httpx.AsyncClient] = None
        self.access_token: Optional[str] = None
        self.token_expires_at: Optional[datetime] = None
    
    async def __aenter__(self):
        self.client = httpx.AsyncClient(
            base_url=self.settings.CRM_IMLABS_BASE_URL,
            timeout=30.0,
            limits=httpx.Limits(max_connections=10, max_keepalive_connections=5)
        )
        await self.authenticate()
        return self
    
    async def __aexit__(self, *args):
        if self.client:
            await self.client.aclose()
    
    async def authenticate(self) -> str:
        """Authenticate and get access token"""
        if not self.client:
            raise RuntimeError("Client not initialized. Use async context manager.")
        
        response = await self.client.post(
            "/auth/login",
            json={
                "email": self.settings.CRM_IMLABS_EMAIL,
                "password": self.settings.CRM_IMLABS_PASSWORD,
            }
        )
        response.raise_for_status()
        data = response.json()
        
        self.access_token = data.get("access_token")
        if not self.access_token:
            raise ValueError("No access token in response")
        
        # Update client headers
        self.client.headers["Authorization"] = f"Bearer {self.access_token}"
        return self.access_token
    
    async def _request(self, method: str, path: str, **kwargs) -> httpx.Response:
        """Make authenticated request with auto-reauth on 401"""
        if not self.client:
            raise RuntimeError("Client not initialized")
        
        response = await self.client.request(method, path, **kwargs)
        
        if response.status_code == 401:
            await self.authenticate()
            response = await self.client.request(method, path, **kwargs)
        
        response.raise_for_status()
        return response
    
    async def get_leads(
        self,
        page: int = 1,
        per_page: int = 50,
        stage_id: Optional[str] = None,
        search: Optional[str] = None,
    ) -> List[Lead]:
        """Get leads with optional filters"""
        params = {"page": page, "per_page": per_page}
        if stage_id:
            params["stage_id"] = stage_id
        if search:
            params["search"] = search
        
        response = await self._request("GET", "/leads", params=params)
        data = response.json()
        
        leads = []
        for item in data.get("data", []):
            leads.append(Lead(
                id=str(item.get("id", "")),
                name=item.get("name", ""),
                phone=item.get("phone", ""),
                email=item.get("email"),
                stage_id=item.get("stage_id"),
                stage_name=item.get("stage_name"),
                source_type=item.get("source_type"),
                tags=item.get("tags", []),
                assigned_to=item.get("assigned_to"),
                metadata=item.get("metadata", {}),
            ))
        return leads
    
    async def get_lead(self, lead_id: str) -> Optional[Lead]:
        """Get single lead by ID"""
        try:
            response = await self._request("GET", f"/leads/{lead_id}")
            item = response.json().get("data", {})
            return Lead(
                id=str(item.get("id", "")),
                name=item.get("name", ""),
                phone=item.get("phone", ""),
                email=item.get("email"),
                stage_id=item.get("stage_id"),
                stage_name=item.get("stage_name"),
                source_type=item.get("source_type"),
                tags=item.get("tags", []),
                assigned_to=item.get("assigned_to"),
                metadata=item.get("metadata", {}),
            )
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return None
            raise
    
    async def get_stages(self) -> List[Stage]:
        """Get all pipeline stages"""
        response = await self._request("GET", "/stages")
        data = response.json()
        
        return [
            Stage(
                id=str(item.get("id", "")),
                name=item.get("name", ""),
                order=item.get("order", 0),
                is_default=item.get("is_default", False),
            )
            for item in data.get("data", [])
        ]
    
    async def update_lead_tags(self, lead_id: str, tags: List[str]) -> Lead:
        """Update lead tags (writable field)"""
        response = await self._request("PATCH", f"/leads/{lead_id}", json={"tags": tags})
        item = response.json().get("data", {})
        return Lead(
            id=str(item.get("id", "")),
            name=item.get("name", ""),
            phone=item.get("phone", ""),
            email=item.get("email"),
            stage_id=item.get("stage_id"),
            stage_name=item.get("stage_name"),
            source_type=item.get("source_type"),
            tags=item.get("tags", []),
            assigned_to=item.get("assigned_to"),
            metadata=item.get("metadata", {}),
        )
    
    async def update_lead_source(self, lead_id: str, source_type: str) -> Lead:
        """Update lead source type (writable field)"""
        response = await self._request("PATCH", f"/leads/{lead_id}", json={"source_type": source_type})
        item = response.json().get("data", {})
        return Lead(
            id=str(item.get("id", "")),
            name=item.get("name", ""),
            phone=item.get("phone", ""),
            email=item.get("email"),
            stage_id=item.get("stage_id"),
            stage_name=item.get("stage_name"),
            source_type=item.get("source_type"),
            tags=item.get("tags", []),
            assigned_to=item.get("assigned_to"),
            metadata=item.get("metadata", {}),
        )
