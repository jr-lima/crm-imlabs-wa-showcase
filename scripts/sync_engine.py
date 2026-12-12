"""CRM ↔ WhatsApp Synchronization Engine"""
import asyncio
from typing import Optional, List, Dict, Any, Set
from dataclasses import dataclass
from datetime import datetime

from ilabs_client import ILabsCRMClient, Lead
from evolution_client import EvolutionAPIClient, InstanceState
from normalize import normalize_phone, jid_to_phone
from rate_limiter import RateLimiter


@dataclass
class SyncResult:
    leads_processed: int = 0
    leads_synced: int = 0
    leads_created: int = 0
    leads_updated: int = 0
    errors: List[str] = None
    
    def __post_init__(self):
        if self.errors is None:
            self.errors = []


class CRMWhatsAppSync:
    """Bidirectional sync between CRM iLabs and Evolution API"""
    
    def __init__(
        self,
        crm_client: ILabsCRMClient,
        wa_client: EvolutionAPIClient,
        crm_limiter: Optional[RateLimiter] = None,
        wa_limiter: Optional[RateLimiter] = None,
    ):
        self.crm = crm_client
        self.wa = wa_client
        self.crm_limiter = crm_limiter or RateLimiter(rate=20, per=1.0)
        self.wa_limiter = wa_limiter or RateLimiter(rate=3, per=1.0)
    
    async def check_connections(self) -> Dict[str, bool]:
        """Verify both CRM and WhatsApp connections"""
        results = {"crm": False, "whatsapp": False}
        
        try:
            # Test CRM by fetching stages
            await self.crm.get_stages()
            results["crm"] = True
        except Exception as e:
            results["crm_error"] = str(e)
        
        try:
            # Test WhatsApp
            state = await self.wa.get_connection_state()
            results["whatsapp"] = state.state == "open"
            results["whatsapp_state"] = state.state
        except Exception as e:
            results["whatsapp_error"] = str(e)
        
        return results
    
    async def sync_leads_to_whatsapp(
        self,
        stage_filter: Optional[str] = None,
        limit: int = 100,
    ) -> SyncResult:
        """Sync leads from CRM to WhatsApp contacts"""
        result = SyncResult()
        
        # Get leads from CRM
        try:
            leads = await self.crm.get_leads(per_page=limit)
            if stage_filter:
                leads = [l for l in leads if l.stage_id == stage_filter]
            result.leads_processed = len(leads)
        except Exception as e:
            result.errors.append(f"Failed to fetch leads: {e}")
            return result
        
        # Get WhatsApp connection state
        try:
            state = await self.wa.get_connection_state()
            if state.state != "open":
                result.errors.append(f"WhatsApp not connected: {state.state}")
                return result
        except Exception as e:
            result.errors.append(f"Failed to check WhatsApp: {e}")
            return result
        
        # Process each lead
        for lead in leads:
            try:
                await self.crm_limiter.acquire()
                
                normalized_phone = normalize_phone(lead.phone)
                if not normalized_phone:
                    result.errors.append(f"Lead {lead.id}: invalid phone {lead.phone}")
                    continue
                
                # In real implementation: check if contact exists in WhatsApp
                # and create/update accordingly
                
                result.leads_synced += 1
                
                # Rate limit between leads
                await asyncio.sleep(0.05)
                
            except Exception as e:
                result.errors.append(f"Lead {lead.id}: {e}")
        
        return result
    
    async def process_inbound_message(
        self,
        message: Dict[str, Any],
    ) -> Optional[Lead]:
        """Process inbound WhatsApp message and find/create lead in CRM"""
        # Extract phone from message
        from_number = message.get("key", {}).get("remoteJid", "")
        phone = jid_to_phone(from_number)
        
        if not phone:
            return None
        
        # Search for lead in CRM by phone
        try:
            await self.crm_limiter.acquire()
            leads = await self.crm.get_leads(search=phone)
            
            if leads:
                # Lead exists, return it
                return leads[0]
            
            # Create new lead
            body = message.get("message", {}).get("conversation", "") or \
                   message.get("message", {}).get("extendedTextMessage", {}).get("text", "")
            
            new_lead = Lead(
                id="",  # Will be assigned by CRM
                name=f"WhatsApp {phone}",
                phone=phone,
                source_type="whatsapp",
                tags=["whatsapp_inbound"],
                metadata={
                    "first_message": body[:200],
                    "first_message_at": datetime.utcnow().isoformat(),
                }
            )
            
            # In real implementation: create via CRM API
            # created = await self.crm.create_lead(new_lead)
            
            return new_lead
            
        except Exception:
            return None
    
    async def daily_report(self) -> Dict[str, Any]:
        """Generate daily synchronization report"""
        report = {
            "timestamp": datetime.utcnow().isoformat(),
            "connections": await self.check_connections(),
            "crm_stats": {},
            "whatsapp_stats": {},
        }
        
        try:
            # CRM stats
            stages = await self.crm.get_stages()
            report["crm_stats"]["stages"] = len(stages)
            
            # Count leads per stage
            for stage in stages:
                leads = await self.crm.get_leads(stage_id=stage.id, per_page=1)
                # In real implementation: get total count from pagination headers
                report["crm_stats"][f"stage_{stage.name}"] = len(leads)
                
        except Exception as e:
            report["crm_stats"]["error"] = str(e)
        
        try:
            # WhatsApp stats
            state = await self.wa.get_connection_state()
            report["whatsapp_stats"]["state"] = state.state
            report["whatsapp_stats"]["profile"] = state.profile_name
            
        except Exception as e:
            report["whatsapp_stats"]["error"] = str(e)
        
        return report
