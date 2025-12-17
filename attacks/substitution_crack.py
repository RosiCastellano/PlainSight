"""Substitution cipher cracking using hill-climbing algorithm."""
import random
import string
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from ciphers.substitution import SubstitutionCipher
from analysis.frequency import FrequencyAnalyzer
from analysis.scoring import PlaintextScorer
from analysis.ngrams import NGramAnalyzer

class SubstitutionCracker:
    """
    Crack simple substitution ciphers using hill-climbing.
    
    Algorithm:
    1. Start with initial key guess (frequency-based)
    2. Randomly swap two letters in key
    3. If new key produces better score, keep it
    4. Repeat until no improvement
    
    Example:
        >>> cracker = SubstitutionCracker()
        >>> result = cracker.crack(ciphertext)
        >>> result['plaintext']
        'THE QUICK BROWN FOX...'
    """
    
    ALPHABET = string.ascii_uppercase
    
    def __init__(self):
        """Initialize cracker with analysis tools."""
        self.freq_analyzer = FrequencyAnalyzer()
        self.scorer = PlaintextScorer()
        self.ngram_analyzer = NGramAnalyzer()
    
    def crack(self, ciphertext: str, max_iterations: int = 10000, 
              restarts: int = 5) -> dict:
        """
        Crack substitution cipher using hill-climbing with restarts.
        
        Args:
            ciphertext: Encrypted text
            max_iterations: Max iterations per restart
            restarts: Number of random restarts
        
        Returns:
            dict with 'plaintext', 'key', 'score', 'iterations'
        """
        best_result = None
        best_score = float('inf')
        
        for restart in range(restarts):
            # Get initial key guess
            if restart == 0:
                key = self.get_initial_key(ciphertext)
            else:
                key = self._random_key()
            
            # Hill climb from this starting point
            result = self._hill_climb(ciphertext, key, max_iterations)
            
            if result['score'] < best_score:
                best_score = result['score']
                best_result = result
                best_result['restart'] = restart
        
        return best_result
    
    def get_initial_key(self, ciphertext: str) -> str:
        """
        Generate initial key guess using frequency analysis.
        
        Maps most common ciphertext letters to most common English letters.
        """
        # Get ciphertext frequencies
        freq = self.freq_analyzer.analyze(ciphertext)
        sorted_cipher = sorted(freq.items(), key=lambda x: -x[1])
        
        # English letters sorted by frequency
        english_order = 'ETAOINSHRDLCUMWFGYPBVKJXQZ'
        
        # Build key mapping
        key = [''] * 26
        used = set()
        
        for cipher_letter, _ in sorted_cipher:
            for eng_letter in english_order:
                if eng_letter not in used:
                    # Map: to decrypt, cipher_letter -> eng_letter
                    # Key index is cipher_letter, value is plaintext letter
                    idx = ord(cipher_letter) - ord('A')
                    key[idx] = eng_letter
                    used.add(eng_letter)
                    break
        
        return ''.join(key)
    
    def _random_key(self) -> str:
        """Generate random key."""
        letters = list(self.ALPHABET)
        random.shuffle(letters)
        return ''.join(letters)
    
    def _hill_climb(self, ciphertext: str, initial_key: str, 
                    max_iterations: int) -> dict:
        """
        Perform hill-climbing optimization.
        
        Returns best result found.
        """
        current_key = initial_key
        current_plaintext = self._decrypt_with_key(ciphertext, current_key)
        current_score = self._score_text(current_plaintext)
        
        iterations = 0
        no_improvement = 0
        
        while iterations < max_iterations and no_improvement < 1000:
            # Generate neighbor by swapping two letters
            new_key = self._swap_random(current_key)
            new_plaintext = self._decrypt_with_key(ciphertext, new_key)
            new_score = self._score_text(new_plaintext)
            
            if new_score < current_score:
                current_key = new_key
                current_plaintext = new_plaintext
                current_score = new_score
                no_improvement = 0
            else:
                no_improvement += 1
            
            iterations += 1
        
        return {
            'plaintext': current_plaintext,
            'key': current_key,
            'score': current_score,
            'iterations': iterations
        }
    
    def _swap_random(self, key: str) -> str:
        """Swap two random positions in key."""
        key_list = list(key)
        i, j = random.sample(range(26), 2)
        key_list[i], key_list[j] = key_list[j], key_list[i]
        return ''.join(key_list)
    
    def _decrypt_with_key(self, ciphertext: str, key: str) -> str:
        """Decrypt ciphertext using key (key maps cipher->plain)."""
        # Key is the decryption mapping: key[i] is what letter i decrypts to
        decrypt_map = str.maketrans(self.ALPHABET, key)
        decrypt_map.update(str.maketrans(self.ALPHABET.lower(), key.lower()))
        return ciphertext.translate(decrypt_map)
    
    def _score_text(self, text: str) -> float:
        """
        Score text using combination of metrics.
        
        Uses bigram/trigram scores for better results.
        """
        # Weight ngram scores more heavily for substitution
        bigram_score = self.ngram_analyzer.score_bigrams(text)
        trigram_score = self.ngram_analyzer.score_trigrams(text)
        chi_sq = self.freq_analyzer.compare_to_english(text)
        
        # Invert ngram scores (higher is better -> lower score)
        # Combine with chi-squared
        combined = chi_sq - (bigram_score * 10) - (trigram_score * 20)
        return combined
    
    def crack_with_crib(self, ciphertext: str, crib: str, 
                        crib_position: int = None) -> dict:
        """
        Crack using a known plaintext fragment (crib).
        
        Args:
            ciphertext: Encrypted text
            crib: Known plaintext fragment
            crib_position: Position of crib in plaintext (optional)
        """
        clean_cipher = ''.join(c.upper() for c in ciphertext if c.isalpha())
        clean_crib = crib.upper()
        
        if crib_position is not None:
            positions = [crib_position]
        else:
            # Try all positions
            positions = range(len(clean_cipher) - len(clean_crib) + 1)
        
        best_result = None
        best_score = float('inf')
        
        for pos in positions:
            # Build partial key from crib
            partial_key = {}
            valid = True
            
            for i, (c, p) in enumerate(zip(clean_cipher[pos:pos+len(clean_crib)], clean_crib)):
                if c in partial_key:
                    if partial_key[c] != p:
                        valid = False
                        break
                else:
                    partial_key[c] = p
            
            if not valid:
                continue
            
            # Complete the key and crack
            key = self._complete_key(partial_key)
            result = self._hill_climb(ciphertext, key, max_iterations=5000)
            
            if result['score'] < best_score:
                best_score = result['score']
                best_result = result
                best_result['crib_position'] = pos
        
        return best_result
    
    def _complete_key(self, partial: dict) -> str:
        """Complete a partial key mapping."""
        used_values = set(partial.values())
        available = [c for c in self.ALPHABET if c not in used_values]
        random.shuffle(available)
        
        key = []
        for letter in self.ALPHABET:
            if letter in partial:
                key.append(partial[letter])
            else:
                key.append(available.pop())
        
        return ''.join(key)
    
    def get_key_mapping(self, key: str) -> dict:
        """Return human-readable key mapping."""
        return {self.ALPHABET[i]: key[i] for i in range(26)}


if __name__ == "__main__":
    cracker = SubstitutionCracker()
    
    # Create test ciphertext
    cipher = SubstitutionCipher.random(seed=42)
    plaintext = """THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG. 
    THIS IS A TEST OF THE SUBSTITUTION CIPHER CRACKING ALGORITHM."""
    ciphertext = cipher.encrypt(plaintext)
    
    print(f"Original cipher key: {cipher.key}")
    print(f"Ciphertext: {ciphertext[:50]}...")
    print()
    
    # Attempt to crack
    print("Cracking (this may take a moment)...")
    result = cracker.crack(ciphertext, max_iterations=10000, restarts=3)
    
    print(f"\nRecovered key: {result['key']}")
    print(f"Plaintext: {result['plaintext'][:50]}...")
    print(f"Score: {result['score']:.4f}")
    print(f"Iterations: {result['iterations']}")
