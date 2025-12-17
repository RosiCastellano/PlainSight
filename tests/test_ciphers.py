"""Tests for cipher implementations."""
import pytest
import sys
sys.path.insert(0, '..')

from ciphers import CaesarCipher, VigenereCipher, SubstitutionCipher


class TestCaesarCipher:
    """Test Caesar cipher implementation."""
    
    def test_encrypt_basic(self):
        cipher = CaesarCipher(3)
        assert cipher.encrypt("ABC") == "DEF"
        assert cipher.encrypt("XYZ") == "ABC"
    
    def test_decrypt_basic(self):
        cipher = CaesarCipher(3)
        assert cipher.decrypt("DEF") == "ABC"
        assert cipher.decrypt("ABC") == "XYZ"
    
    def test_roundtrip(self):
        cipher = CaesarCipher(13)
        original = "THE QUICK BROWN FOX"
        encrypted = cipher.encrypt(original)
        decrypted = cipher.decrypt(encrypted)
        assert decrypted == original
    
    def test_preserves_case(self):
        cipher = CaesarCipher(1)
        assert cipher.encrypt("Hello") == "Ifmmp"
    
    def test_preserves_non_alpha(self):
        cipher = CaesarCipher(5)
        assert cipher.encrypt("Hello, World!") == "Mjqqt, Btwqi!"
    
    def test_key_zero(self):
        cipher = CaesarCipher(0)
        text = "HELLO"
        assert cipher.encrypt(text) == text
    
    def test_key_26(self):
        cipher = CaesarCipher(26)
        text = "HELLO"
        assert cipher.encrypt(text) == text
    
    def test_brute_force(self):
        results = CaesarCipher.brute_force("KHOOR")
        assert len(results) == 26
        assert any("HELLO" in r[1] for r in results)


class TestVigenereCipher:
    """Test Vigenère cipher implementation."""
    
    def test_encrypt_basic(self):
        cipher = VigenereCipher("KEY")
        assert cipher.encrypt("ABC") == "KFA"
    
    def test_decrypt_basic(self):
        cipher = VigenereCipher("KEY")
        assert cipher.decrypt("KFA") == "ABC"
    
    def test_roundtrip(self):
        cipher = VigenereCipher("LEMON")
        original = "ATTACK AT DAWN"
        encrypted = cipher.encrypt(original)
        decrypted = cipher.decrypt(encrypted)
        assert decrypted == original
    
    def test_preserves_case(self):
        cipher = VigenereCipher("KEY")
        result = cipher.encrypt("Hello")
        assert result[0].isupper()
        assert result[1:].islower() or result[1:].isupper()
    
    def test_preserves_non_alpha(self):
        cipher = VigenereCipher("KEY")
        encrypted = cipher.encrypt("Hello, World!")
        assert "," in encrypted
        assert "!" in encrypted
    
    def test_key_length(self):
        cipher = VigenereCipher("SECRET")
        assert cipher.get_key_length() == 6
    
    def test_invalid_key(self):
        with pytest.raises(ValueError):
            VigenereCipher("")
    
    def test_key_with_spaces_ignored(self):
        cipher = VigenereCipher("K E Y")
        assert cipher.key == "KEY"


class TestSubstitutionCipher:
    """Test substitution cipher implementation."""
    
    def test_roundtrip(self):
        cipher = SubstitutionCipher.random(seed=42)
        original = "THE QUICK BROWN FOX"
        encrypted = cipher.encrypt(original)
        decrypted = cipher.decrypt(encrypted)
        assert decrypted == original
    
    def test_preserves_case(self):
        cipher = SubstitutionCipher.random(seed=42)
        result = cipher.encrypt("Hello")
        assert result[0].isupper()
        assert result[1:].islower()
    
    def test_preserves_non_alpha(self):
        cipher = SubstitutionCipher.random(seed=42)
        encrypted = cipher.encrypt("Hello, World!")
        assert "," in encrypted
        assert "!" in encrypted
    
    def test_deterministic_with_seed(self):
        cipher1 = SubstitutionCipher.random(seed=123)
        cipher2 = SubstitutionCipher.random(seed=123)
        assert cipher1.key == cipher2.key
    
    def test_identity_cipher(self):
        cipher = SubstitutionCipher()  # No key = identity
        text = "HELLO"
        assert cipher.encrypt(text) == text
    
    def test_invalid_key(self):
        with pytest.raises(ValueError):
            SubstitutionCipher("ABC")  # Too short
    
    def test_get_mapping(self):
        cipher = SubstitutionCipher.random(seed=42)
        mapping = cipher.get_mapping()
        assert len(mapping) == 26
        assert set(mapping.values()) == set("ABCDEFGHIJKLMNOPQRSTUVWXYZ")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
