#!/usr/bin/env python3
"""
PlainSight - Classical Cryptanalysis Toolkit

Usage:
    python main.py encrypt <cipher> <text> --key <key>
    python main.py decrypt <cipher> <text> --key <key>
    python main.py crack <cipher> <ciphertext>
    python main.py analyze <text>
"""

import argparse
import sys

from ciphers import CaesarCipher, VigenereCipher, SubstitutionCipher
from analysis import FrequencyAnalyzer, PlaintextScorer
from attacks import CaesarCracker, VigenereCracker, SubstitutionCracker


def encrypt_command(args):
    """Handle encrypt command."""
    cipher_type = args.cipher.lower()
    text = args.text
    key = args.key
    
    if cipher_type == 'caesar':
        if key is None:
            print("Error: Caesar cipher requires --key (integer 0-25)")
            sys.exit(1)
        cipher = CaesarCipher(int(key))
        result = cipher.encrypt(text)
        
    elif cipher_type == 'vigenere':
        if key is None:
            print("Error: Vigenère cipher requires --key (keyword)")
            sys.exit(1)
        cipher = VigenereCipher(key)
        result = cipher.encrypt(text)
        
    elif cipher_type == 'substitution':
        if key is None:
            cipher = SubstitutionCipher.random()
            print(f"Generated random key: {cipher.key}")
        else:
            cipher = SubstitutionCipher(key)
        result = cipher.encrypt(text)
        
    else:
        print(f"Unknown cipher type: {cipher_type}")
        sys.exit(1)
    
    print(f"\nCiphertext: {result}")


def decrypt_command(args):
    """Handle decrypt command."""
    cipher_type = args.cipher.lower()
    text = args.text
    key = args.key
    
    if key is None:
        print("Error: Decryption requires --key")
        sys.exit(1)
    
    if cipher_type == 'caesar':
        cipher = CaesarCipher(int(key))
        result = cipher.decrypt(text)
        
    elif cipher_type == 'vigenere':
        cipher = VigenereCipher(key)
        result = cipher.decrypt(text)
        
    elif cipher_type == 'substitution':
        cipher = SubstitutionCipher(key)
        result = cipher.decrypt(text)
        
    else:
        print(f"Unknown cipher type: {cipher_type}")
        sys.exit(1)
    
    print(f"\nPlaintext: {result}")


def crack_command(args):
    """Handle crack command."""
    cipher_type = args.cipher.lower()
    ciphertext = args.ciphertext
    
    print(f"\n{'='*60}")
    print(f"PlainSight - Cracking {cipher_type.title()} Cipher")
    print(f"{'='*60}")
    print(f"\nCiphertext: {ciphertext[:50]}{'...' if len(ciphertext) > 50 else ''}")
    print(f"\nAnalyzing...")
    
    if cipher_type == 'caesar':
        cracker = CaesarCracker()
        result = cracker.analyze(ciphertext)
        
        print(f"\n[+] Best decryption (shift={result['key']}):")
        print(f"    {result['plaintext']}")
        print(f"    Score: {result['score']:.4f}")
        
        print(f"\nTop candidates:")
        for score, key, text in result['candidates']:
            preview = text[:40] + '...' if len(text) > 40 else text
            print(f"  Shift {key:2d} | Score: {score:.4f} | {preview}")
        
    elif cipher_type == 'vigenere':
        cracker = VigenereCracker()
        result = cracker.crack(ciphertext)
        
        print(f"\n[+] Recovered key: {result['key']}")
        print(f"    Key length: {result['key_length']}")
        print(f"    Score: {result['score']:.4f}")
        print(f"\nPlaintext:")
        print(f"    {result['plaintext']}")
        
    elif cipher_type == 'substitution':
        cracker = SubstitutionCracker()
        print("(This may take a moment...)")
        result = cracker.crack(ciphertext, max_iterations=10000, restarts=3)
        
        print(f"\n[+] Recovered key mapping:")
        print(f"    ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        print(f"    {result['key']}")
        print(f"    Score: {result['score']:.4f}")
        print(f"    Iterations: {result['iterations']}")
        print(f"\nPlaintext:")
        print(f"    {result['plaintext']}")
        
    else:
        print(f"Unknown cipher type: {cipher_type}")
        sys.exit(1)


def analyze_command(args):
    """Handle analyze command."""
    text = args.text
    
    analyzer = FrequencyAnalyzer()
    scorer = PlaintextScorer()
    
    print(f"\n{'='*60}")
    print("PlainSight - Frequency Analysis")
    print(f"{'='*60}")
    
    freq = analyzer.analyze(text)
    ic = analyzer.index_of_coincidence(text)
    score = scorer.score(text)
    
    letter_count = len([c for c in text if c.isalpha()])
    
    print(f"\nText length: {letter_count} letters")
    print(f"Index of Coincidence: {ic:.4f}")
    print(f"  (English ≈ 0.067, Random ≈ 0.038)")
    print(f"English likelihood score: {score:.4f}")
    print(f"  (Lower = more likely English)")
    
    print(f"\nLetter Frequency Distribution:")
    print("-" * 40)
    
    sorted_freq = sorted(freq.items(), key=lambda x: -x[1])
    for letter, f in sorted_freq:
        if f > 0:
            bar_len = int(f * 50)
            bar = '█' * bar_len
            eng_f = analyzer.english_freq[letter]
            diff = f - eng_f
            diff_str = f"+{diff:.3f}" if diff >= 0 else f"{diff:.3f}"
            print(f"  {letter}: {f:.3f} ({diff_str}) {bar}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='PlainSight - Classical Cryptanalysis Toolkit',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py encrypt caesar "HELLO WORLD" --key 3
  python main.py decrypt caesar "KHOOR ZRUOG" --key 3
  python main.py crack caesar "KHOOR ZRUOG"
  python main.py crack vigenere "LXFOPVEFRNHR"
  python main.py analyze "YOUR TEXT HERE"
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to run')
    
    # Encrypt command
    encrypt_parser = subparsers.add_parser('encrypt', help='Encrypt text')
    encrypt_parser.add_argument('cipher', choices=['caesar', 'vigenere', 'substitution'],
                                help='Cipher type')
    encrypt_parser.add_argument('text', help='Text to encrypt')
    encrypt_parser.add_argument('--key', '-k', help='Encryption key')
    
    # Decrypt command
    decrypt_parser = subparsers.add_parser('decrypt', help='Decrypt text')
    decrypt_parser.add_argument('cipher', choices=['caesar', 'vigenere', 'substitution'],
                                help='Cipher type')
    decrypt_parser.add_argument('text', help='Text to decrypt')
    decrypt_parser.add_argument('--key', '-k', required=True, help='Decryption key')
    
    # Crack command
    crack_parser = subparsers.add_parser('crack', help='Crack encrypted text')
    crack_parser.add_argument('cipher', choices=['caesar', 'vigenere', 'substitution'],
                              help='Cipher type')
    crack_parser.add_argument('ciphertext', help='Ciphertext to crack')
    
    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze text frequency')
    analyze_parser.add_argument('text', help='Text to analyze')
    
    args = parser.parse_args()
    
    if args.command is None:
        parser.print_help()
        sys.exit(0)
    
    if args.command == 'encrypt':
        encrypt_command(args)
    elif args.command == 'decrypt':
        decrypt_command(args)
    elif args.command == 'crack':
        crack_command(args)
    elif args.command == 'analyze':
        analyze_command(args)


if __name__ == '__main__':
    main()
