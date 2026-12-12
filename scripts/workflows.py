"""Common workflows CLI"""
import asyncio
import json
import click
from datetime import datetime

from ilabs_client import ILabsCRMClient
from evolution_client import EvolutionAPIClient
from sync_engine import CRMWhatsAppSync
from rate_limiter import RateLimiter


@click.group()
def cli():
    """CRM iLabs + WhatsApp Workflows"""
    pass


@cli.command()
def check_connections():
    """Test CRM and Evolution API connections"""
    async def run():
        async with ILabsCRMClient() as crm, EvolutionAPIClient() as wa:
            sync = CRMWhatsAppSync(crm, wa)
            results = await sync.check_connections()
            
            print("\n🔍 Connection Check Results:")
            print(f"  CRM iLabs:     {'✅ Connected' if results.get('crm') else '❌ Failed'}")
            if 'crm_error' in results:
                print(f"    Error: {results['crm_error']}")
            
            print(f"  WhatsApp:      {'✅ Connected' if results.get('whatsapp') else '❌ Failed'}")
            if 'whatsapp_state' in results:
                print(f"    State: {results['whatsapp_state']}")
            if 'whatsapp_error' in results:
                print(f"    Error: {results['whatsapp_error']}")
    
    asyncio.run(run())


@cli.command()
def daily_report():
    """Generate daily report"""
    async def run():
        async with ILabsCRMClient() as crm, EvolutionAPIClient() as wa:
            sync = CRMWhatsAppSync(crm, wa)
            report = await sync.daily_report()
            
            print("\n📊 Daily Report")
            print(f"  Generated: {report['timestamp']}")
            
            print("\n  Connections:")
            for k, v in report['connections'].items():
                if not k.endswith('_error'):
                    status = '✅' if v else '❌'
                    print(f"    {k}: {status}")
            
            print("\n  CRM Stats:")
            for k, v in report['crm_stats'].items():
                print(f"    {k}: {v}")
            
            print("\n  WhatsApp Stats:")
            for k, v in report['whatsapp_stats'].items():
                print(f"    {k}: {v}")
    
    asyncio.run(run())


@cli.command()
def list_stages():
    """List CRM pipeline stages"""
    async def run():
        async with ILabsCRMClient() as crm:
            stages = await crm.get_stages()
            print("\n📋 Pipeline Stages:")
            for stage in stages:
                print(f"  {stage.order}. {stage.name} (id: {stage.id}){' ⭐' if stage.is_default else ''}")
    
    asyncio.run(run())


@cli.command()
@click.option('--phone', required=True, help='Phone number to search')
def find_lead(phone):
    """Find lead by phone number"""
    async def run():
        from normalize import normalize_phone
        async with ILabsCRMClient() as crm:
            normalized = normalize_phone(phone)
            leads = await crm.get_leads(search=normalized)
            
            if leads:
                print(f"\n🔍 Found {len(leads)} lead(s) for {phone}:")
                for lead in leads:
                    print(f"  - {lead.name} | {lead.phone} | Stage: {lead.stage_name} | Tags: {', '.join(lead.tags)}")
            else:
                print(f"\n❌ No leads found for {phone}")
    
    asyncio.run(run())


@cli.command()
def sync_leads():
    """Sync leads from CRM to WhatsApp"""
    async def run():
        async with ILabsCRMClient() as crm, EvolutionAPIClient() as wa:
            sync = CRMWhatsAppSync(crm, wa)
            result = await sync.sync_leads_to_whatsapp()
            
            print(f"\n🔄 Sync Results:")
            print(f"  Processed: {result.leads_processed}")
            print(f"  Synced:    {result.leads_synced}")
            print(f"  Created:   {result.leads_created}")
            print(f"  Updated:   {result.leads_updated}")
            if result.errors:
                print(f"  Errors:    {len(result.errors)}")
                for err in result.errors[:5]:
                    print(f"    - {err}")
    
    asyncio.run(run())


@cli.command()
def process_tags():
    """Process lead classification tags"""
    async def run():
        async with ILabsCRMClient() as crm:
            # Get leads needing tag processing
            leads = await crm.get_leads(per_page=100)
            
            processed = 0
            for lead in leads:
                # In real implementation: classify based on message history, etc.
                new_tags = lead.tags.copy()
                
                if "whatsapp_inbound" not in new_tags:
                    new_tags.append("whatsapp_inbound")
                
                if lead.source_type == "whatsapp":
                    if "from_whatsapp" not in new_tags:
                        new_tags.append("from_whatsapp")
                
                if new_tags != lead.tags:
                    await crm.update_lead_tags(lead.id, new_tags)
                    processed += 1
                    await asyncio.sleep(0.05)  # Rate limit
            
            print(f"\n🏷️  Tag Processing: {processed} leads updated")
    
    asyncio.run(run())


if __name__ == "__main__":
    cli()
