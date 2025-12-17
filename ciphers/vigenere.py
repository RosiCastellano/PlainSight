"""Vigenère Cipher implementation."""

class VigenereCipher:
    """
    Vigenère cipher - polyalphabetic substitution using a keyword.
    
    Example:
        >>> cipher = VigenereCipher("KEY")
        >>> cipher.encrypt("HELLO")
        'RIJVS'
        >>> cipher.decrypt("RIJVS")
        'HELLO'
    """
    
    def __init__(self, key: str):
        """Initialize with keyword (letters only)."""
        self.key = ''.join(c.upper() for c in key if c.isalpha())
        if not self.key:
            raise ValueError("Key must contain at least one letter")
    
    def encrypt(self, plaintext: str) -> str:
        """Encrypt plaintext using Vigenère cipher."""
        return self._transform(plaintext, encrypt=True)
    
    def decrypt(self, ciphertext: str) -> str:
        """Decrypt ciphertext using Vigenère cipher."""
        return self._transform(ciphertext, encrypt=False)
    
    def _transform(self, text: str, encrypt: bool) -> str:
        """Apply Vigenère transformation."""
        result = []
        key_index = 0
        
        for char in text:
            if char.isalpha():
                # Get shift from key
                shift = ord(self.key[key_index % len(self.key)]) - ord('A')
                if not encrypt:
                    shift = -shift
                
                # Apply shift
                base = ord('A') if char.isupper() else ord('a')
                shifted = (ord(char) - base + shift) % 26
                result.append(chr(base + shifted))
                
                key_index += 1
            else:
                result.append(char)
        
        return ''.join(result)
    
    def get_key_length(self) -> int:
        """Return the key length."""
        return len(self.key)
    
    @staticmethod
    def encrypt_with_key(plaintext: str, key: str) -> str:
        """Static method for one-off encryption."""
        return VigenereCipher(key).encrypt(plaintext)
    
    @staticmethod
    def decrypt_with_key(ciphertext: str, key: str) -> str:
        """Static method for one-off decryption."""
        return VigenereCipher(key).decrypt(ciphertext)


if __name__ == "__main__":
    # Quick demo
    cipher = VigenereCipher("LEMON")
    original = "ATTACK AT DAWN"
    encrypted = cipher.encrypt(original)
    decrypted = cipher.decrypt(encrypted)
    
    print(f"Key:       LEMON")
    print(f"Original:  {original}")
    print(f"Encrypted: {encrypted}")
    print(f"Decrypted: {decrypted}")
