"""Phone number normalization utilities"""
import re
from typing import Optional


def normalize_phone(phone: str) -> str:
    """
    Normalize phone to last 8 digits (Brazil pattern).
    
    Examples:
        "+55 84 99999-9999" -> "99999999"
        "84999999999"       -> "99999999"
        "(84) 9999-9999"    -> "99999999"
    """
    if not phone:
        return ""
    
    # Remove all non-digits
    digits = re.sub(r'\D', '', phone)
    
    # Handle Brazil country code (55)
    if digits.startswith('55') and len(digits) >= 12:
        digits = digits[2:]
    
    # Handle DDD (2 digits) + 8-9 digits
    if len(digits) >= 10:
        # Return last 8 digits
        return digits[-8:]
    
    return digits[-8:] if len(digits) >= 8 else digits


def jid_to_phone(jid: str) -> str:
    """
    Convert WhatsApp JID to normalized phone.
    
    Examples:
        "558499999999@s.whatsapp.net" -> "99999999"
        "558499999999-123456@g.us"    -> "99999999"
    """
    if not jid:
        return ""
    
    # Extract number part before @ or -
    number_part = jid.split('@')[0].split('-')[0]
    return normalize_phone(number_part)


def phone_to_jid(phone: str, is_group: bool = False) -> str:
    """Convert normalized phone to WhatsApp JID format."""
    normalized = normalize_phone(phone)
    if not normalized:
        return ""
    
    # Assume Brazil (55) + DDD (2) + 8 digits = 12 digits
    if len(normalized) == 8:
        # This is a simplified version - in reality you'd need the DDD
        return f"55{normalized}@{'g.us' if is_group else 's.whatsapp.net'}"
    
    return f"{normalized}@{'g.us' if is_group else 's.whatsapp.net'}"
