"""Caesar cipher cracking via brute force with scoring."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from ciphers.caesar import CaesarCipher
from analysis.scoring import PlaintextScorer
from analysis.frequency import FrequencyAnalyzer

class CaesarCracker:
    """
    Crack Caesar ciphers using brute-force with intelligent scoring.
    
    Example:
        >>> cracker = CaesarCracker()
        >>> result = cracker.crack("KHOOR ZRUOG")
        >>> result['plaintext']
        'HELLO WORLD'
        >>> result['key']
        3
    """
    
    def __init__(self):
        """Initialize cracker with scorer."""
        self.scorer = PlaintextScorer()
        self.freq_analyzer = FrequencyAnalyzer()
    
    def crack(self, ciphertext: str, top_n: int = 3) -> dict:
        """
        Crack Caesar cipher and return best result.
        
        Returns:
            dict with 'plaintext', 'key', 'score', and 'candidates'
        """
        candidates = self.get_all_candidates(ciphertext)
        ranked = self.scorer.rank_candidates(candidates)
        
        best_score, best_key, best_text = ranked[0]
        
        return {
            'plaintext': best_text,
            'key': best_key,
            'score': best_score,
            'candidates': ranked[:top_n]
        }
    
    def get_all_candidates(self, ciphertext: str) -> list:
        """Generate all 26 possible decryptions."""
        return [(shift, CaesarCipher(shift).decrypt(ciphertext)) 
                for shift in range(26)]
    
    def crack_with_frequency(self, ciphertext: str) -> dict:
        """
        Crack using frequency analysis (faster for long texts).
        
        Finds the shift that best aligns 'E' with most common letter.
        """
        freq = self.freq_analyzer.analyze(ciphertext)
        most_common = max(freq.items(), key=lambda x: x[1])[0]
        
        # Assume most common is 'E'
        likely_shift = (ord(most_common) - ord('E')) % 26
        
        # Also check if it might be 'T' or 'A'
        shifts_to_try = [
            likely_shift,
            (ord(most_common) - ord('T')) % 26,
            (ord(most_common) - ord('A')) % 26
        ]
        
        best_result = None
        best_score = float('inf')
        
        for shift in shifts_to_try:
            plaintext = CaesarCipher(shift).decrypt(ciphertext)
            score = self.scorer.score(plaintext)
            
            if score < best_score:
                best_score = score
                best_result = {
                    'plaintext': plaintext,
                    'key': shift,
                    'score': score
                }
        
        return best_result
    
    def analyze(self, ciphertext: str) -> dict:
        """
        Full analysis of ciphertext.
        
        Returns detailed breakdown including frequency analysis.
        """
        freq = self.freq_analyzer.analyze(ciphertext)
        ic = self.freq_analyzer.index_of_coincidence(ciphertext)
        
        result = self.crack(ciphertext, top_n=5)
        
        result['analysis'] = {
            'ciphertext_length': len([c for c in ciphertext if c.isalpha()]),
            'index_of_coincidence': ic,
            'most_common_letters': self.freq_analyzer.get_most_common(freq, n=5),
            'frequency_distribution': freq
        }
        
        return result


if __name__ == "__main__":
    cracker = CaesarCracker()
    
    # Test with known ciphertext
    ciphertext = "WKH TXLFN EURZQ IRA MXPSV RYHU WKH ODCB GRJ"
    
    print(f"Ciphertext: {ciphertext}\n")
    
    result = cracker.analyze(ciphertext)
    
    print(f"Best decryption (key={result['key']}):")
    print(f"  {result['plaintext']}")
    print(f"  Score: {result['score']:.4f}")
    
    print(f"\nTop 5 candidates:")
    for score, key, text in result['candidates']:
        print(f"  Shift {key:2d} | Score: {score:.4f} | {text[:30]}...")
    
    print(f"\nAnalysis:")
    print(f"  Length: {result['analysis']['ciphertext_length']} letters")
    print(f"  IC: {result['analysis']['index_of_coincidence']:.4f}")
    print(f"  Most common: {result['analysis']['most_common_letters'][:3]}")
