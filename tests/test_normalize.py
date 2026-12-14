"""Tests for normalize.py"""
import sys
sys.path.insert(0, 'scripts')
from normalize import normalize_phone, jid_to_phone


def test_normalize_phone():
    assert normalize_phone("+55 84 99999-9999") == "99999999"
    assert normalize_phone("84999999999") == "99999999"
    assert normalize_phone("(84) 9999-9999") == "99999999"
    assert normalize_phone("") == ""


def test_jid_to_phone():
    assert jid_to_phone("558499999999@s.whatsapp.net") == "99999999"
    assert jid_to_phone("558499999999-123456@g.us") == "99999999"
    assert jid_to_phone("") == ""
