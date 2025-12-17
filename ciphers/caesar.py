"""Caesar Cipher implementation."""

class CaesarCipher:
    """
    Caesar cipher - shifts each letter by a fixed amount.
    
    Example:
        >>> cipher = CaesarCipher(3)
        >>> cipher.encrypt("HELLO")
        'KHOOR'
        >>> cipher.decrypt("KHOOR")
        'HELLO'
    """
    
    def __init__(self, key: int = 0):
        """Initialize with shift key (0-25)."""
        self.key = key % 26
    
    def encrypt(self, plaintext: str) -> str:
        """Encrypt plaintext using Caesar shift."""
        return self._shift(plaintext, self.key)
    
    def decrypt(self, ciphertext: str) -> str:
        """Decrypt ciphertext using reverse Caesar shift."""
        return self._shift(ciphertext, -self.key)
    
    def _shift(self, text: str, shift: int) -> str:
        """Shift letters by given amount, preserving case and non-alpha chars."""
        result = []
        for char in text:
            if char.isalpha():
                base = ord('A') if char.isupper() else ord('a')
                shifted = (ord(char) - base + shift) % 26
                result.append(chr(base + shifted))
            else:
                result.append(char)
        return ''.join(result)
    
    @staticmethod
    def encrypt_with_key(plaintext: str, key: int) -> str:
        """Static method for one-off encryption."""
        return CaesarCipher(key).encrypt(plaintext)
    
    @staticmethod
    def decrypt_with_key(ciphertext: str, key: int) -> str:
        """Static method for one-off decryption."""
        return CaesarCipher(key).decrypt(ciphertext)
    
    @staticmethod
    def brute_force(ciphertext: str) -> list:
        """Return all 26 possible decryptions."""
        return [(i, CaesarCipher(i).decrypt(ciphertext)) for i in range(26)]


if __name__ == "__main__":
    # Quick demo
    cipher = CaesarCipher(3)
    original = "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG"
    encrypted = cipher.encrypt(original)
    decrypted = cipher.decrypt(encrypted)
    
    print(f"Original:  {original}")
    print(f"Encrypted: {encrypted}")
    print(f"Decrypted: {decrypted}")
