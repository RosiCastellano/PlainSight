"""N-gram analysis for cryptanalysis."""
from collections import Counter

class NGramAnalyzer:
    """
    Analyze n-gram (bigram, trigram, etc.) frequencies.
    
    Example:
        >>> analyzer = NGramAnalyzer()
        >>> bigrams = analyzer.get_ngrams("HELLO", n=2)
        >>> bigrams
        {'HE': 1, 'EL': 1, 'LL': 1, 'LO': 1}
    """
    
    # Common English bigrams
    ENGLISH_BIGRAMS = {
        'TH': 0.0356, 'HE': 0.0307, 'IN': 0.0243, 'ER': 0.0205,
        'AN': 0.0199, 'RE': 0.0185, 'ON': 0.0176, 'AT': 0.0149,
        'EN': 0.0145, 'ND': 0.0135, 'TI': 0.0134, 'ES': 0.0134,
        'OR': 0.0128, 'TE': 0.0120, 'OF': 0.0117, 'ED': 0.0117,
        'IS': 0.0113, 'IT': 0.0112, 'AL': 0.0109, 'AR': 0.0107
    }
    
    # Common English trigrams
    ENGLISH_TRIGRAMS = {
        'THE': 0.0181, 'AND': 0.0073, 'ING': 0.0072, 'HER': 0.0036,
        'HAT': 0.0033, 'HIS': 0.0032, 'THA': 0.0031, 'ERE': 0.0031,
        'FOR': 0.0028, 'ENT': 0.0028, 'ION': 0.0027, 'TER': 0.0027,
        'WAS': 0.0026, 'YOU': 0.0025, 'ITH': 0.0025, 'VER': 0.0024,
        'ALL': 0.0023, 'WIT': 0.0023, 'THI': 0.0022, 'TIO': 0.0022
    }
    
    def __init__(self):
        """Initialize n-gram analyzer."""
        pass
    
    def get_ngrams(self, text: str, n: int = 2) -> dict:
        """
        Extract all n-grams and their counts from text.
        
        Args:
            text: Input text (only letters are considered)
            n: Size of n-gram (2=bigram, 3=trigram, etc.)
        
        Returns:
            Dictionary mapping n-grams to counts
        """
        # Clean text - letters only, uppercase
        clean = ''.join(c.upper() for c in text if c.isalpha())
        
        if len(clean) < n:
            return {}
        
        ngrams = [clean[i:i+n] for i in range(len(clean) - n + 1)]
        return dict(Counter(ngrams))
    
    def get_ngram_frequencies(self, text: str, n: int = 2) -> dict:
        """Get n-gram frequencies (normalized to sum to 1)."""
        counts = self.get_ngrams(text, n)
        total = sum(counts.values())
        
        if total == 0:
            return {}
        
        return {ngram: count / total for ngram, count in counts.items()}
    
    def get_most_common(self, text: str, n: int = 2, top: int = 10) -> list:
        """Get most common n-grams as (ngram, count) tuples."""
        counts = self.get_ngrams(text, n)
        return Counter(counts).most_common(top)
    
    def score_bigrams(self, text: str) -> float:
        """
        Score text based on English bigram frequencies.
        
        Returns sum of English bigram frequencies found in text.
        Higher score = more English-like.
        """
        bigrams = self.get_ngrams(text, n=2)
        total = sum(bigrams.values()) or 1
        
        score = 0.0
        for bigram, count in bigrams.items():
            if bigram in self.ENGLISH_BIGRAMS:
                score += self.ENGLISH_BIGRAMS[bigram] * (count / total)
        
        return score
    
    def score_trigrams(self, text: str) -> float:
        """
        Score text based on English trigram frequencies.
        
        Higher score = more English-like.
        """
        trigrams = self.get_ngrams(text, n=3)
        total = sum(trigrams.values()) or 1
        
        score = 0.0
        for trigram, count in trigrams.items():
            if trigram in self.ENGLISH_TRIGRAMS:
                score += self.ENGLISH_TRIGRAMS[trigram] * (count / total)
        
        return score
    
    def find_repeated_sequences(self, text: str, min_length: int = 3, max_length: int = 6) -> dict:
        """
        Find repeated sequences (useful for Kasiski examination).
        
        Returns dict mapping sequences to list of positions where they occur.
        """
        clean = ''.join(c.upper() for c in text if c.isalpha())
        repeated = {}
        
        for length in range(min_length, max_length + 1):
            ngrams = {}
            for i in range(len(clean) - length + 1):
                seq = clean[i:i+length]
                if seq not in ngrams:
                    ngrams[seq] = []
                ngrams[seq].append(i)
            
            # Keep only repeated sequences
            for seq, positions in ngrams.items():
                if len(positions) > 1:
                    repeated[seq] = positions
        
        return repeated
    
    def get_spacings(self, positions: list) -> list:
        """Calculate spacings between positions (for Kasiski)."""
        spacings = []
        for i in range(len(positions)):
            for j in range(i + 1, len(positions)):
                spacings.append(positions[j] - positions[i])
        return spacings


if __name__ == "__main__":
    analyzer = NGramAnalyzer()
    
    text = "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG AND THE CAT"
    
    print(f"Text: {text}\n")
    
    print("Top 10 Bigrams:")
    for bigram, count in analyzer.get_most_common(text, n=2, top=10):
        print(f"  {bigram}: {count}")
    
    print(f"\nBigram score: {analyzer.score_bigrams(text):.4f}")
    print(f"Trigram score: {analyzer.score_trigrams(text):.4f}")
    
    print("\nRepeated sequences:")
    repeated = analyzer.find_repeated_sequences(text)
    for seq, positions in sorted(repeated.items(), key=lambda x: -len(x[1]))[:5]:
        print(f"  '{seq}' at positions: {positions}")
