"""Evolution API (WhatsApp) Client"""
import asyncio
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from datetime import datetime

import httpx
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict


class EvolutionSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )
    
    EVOLUTION_API_URL: str = "http://localhost:8080"
    EVOLUTION_API_KEY: str
    EVOLUTION_INSTANCE: str = "default"


@dataclass
class InstanceState:
    instance: str
    state: str  # open, close, connecting
    owner: Optional[str] = None
    profile_name: Optional[str] = None
    profile_pic_url: Optional[str] = None


@dataclass
class WhatsAppMessage:
    key: Dict[str, Any]
    message: Dict[str, Any]
    message_timestamp: int
    instance_id: str
    source: str


class EvolutionAPIClient:
    """Client for Evolution API (WhatsApp Business)"""
    
    def __init__(self, settings: Optional[EvolutionSettings] = None):
        self.settings = settings or EvolutionSettings()
        self.client: Optional[httpx.AsyncClient] = None
    
    async def __aenter__(self):
        self.client = httpx.AsyncClient(
            base_url=self.settings.EVOLUTION_API_URL,
            timeout=30.0,
            headers={"apikey": self.settings.EVOLUTION_API_KEY},
            limits=httpx.Limits(max_connections=10, max_keepalive_connections=5)
        )
        return self
    
    async def __aexit__(self, *args):
        if self.client:
            await self.client.aclose()
    
    async def get_connection_state(self, instance: Optional[str] = None) -> InstanceState:
        """Get WhatsApp connection state"""
        instance = instance or self.settings.EVOLUTION_INSTANCE
        response = await self.client.get(f"/instance/connectionState/{instance}")
        response.raise_for_status()
        data = response.json()
        return InstanceState(
            instance=instance,
            state=data.get("instance", {}).get("state", "unknown"),
            owner=data.get("instance", {}).get("owner"),
            profile_name=data.get("instance", {}).get("profileName"),
            profile_pic_url=data.get("instance", {}).get("profilePicUrl"),
        )
    
    async def get_qr_code(self, instance: Optional[str] = None) -> Dict[str, Any]:
        """Get QR code for pairing"""
        instance = instance or self.settings.EVOLUTION_INSTANCE
        response = await self.client.get(f"/instance/connect/{instance}")
        response.raise_for_status()
        return response.json()
    
    async def send_text_message(
        self,
        number: str,
        text: str,
        instance: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Send text message"""
        instance = instance or self.settings.EVOLUTION_INSTANCE
        payload = {
            "number": number,
            "text": text,
        }
        response = await self.client.post(f"/message/sendText/{instance}", json=payload)
        response.raise_for_status()
        return response.json()
    
    async def send_media_message(
        self,
        number: str,
        media_type: str,  # image, video, document, audio
        media_url: str,
        caption: Optional[str] = None,
        instance: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Send media message"""
        instance = instance or self.settings.EVOLUTION_INSTANCE
        payload = {
            "number": number,
            "mediatype": media_type,
            "media": media_url,
        }
        if caption:
            payload["caption"] = caption
        response = await self.client.post(f"/message/sendMedia/{instance}", json=payload)
        response.raise_for_status()
        return response.json()
    
    async def get_messages(
        self,
        instance: Optional[str] = None,
        limit: int = 50,
        page: int = 1,
    ) -> List[WhatsAppMessage]:
        """Get messages history"""
        instance = instance or self.settings.EVOLUTION_INSTANCE
        params = {"limit": limit, "page": page}
        response = await self.client.get(f"/chat/findMessages/{instance}", params=params)
        response.raise_for_status()
        data = response.json()
        return [WhatsAppMessage(**msg) for msg in data.get("messages", [])]
    
    async def set_webhook(
        self,
        webhook_url: str,
        instance: Optional[str] = None,
        events: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Configure webhook"""
        instance = instance or self.settings.EVOLUTION_INSTANCE
        payload = {
            "webhook": webhook_url,
            "events": events or ["messages.upsert", "messages.update", "connection.update"],
        }
        response = await self.client.post(f"/webhook/set/{instance}", json=payload)
        response.raise_for_status()
        return response.json()
    
    async def get_groups(self, instance: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get WhatsApp groups"""
        instance = instance or self.settings.EVOLUTION_INSTANCE
        response = await self.client.get(f"/group/fetchAllGroups/{instance}")
        response.raise_for_status()
        return response.json().get("groups", [])
