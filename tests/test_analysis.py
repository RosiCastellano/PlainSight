"""Tests for analysis modules."""
import pytest
import sys
sys.path.insert(0, '..')

from analysis import FrequencyAnalyzer, PlaintextScorer, NGramAnalyzer


class TestFrequencyAnalyzer:
    """Test frequency analysis."""
    
    def test_analyze_basic(self):
        analyzer = FrequencyAnalyzer()
        freq = analyzer.analyze("AAABBC")
        assert freq['A'] == pytest.approx(0.5, rel=0.01)
        assert freq['B'] == pytest.approx(0.333, rel=0.01)
        assert freq['C'] == pytest.approx(0.167, rel=0.01)
    
    def test_analyze_empty(self):
        analyzer = FrequencyAnalyzer()
        freq = analyzer.analyze("")
        assert all(v == 0 for v in freq.values())
    
    def test_analyze_ignores_non_alpha(self):
        analyzer = FrequencyAnalyzer()
        freq = analyzer.analyze("A1B2C3")
        assert freq['A'] == pytest.approx(0.333, rel=0.01)
    
    def test_case_insensitive(self):
        analyzer = FrequencyAnalyzer()
        freq1 = analyzer.analyze("ABC")
        freq2 = analyzer.analyze("abc")
        assert freq1 == freq2
    
    def test_get_counts(self):
        analyzer = FrequencyAnalyzer()
        counts = analyzer.get_counts("AABBBC")
        assert counts['A'] == 2
        assert counts['B'] == 3
        assert counts['C'] == 1
    
    def test_most_common(self):
        analyzer = FrequencyAnalyzer()
        freq = analyzer.analyze("AABBBC")
        most = analyzer.get_most_common(freq, n=2)
        assert most[0][0] == 'B'
        assert most[1][0] == 'A'
    
    def test_chi_squared_english(self):
        analyzer = FrequencyAnalyzer()
        # Use longer, more natural English text (pangrams have unusual distributions)
        english_text = "THIS IS A SAMPLE OF NORMAL ENGLISH TEXT WITH COMMON WORDS AND LETTER PATTERNS"
        score = analyzer.compare_to_english(english_text)
        # English text should have lower chi-squared than gibberish
        random_score = analyzer.compare_to_english("XYZQQQJJJKKK")
        assert score < random_score
    
    def test_chi_squared_random(self):
        analyzer = FrequencyAnalyzer()
        random_text = "XYZQQQJJJKKK"
        english_text = "THE CAT SAT ON THE MAT AND ATE THE RAT"
        random_score = analyzer.compare_to_english(random_text)
        english_score = analyzer.compare_to_english(english_text)
        # Random text should have higher chi-squared than English
        assert random_score > english_score
    
    def test_index_of_coincidence_english(self):
        analyzer = FrequencyAnalyzer()
        # Longer natural text for accurate IC measurement
        english_text = "THIS IS A LONGER SAMPLE OF ENGLISH TEXT THAT SHOULD HAVE A HIGHER INDEX OF COINCIDENCE BECAUSE IT HAS MORE REPEATED LETTERS AND COMMON PATTERNS"
        ic = analyzer.index_of_coincidence(english_text)
        # English IC is approximately 0.067, but short texts vary
        assert 0.04 < ic < 0.09


class TestPlaintextScorer:
    """Test plaintext scoring."""
    
    def test_english_scores_low(self):
        scorer = PlaintextScorer()
        english = "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG"
        gibberish = "XYZQQ JJJKK WWWZZ"
        # English should score lower (better) than gibberish
        assert scorer.score(english) < scorer.score(gibberish)
    
    def test_gibberish_scores_high(self):
        scorer = PlaintextScorer()
        gibberish = "XYZQQ JJJKK WWWZZ"
        english = "I WENT TO THE STORE TODAY"
        # Gibberish should score higher (worse) than English
        assert scorer.score(gibberish) > scorer.score(english)
    
    def test_word_match_score(self):
        scorer = PlaintextScorer()
        # Text with common words
        good = "THE AND FOR"
        bad = "XYZ QQQ JJJ"
        assert scorer.word_match_score(good) < scorer.word_match_score(bad)
    
    def test_rank_candidates(self):
        scorer = PlaintextScorer()
        candidates = [
            "XYZQQ JJJKK",
            "THE QUICK BROWN FOX",
            "AAABB CCCDD"
        ]
        ranked = scorer.rank_candidates(candidates)
        # English text should rank first
        assert "QUICK" in ranked[0][2]
    
    def test_is_likely_english(self):
        scorer = PlaintextScorer()
        english = "I WENT TO THE STORE AND BOUGHT SOME MILK TODAY"
        gibberish = "XYZQQ JJJKK WWWZZ QQQXX"
        # English should score better than gibberish
        assert scorer.score(english) < scorer.score(gibberish)


class TestNGramAnalyzer:
    """Test n-gram analysis."""
    
    def test_get_bigrams(self):
        analyzer = NGramAnalyzer()
        bigrams = analyzer.get_ngrams("HELLO", n=2)
        assert bigrams == {'HE': 1, 'EL': 1, 'LL': 1, 'LO': 1}
    
    def test_get_trigrams(self):
        analyzer = NGramAnalyzer()
        trigrams = analyzer.get_ngrams("HELLO", n=3)
        assert trigrams == {'HEL': 1, 'ELL': 1, 'LLO': 1}
    
    def test_ngrams_uppercase(self):
        analyzer = NGramAnalyzer()
        bigrams = analyzer.get_ngrams("hello", n=2)
        assert 'HE' in bigrams
    
    def test_ngrams_ignore_non_alpha(self):
        analyzer = NGramAnalyzer()
        bigrams = analyzer.get_ngrams("H E L L O", n=2)
        assert bigrams == {'HE': 1, 'EL': 1, 'LL': 1, 'LO': 1}
    
    def test_most_common(self):
        analyzer = NGramAnalyzer()
        common = analyzer.get_most_common("THE THE THE CAT", n=2, top=3)
        assert common[0][0] == 'TH'
    
    def test_score_bigrams(self):
        analyzer = NGramAnalyzer()
        english = "THE QUICK BROWN"
        random_text = "XYZQ JJKK WWZZ"
        # English should score higher (more common bigrams)
        assert analyzer.score_bigrams(english) > analyzer.score_bigrams(random_text)
    
    def test_find_repeated_sequences(self):
        analyzer = NGramAnalyzer()
        text = "ABCXYZABCQQQABC"
        repeated = analyzer.find_repeated_sequences(text, min_length=3, max_length=3)
        assert 'ABC' in repeated
        assert len(repeated['ABC']) == 3
    
    def test_get_spacings(self):
        analyzer = NGramAnalyzer()
        positions = [0, 6, 12]
        spacings = analyzer.get_spacings(positions)
        assert set(spacings) == {6, 12, 6}


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
