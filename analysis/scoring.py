"""Plaintext scoring heuristics for ranking decryption candidates."""
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from analysis.frequency import FrequencyAnalyzer

class PlaintextScorer:
    """
    Score candidate plaintexts to identify likely English text.
    
    Uses multiple heuristics:
    - Chi-squared frequency analysis
    - Common word detection
    - Letter pattern analysis
    
    Example:
        >>> scorer = PlaintextScorer()
        >>> scorer.score("THE QUICK BROWN FOX")
        0.023  # Lower = more likely English
        >>> scorer.score("XYZ QQQ JJJJ KKK")
        0.891  # Higher = less likely English
    """
    
    COMMON_WORDS = {
        'THE', 'BE', 'TO', 'OF', 'AND', 'A', 'IN', 'THAT', 'HAVE', 'I',
        'IT', 'FOR', 'NOT', 'ON', 'WITH', 'HE', 'AS', 'YOU', 'DO', 'AT',
        'THIS', 'BUT', 'HIS', 'BY', 'FROM', 'THEY', 'WE', 'SAY', 'HER',
        'SHE', 'OR', 'AN', 'WILL', 'MY', 'ONE', 'ALL', 'WOULD', 'THERE',
        'THEIR', 'WHAT', 'SO', 'UP', 'OUT', 'IF', 'ABOUT', 'WHO', 'GET',
        'WHICH', 'GO', 'ME', 'WHEN', 'MAKE', 'CAN', 'LIKE', 'TIME', 'NO',
        'JUST', 'HIM', 'KNOW', 'TAKE', 'PEOPLE', 'INTO', 'YEAR', 'YOUR',
        'GOOD', 'SOME', 'COULD', 'THEM', 'SEE', 'OTHER', 'THAN', 'THEN',
        'NOW', 'LOOK', 'ONLY', 'COME', 'ITS', 'OVER', 'THINK', 'ALSO',
        'IS', 'WAS', 'ARE', 'BEEN', 'HAS', 'HAD', 'DID', 'DOES'
    }
    
    def __init__(self):
        """Initialize scorer with frequency analyzer."""
        self.freq_analyzer = FrequencyAnalyzer()
    
    def score(self, text: str, method: str = 'combined') -> float:
        """
        Score text - lower scores indicate more likely English.
        
        Methods:
        - 'chi_squared': Statistical frequency analysis
        - 'word_match': Common word detection
        - 'combined': Weighted combination (default)
        """
        if method == 'chi_squared':
            return self.chi_squared_score(text)
        elif method == 'word_match':
            return self.word_match_score(text)
        else:
            return self.combined_score(text)
    
    def chi_squared_score(self, text: str) -> float:
        """Score based on chi-squared frequency analysis."""
        return self.freq_analyzer.compare_to_english(text)
    
    def word_match_score(self, text: str) -> float:
        """
        Score based on common English word detection.
        
        Returns value between 0-1. Lower = more word matches.
        """
        words = re.findall(r'[A-Za-z]+', text.upper())
        if not words:
            return 1.0
        
        matches = sum(1 for w in words if w in self.COMMON_WORDS)
        # Invert so lower is better
        return 1.0 - (matches / len(words))
    
    def combined_score(self, text: str) -> float:
        """
        Combined scoring using multiple heuristics.
        
        Weights:
        - 70% chi-squared (normalized)
        - 30% word match
        """
        chi_sq = self.chi_squared_score(text)
        word_match = self.word_match_score(text)
        
        # Normalize chi-squared (typical range 0-1 for good English)
        chi_sq_normalized = min(chi_sq / 0.5, 1.0)
        
        return 0.7 * chi_sq_normalized + 0.3 * word_match
    
    def rank_candidates(self, candidates: list, method: str = 'combined') -> list:
        """
        Rank list of candidate texts by score.
        
        Input: List of strings or (key, text) tuples
        Output: Sorted list of (score, key/index, text) tuples
        """
        results = []
        
        for i, item in enumerate(candidates):
            if isinstance(item, tuple):
                key, text = item
            else:
                key, text = i, item
            
            score = self.score(text, method)
            results.append((score, key, text))
        
        return sorted(results, key=lambda x: x[0])
    
    def is_likely_english(self, text: str, threshold: float = 0.4) -> bool:
        """Quick check if text is likely English."""
        return self.score(text) < threshold
    
    def get_score_breakdown(self, text: str) -> dict:
        """Get detailed score breakdown."""
        return {
            'chi_squared': self.chi_squared_score(text),
            'word_match': self.word_match_score(text),
            'combined': self.combined_score(text),
            'ic': self.freq_analyzer.index_of_coincidence(text)
        }


if __name__ == "__main__":
    scorer = PlaintextScorer()
    
    tests = [
        "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG",
        "WKH TXLFN EURZQ IRA MXPSV RYHU WKH ODCB GRJ",
        "XYZZY QQQQ JJJJ KKKKK WWWW",
        "I WENT TO THE STORE AND BOUGHT SOME MILK"
    ]
    
    print("Scoring Results (lower = more likely English):\n")
    for text in tests:
        breakdown = scorer.get_score_breakdown(text)
        print(f"Text: {text[:40]}...")
        print(f"  Combined:    {breakdown['combined']:.4f}")
        print(f"  Chi-squared: {breakdown['chi_squared']:.4f}")
        print(f"  Word match:  {breakdown['word_match']:.4f}")
        print(f"  IC:          {breakdown['ic']:.4f}")
        print()
