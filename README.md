# 🔍 PlainSight

**Classical Cryptanalysis Toolkit**

A Python-based cryptanalysis suite that implements and defeats classical encryption schemes using frequency analysis, probabilistic scoring, and automated plaintext recovery.

---

## 🎯 Features

- **Cipher Implementations**
  - Caesar Cipher (shift cipher)
  - Vigenère Cipher (polyalphabetic substitution)
  - Simple Substitution Cipher (monoalphabetic)

- **Cryptanalytic Attacks**
  - Brute-force Caesar cracking
  - Kasiski examination + frequency analysis for Vigenère
  - Hill-climbing attack for substitution ciphers

- **Analysis Tools**
  - Letter frequency analysis
  - N-gram analysis (bigrams, trigrams)
  - English plaintext scoring
  - Statistical distance metrics (chi-squared)

- **Visualizations**
  - Frequency distribution bar charts
  - Comparison plots (ciphertext vs. English)

---

## 📁 Project Structure

```
plainsight/
├── main.py                  # CLI entry point
├── ciphers/                 # Encryption/decryption implementations
│   ├── caesar.py
│   ├── vigenere.py
│   └── substitution.py
├── analysis/                # Frequency & scoring tools
│   ├── frequency.py
│   ├── scoring.py
│   └── ngrams.py
├── attacks/                 # Automated cracking algorithms
│   ├── caesar_crack.py
│   ├── vigenere_crack.py
│   └── substitution_crack.py
├── visualizations/          # Matplotlib plotting
│   └── freq_plot.py
├── data/                    # Reference data & samples
│   ├── english_freq.json
│   └── sample_texts/
└── tests/                   # Unit tests
```

---

## 🚀 Quick Start

### Installation

```bash
git clone https://github.com/yourusername/plainsight.git
cd plainsight
pip install -r requirements.txt
```

### Usage

```bash
# Encrypt with Caesar cipher
python main.py encrypt caesar "HELLO WORLD" --key 3

# Crack a Caesar cipher
python main.py crack caesar "KHOOR ZRUOG"

# Analyze frequency distribution
python main.py analyze "your ciphertext here"

# Full Vigenère attack
python main.py crack vigenere "LXFOPVEFRNHR"
```

---

## 📊 How It Works

### Frequency Analysis
English text has predictable letter frequencies (E ≈ 12.7%, T ≈ 9.1%, etc.). By comparing ciphertext frequencies against expected English distributions, we can:
- Identify shift amounts in Caesar ciphers
- Detect key lengths in Vigenère ciphers
- Score candidate decryptions

### Scoring Heuristics
PlainSight uses multiple scoring methods:
- **Chi-squared test**: Statistical fit to English frequencies
- **Quadgram scoring**: Log-probability of 4-letter sequences
- **Dictionary hits**: Percentage of recognized English words

### Attack Strategies
| Cipher | Attack Method |
|--------|---------------|
| Caesar | Brute-force all 26 shifts, score each |
| Vigenère | Kasiski examination → frequency analysis per column |
| Substitution | Hill-climbing with random swaps |

---

## 🧪 Running Tests

```bash
pytest tests/ -v
```

---

## 📈 Example Output

```
$ python main.py crack caesar "WKH TXLFN EURZQ IRA MXPSV RYHU WKH ODCB GRJ"

[*] Analyzing ciphertext...
[*] Testing all 26 shifts...

Top 3 candidates:
  Shift 3  | Score: 0.0241 | THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG
  Shift 14 | Score: 0.1872 | IWT FJXRZ QGDLC UDM YJBEH DKTG IWT APUN SDV
  Shift 7  | Score: 0.2103 | MAX JNBVD YKHPI YHQ CNJIL HOXK MAX ETSR WHZ

[+] Most likely plaintext (shift=3):
    THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG
```

---

## 🛠️ Tech Stack

- **Python 3.8+**
- **NumPy** - Numerical computations
- **Matplotlib** - Frequency visualizations
- **pytest** - Testing framework

---

## 📚 Skills Demonstrated

- Algorithm design & implementation
- Probability & statistics
- Pattern recognition
- Modular software architecture
- Test-driven development

---

## 📄 License

MIT License - feel free to use for learning and portfolio purposes.

---

## 🤝 Contributing

Pull requests welcome! Areas for expansion:
- Playfair cipher
- Affine cipher
- Automated key length detection improvements
- Web interface (Flask/Streamlit)
