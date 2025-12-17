"""Frequency analysis tools for cryptanalysis."""
import json
from pathlib import Path
from collections import Counter

class FrequencyAnalyzer:
    """
    Analyze letter frequency distributions in text.
    
    Example:
        >>> analyzer = FrequencyAnalyzer()
        >>> freq = analyzer.analyze("HELLO WORLD")
        >>> analyzer.get_most_common(freq, n=3)
        [('L', 0.3), ('O', 0.2), ('H', 0.1)]
    """
    
    # Standard English letter frequencies
    ENGLISH_FREQ = {
        'A': 0.08167, 'B': 0.01492, 'C': 0.02782, 'D': 0.04253,
        'E': 0.12702, 'F': 0.02228, 'G': 0.02015, 'H': 0.06094,
        'I': 0.06966, 'J': 0.00153, 'K': 0.00772, 'L': 0.04025,
        'M': 0.02406, 'N': 0.06749, 'O': 0.07507, 'P': 0.01929,
        'Q': 0.00095, 'R': 0.05987, 'S': 0.06327, 'T': 0.09056,
        'U': 0.02758, 'V': 0.00978, 'W': 0.02360, 'X': 0.00150,
        'Y': 0.01974, 'Z': 0.00074
    }
    
    def __init__(self, freq_file: str = None):
        """Initialize with optional custom frequency data file."""
        self.english_freq = self.ENGLISH_FREQ.copy()
        
        if freq_file:
            self._load_freq_file(freq_file)
    
    def _load_freq_file(self, filepath: str):
        """Load frequency data from JSON file."""
        path = Path(filepath)
        if path.exists():
            with open(path) as f:
                data = json.load(f)
                if 'letters' in data:
                    self.english_freq = data['letters']
    
    def analyze(self, text: str) -> dict:
        """
        Calculate letter frequency distribution.
        
        Returns dict mapping letters to their relative frequencies (0-1).
        """
        # Filter to letters only and uppercase
        letters = [c.upper() for c in text if c.isalpha()]
        total = len(letters)
        
        if total == 0:
            return {chr(i): 0.0 for i in range(ord('A'), ord('Z') + 1)}
        
        counts = Counter(letters)
        
        # Convert to frequencies
        freq = {}
        for letter in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
            freq[letter] = counts.get(letter, 0) / total
        
        return freq
    
    def get_counts(self, text: str) -> dict:
        """Get raw letter counts (not normalized)."""
        letters = [c.upper() for c in text if c.isalpha()]
        counts = Counter(letters)
        return {letter: counts.get(letter, 0) for letter in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'}
    
    def get_most_common(self, freq: dict, n: int = 5) -> list:
        """Return n most frequent letters as (letter, freq) tuples."""
        sorted_freq = sorted(freq.items(), key=lambda x: x[1], reverse=True)
        return sorted_freq[:n]
    
    def get_least_common(self, freq: dict, n: int = 5) -> list:
        """Return n least frequent letters as (letter, freq) tuples."""
        sorted_freq = sorted(freq.items(), key=lambda x: x[1])
        return sorted_freq[:n]
    
    def chi_squared(self, observed: dict, expected: dict = None) -> float:
        """
        Calculate chi-squared statistic comparing observed to expected frequencies.
        
        Lower values indicate closer match to expected English distribution.
        """
        if expected is None:
            expected = self.english_freq
        
        chi_sq = 0.0
        for letter in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
            obs = observed.get(letter, 0)
            exp = expected.get(letter, 0.001)  # Avoid division by zero
            chi_sq += ((obs - exp) ** 2) / exp
        
        return chi_sq
    
    def compare_to_english(self, text: str) -> float:
        """
        Compare text frequency to English, return chi-squared score.
        
        Lower score = more likely to be English.
        """
        freq = self.analyze(text)
        return self.chi_squared(freq)
    
    def index_of_coincidence(self, text: str) -> float:
        """
        Calculate Index of Coincidence (IC).
        
        English text typically has IC ≈ 0.067
        Random text has IC ≈ 0.038
        """
        counts = self.get_counts(text)
        n = sum(counts.values())
        
        if n <= 1:
            return 0.0
        
        numerator = sum(c * (c - 1) for c in counts.values())
        denominator = n * (n - 1)
        
        return numerator / denominator
    
    def frequency_distance(self, freq1: dict, freq2: dict) -> float:
        """Calculate sum of absolute differences between two frequency distributions."""
        return sum(abs(freq1.get(c, 0) - freq2.get(c, 0)) for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ')


if __name__ == "__main__":
    analyzer = FrequencyAnalyzer()
    
    # Analyze English text
    text = "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG"
    freq = analyzer.analyze(text)
    
    print("Letter Frequencies:")
    for letter, f in sorted(freq.items(), key=lambda x: -x[1])[:10]:
        bar = '█' * int(f * 50)
        print(f"  {letter}: {f:.3f} {bar}")
    
    print(f"\nChi-squared vs English: {analyzer.chi_squared(freq):.4f}")
    print(f"Index of Coincidence: {analyzer.index_of_coincidence(text):.4f}")
