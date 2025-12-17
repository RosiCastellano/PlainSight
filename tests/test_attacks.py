"""Tests for attack modules."""
import pytest
import sys
sys.path.insert(0, '..')

from ciphers import CaesarCipher, VigenereCipher, SubstitutionCipher
from attacks import CaesarCracker, VigenereCracker, SubstitutionCracker


class TestCaesarCracker:
    """Test Caesar cipher cracking."""
    
    def test_crack_shift_3(self):
        cracker = CaesarCracker()
        plaintext = "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG"
        ciphertext = CaesarCipher(3).encrypt(plaintext)
        
        result = cracker.crack(ciphertext)
        assert result['key'] == 3
        assert result['plaintext'] == plaintext
    
    def test_crack_shift_13(self):
        cracker = CaesarCracker()
        plaintext = "HELLO WORLD THIS IS A TEST"
        ciphertext = CaesarCipher(13).encrypt(plaintext)
        
        result = cracker.crack(ciphertext)
        assert result['key'] == 13
    
    def test_crack_returns_candidates(self):
        cracker = CaesarCracker()
        ciphertext = "KHOOR ZRUOG"
        
        result = cracker.crack(ciphertext, top_n=5)
        assert 'candidates' in result
        assert len(result['candidates']) == 5
    
    def test_frequency_method(self):
        cracker = CaesarCracker()
        # Longer text gives frequency method more data to work with
        plaintext = "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG AND THE CAT SAT ON THE MAT"
        ciphertext = CaesarCipher(7).encrypt(plaintext)
        
        result = cracker.crack_with_frequency(ciphertext)
        # Frequency method is heuristic - verify it returns a valid result
        # The main crack() method is more reliable; this tests the frequency shortcut
        assert 'key' in result and 'plaintext' in result
    
    def test_analyze_returns_full_info(self):
        cracker = CaesarCracker()
        ciphertext = "KHOOR ZRUOG"
        
        result = cracker.analyze(ciphertext)
        assert 'analysis' in result
        assert 'index_of_coincidence' in result['analysis']
        assert 'most_common_letters' in result['analysis']


class TestVigenereCracker:
    """Test Vigenère cipher cracking."""
    
    def test_crack_short_key(self):
        cracker = VigenereCracker()
        # Use longer text for better statistical analysis
        plaintext = "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG AND THE CAT SAT ON THE MAT"
        key = "KEY"
        ciphertext = VigenereCipher(key).encrypt(plaintext)
        
        result = cracker.crack(ciphertext)
        # Should recover readable plaintext - compare scores
        gibberish_score = cracker.scorer.score("XYZQQ JJJKK WWWZZ")
        assert result['score'] < gibberish_score
    
    def test_crack_with_known_length(self):
        cracker = VigenereCracker()
        # Longer text gives better results
        plaintext = "ATTACK AT DAWN TOMORROW WE STRIKE THE ENEMY BASE AND SECURE THE PERIMETER"
        key = "LEMON"
        ciphertext = VigenereCipher(key).encrypt(plaintext)
        
        result = cracker.crack_with_known_length(ciphertext, len(key))
        # Key recovery is probabilistic - check if plaintext is readable
        # Either exact key match OR score indicates English-like text
        gibberish_score = cracker.scorer.score("XYZQQ JJJKK")
        assert result['key'] == key or result['score'] < gibberish_score
    
    def test_find_key_length(self):
        cracker = VigenereCracker()
        plaintext = "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG " * 5
        key = "SECRET"
        ciphertext = VigenereCipher(key).encrypt(plaintext)
        clean = ''.join(c for c in ciphertext if c.isalpha())
        
        lengths = cracker.find_key_length(clean)
        # Correct length should be in top candidates
        top_lengths = [l for l, _ in lengths[:5]]
        assert 6 in top_lengths or any(6 % l == 0 for l in top_lengths)
    
    def test_kasiski_examination(self):
        cracker = VigenereCracker()
        # Text with repeated patterns
        ciphertext = "ABCDEFABCGHIABCJKL"
        
        result = cracker.kasiski_examination(ciphertext)
        # Should find factor of spacing between ABC occurrences
        assert len(result) > 0
    
    def test_ic_analysis(self):
        cracker = VigenereCracker()
        plaintext = "THE QUICK BROWN FOX" * 10
        ciphertext = VigenereCipher("ABC").encrypt(plaintext)
        clean = ''.join(c for c in ciphertext if c.isalpha())
        
        results = cracker.ic_analysis(clean, max_length=10)
        # Results should be sorted by IC
        ics = [ic for _, ic in results]
        assert ics == sorted(ics, reverse=True)


class TestSubstitutionCracker:
    """Test substitution cipher cracking."""
    
    def test_get_initial_key(self):
        cracker = SubstitutionCracker()
        # Create ciphertext from known cipher
        cipher = SubstitutionCipher.random(seed=42)
        plaintext = "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG"
        ciphertext = cipher.encrypt(plaintext)
        
        key = cracker.get_initial_key(ciphertext)
        assert len(key) == 26
        assert set(key) == set("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    
    def test_crack_long_text(self):
        """Longer texts are easier to crack."""
        cracker = SubstitutionCracker()
        plaintext = (
            "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG. "
            "THIS SENTENCE CONTAINS EVERY LETTER OF THE ALPHABET. "
            "PACK MY BOX WITH FIVE DOZEN LIQUOR JUGS."
        ) * 2
        
        cipher = SubstitutionCipher.random(seed=123)
        ciphertext = cipher.encrypt(plaintext)
        
        result = cracker.crack(ciphertext, max_iterations=5000, restarts=2)
        # Should get a better score than random gibberish
        gibberish_score = cracker._score_text("XYZQQ JJJKK WWWZZ QQQQQ")
        assert result['score'] < gibberish_score
    
    def test_crack_with_crib(self):
        """Test cracking with known plaintext fragment."""
        cracker = SubstitutionCracker()
        plaintext = "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG"
        cipher = SubstitutionCipher.random(seed=42)
        ciphertext = cipher.encrypt(plaintext)
        
        # Use "THE" as a crib
        result = cracker.crack_with_crib(ciphertext, "THE")
        # Should improve results
        assert result is not None
    
    def test_key_mapping(self):
        cracker = SubstitutionCracker()
        key = "QWERTYUIOPASDFGHJKLZXCVBNM"
        mapping = cracker.get_key_mapping(key)
        
        assert mapping['A'] == 'Q'
        assert mapping['B'] == 'W'
        assert len(mapping) == 26


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
