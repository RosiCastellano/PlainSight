"""Vigenère cipher cracking using Kasiski examination and frequency analysis."""
import math
import sys
from pathlib import Path
from collections import Counter
sys.path.insert(0, str(Path(__file__).parent.parent))

from ciphers.vigenere import VigenereCipher
from ciphers.caesar import CaesarCipher
from analysis.frequency import FrequencyAnalyzer
from analysis.scoring import PlaintextScorer
from analysis.ngrams import NGramAnalyzer

class VigenereCracker:
    """
    Crack Vigenère ciphers using Kasiski examination and frequency analysis.
    
    Steps:
    1. Find repeated sequences (Kasiski examination)
    2. Analyze spacings to find likely key length
    3. Split ciphertext into columns by key length
    4. Crack each column as a Caesar cipher
    
    Example:
        >>> cracker = VigenereCracker()
        >>> result = cracker.crack("LXFOPVEFRNHR")
        >>> result['key']
        'LEMON'
    """
    
    def __init__(self):
        """Initialize cracker with analysis tools."""
        self.freq_analyzer = FrequencyAnalyzer()
        self.scorer = PlaintextScorer()
        self.ngram_analyzer = NGramAnalyzer()
    
    def crack(self, ciphertext: str, max_key_length: int = 20) -> dict:
        """
        Attempt to crack Vigenère cipher.
        
        Returns:
            dict with 'plaintext', 'key', 'key_length', 'score'
        """
        # Clean ciphertext
        clean = ''.join(c.upper() for c in ciphertext if c.isalpha())
        
        # Find likely key lengths
        key_lengths = self.find_key_length(clean, max_length=max_key_length)
        
        best_result = None
        best_score = float('inf')
        
        # Try top 3 key length candidates
        for key_length, _ in key_lengths[:3]:
            if key_length == 0:
                continue
                
            key = self.recover_key(clean, key_length)
            plaintext = VigenereCipher(key).decrypt(ciphertext)
            score = self.scorer.score(plaintext)
            
            if score < best_score:
                best_score = score
                best_result = {
                    'plaintext': plaintext,
                    'key': key,
                    'key_length': key_length,
                    'score': score
                }
        
        if best_result is None:
            # Fallback: try key length 3-7
            for key_length in range(3, 8):
                key = self.recover_key(clean, key_length)
                plaintext = VigenereCipher(key).decrypt(ciphertext)
                score = self.scorer.score(plaintext)
                
                if best_result is None or score < best_score:
                    best_score = score
                    best_result = {
                        'plaintext': plaintext,
                        'key': key,
                        'key_length': key_length,
                        'score': score
                    }
        
        return best_result
    
    def find_key_length(self, ciphertext: str, max_length: int = 20) -> list:
        """
        Find likely key lengths using multiple methods.
        
        Returns list of (key_length, confidence) tuples sorted by confidence.
        """
        scores = {}
        
        # Method 1: Kasiski examination
        kasiski_lengths = self.kasiski_examination(ciphertext)
        for length, count in kasiski_lengths.items():
            if 2 <= length <= max_length:
                scores[length] = scores.get(length, 0) + count * 2
        
        # Method 2: Index of coincidence analysis
        ic_scores = self.ic_analysis(ciphertext, max_length)
        for length, ic in ic_scores:
            # Higher IC = more likely
            scores[length] = scores.get(length, 0) + ic * 100
        
        # Sort by score
        ranked = sorted(scores.items(), key=lambda x: -x[1])
        return ranked if ranked else [(3, 0)]
    
    def kasiski_examination(self, ciphertext: str) -> dict:
        """
        Perform Kasiski examination to find repeated sequences.
        
        Returns dict mapping potential key lengths to occurrence counts.
        """
        repeated = self.ngram_analyzer.find_repeated_sequences(
            ciphertext, min_length=3, max_length=6
        )
        
        # Collect all spacings
        all_spacings = []
        for positions in repeated.values():
            spacings = self.ngram_analyzer.get_spacings(positions)
            all_spacings.extend(spacings)
        
        # Find GCDs of spacings as potential key lengths
        key_length_counts = Counter()
        for spacing in all_spacings:
            for divisor in range(2, min(spacing + 1, 21)):
                if spacing % divisor == 0:
                    key_length_counts[divisor] += 1
        
        return dict(key_length_counts)
    
    def ic_analysis(self, ciphertext: str, max_length: int = 20) -> list:
        """
        Analyze Index of Coincidence for different key lengths.
        
        Returns list of (key_length, average_ic) tuples.
        """
        results = []
        
        for key_length in range(1, max_length + 1):
            columns = self.split_into_columns(ciphertext, key_length)
            
            # Calculate average IC across columns
            total_ic = 0
            for col in columns:
                if len(col) > 1:
                    total_ic += self.freq_analyzer.index_of_coincidence(col)
            
            avg_ic = total_ic / len(columns) if columns else 0
            results.append((key_length, avg_ic))
        
        return sorted(results, key=lambda x: -x[1])
    
    def split_into_columns(self, ciphertext: str, key_length: int) -> list:
        """Split ciphertext into columns based on key length."""
        columns = ['' for _ in range(key_length)]
        for i, char in enumerate(ciphertext):
            columns[i % key_length] += char
        return columns
    
    def recover_key(self, ciphertext: str, key_length: int) -> str:
        """
        Recover the key given a known key length.
        
        Cracks each column as a Caesar cipher.
        """
        columns = self.split_into_columns(ciphertext, key_length)
        key = ''
        
        for col in columns:
            # Find best Caesar shift for this column
            best_shift = 0
            best_score = float('inf')
            
            for shift in range(26):
                decrypted = CaesarCipher(shift).decrypt(col)
                score = self.freq_analyzer.compare_to_english(decrypted)
                
                if score < best_score:
                    best_score = score
                    best_shift = shift
            
            key += chr(ord('A') + best_shift)
        
        return key
    
    def crack_with_known_length(self, ciphertext: str, key_length: int) -> dict:
        """Crack Vigenère when key length is known."""
        clean = ''.join(c.upper() for c in ciphertext if c.isalpha())
        key = self.recover_key(clean, key_length)
        plaintext = VigenereCipher(key).decrypt(ciphertext)
        
        return {
            'plaintext': plaintext,
            'key': key,
            'key_length': key_length,
            'score': self.scorer.score(plaintext)
        }


if __name__ == "__main__":
    cracker = VigenereCracker()
    
    # Create test ciphertext
    key = "LEMON"
    plaintext = "ATTACK AT DAWN TOMORROW WE STRIKE THE ENEMY CAMP"
    ciphertext = VigenereCipher(key).encrypt(plaintext)
    
    print(f"Original:   {plaintext}")
    print(f"Key:        {key}")
    print(f"Ciphertext: {ciphertext}")
    print()
    
    # Attempt to crack
    result = cracker.crack(ciphertext)
    
    print(f"Recovered key: {result['key']}")
    print(f"Key length:    {result['key_length']}")
    print(f"Plaintext:     {result['plaintext']}")
    print(f"Score:         {result['score']:.4f}")
    
    # Show key length analysis
    print("\nKey length candidates:")
    clean = ''.join(c for c in ciphertext if c.isalpha())
    lengths = cracker.find_key_length(clean)
    for length, score in lengths[:5]:
        print(f"  Length {length}: score {score:.2f}")
