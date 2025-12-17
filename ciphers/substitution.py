"""Simple Substitution Cipher implementation."""
import random
import string

class SubstitutionCipher:
    """
    Simple substitution cipher - each letter maps to a unique replacement.
    
    Example:
        >>> cipher = SubstitutionCipher.random()
        >>> encrypted = cipher.encrypt("HELLO")
        >>> cipher.decrypt(encrypted)
        'HELLO'
    """
    
    ALPHABET = string.ascii_uppercase
    
    def __init__(self, key: str = None):
        """
        Initialize with a 26-letter substitution key.
        
        Key maps A->key[0], B->key[1], ..., Z->key[25]
        If no key provided, uses identity (no substitution).
        """
        if key is None:
            key = self.ALPHABET
        
        key = key.upper()
        if len(key) != 26 or set(key) != set(self.ALPHABET):
            raise ValueError("Key must be a permutation of 26 unique letters")
        
        self.key = key
        self._build_mappings()
    
    def _build_mappings(self):
        """Build encryption and decryption lookup tables."""
        self.encrypt_map = str.maketrans(self.ALPHABET, self.key)
        self.decrypt_map = str.maketrans(self.key, self.ALPHABET)
        
        # Also handle lowercase
        self.encrypt_map.update(
            str.maketrans(self.ALPHABET.lower(), self.key.lower())
        )
        self.decrypt_map.update(
            str.maketrans(self.key.lower(), self.ALPHABET.lower())
        )
    
    def encrypt(self, plaintext: str) -> str:
        """Encrypt plaintext using substitution."""
        return plaintext.translate(self.encrypt_map)
    
    def decrypt(self, ciphertext: str) -> str:
        """Decrypt ciphertext using reverse substitution."""
        return ciphertext.translate(self.decrypt_map)
    
    def get_mapping(self) -> dict:
        """Return the letter mapping as a dictionary."""
        return {self.ALPHABET[i]: self.key[i] for i in range(26)}
    
    @classmethod
    def random(cls, seed: int = None) -> 'SubstitutionCipher':
        """Create a cipher with a random key."""
        if seed is not None:
            random.seed(seed)
        shuffled = list(cls.ALPHABET)
        random.shuffle(shuffled)
        return cls(''.join(shuffled))
    
    @classmethod
    def from_mapping(cls, mapping: dict) -> 'SubstitutionCipher':
        """Create cipher from a letter mapping dictionary."""
        key = ''.join(mapping.get(c, c) for c in cls.ALPHABET)
        return cls(key)
    
    def __repr__(self) -> str:
        return f"SubstitutionCipher(key='{self.key}')"


if __name__ == "__main__":
    # Quick demo
    cipher = SubstitutionCipher.random(seed=42)
    original = "THE QUICK BROWN FOX"
    encrypted = cipher.encrypt(original)
    decrypted = cipher.decrypt(encrypted)
    
    print(f"Key: {cipher.key}")
    print(f"Mapping: ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    print(f"      -> {cipher.key}")
    print()
    print(f"Original:  {original}")
    print(f"Encrypted: {encrypted}")
    print(f"Decrypted: {decrypted}")
