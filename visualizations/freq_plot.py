"""Frequency visualization tools using Matplotlib."""
import matplotlib.pyplot as plt
import numpy as np
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from analysis.frequency import FrequencyAnalyzer

class FrequencyPlotter:
    """
    Create frequency distribution visualizations.
    
    Example:
        >>> plotter = FrequencyPlotter()
        >>> plotter.plot_frequency("HELLO WORLD")
        >>> plotter.compare_to_english("KHOOR ZRUOG")
    """
    
    def __init__(self):
        """Initialize plotter with frequency analyzer."""
        self.analyzer = FrequencyAnalyzer()
        self.letters = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
    
    def plot_frequency(self, text: str, title: str = "Letter Frequency Distribution",
                       save_path: str = None, show: bool = True):
        """
        Plot letter frequency distribution for given text.
        
        Args:
            text: Text to analyze
            title: Plot title
            save_path: Optional path to save figure
            show: Whether to display plot
        """
        freq = self.analyzer.analyze(text)
        values = [freq[letter] * 100 for letter in self.letters]
        
        fig, ax = plt.subplots(figsize=(12, 5))
        
        bars = ax.bar(self.letters, values, color='steelblue', edgecolor='black')
        
        ax.set_xlabel('Letter', fontsize=12)
        ax.set_ylabel('Frequency (%)', fontsize=12)
        ax.set_title(title, fontsize=14)
        ax.set_ylim(0, max(values) * 1.1 if values else 15)
        
        # Add value labels on bars
        for bar, val in zip(bars, values):
            if val > 0:
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                       f'{val:.1f}', ha='center', va='bottom', fontsize=8)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
        
        if show:
            plt.show()
        
        return fig, ax
    
    def compare_to_english(self, text: str, title: str = "Frequency Comparison",
                           save_path: str = None, show: bool = True):
        """
        Plot text frequency compared to standard English.
        
        Shows side-by-side bars for text vs English frequencies.
        """
        freq = self.analyzer.analyze(text)
        text_values = [freq[letter] * 100 for letter in self.letters]
        english_values = [self.analyzer.english_freq[letter] * 100 
                         for letter in self.letters]
        
        fig, ax = plt.subplots(figsize=(14, 6))
        
        x = np.arange(len(self.letters))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, text_values, width, label='Ciphertext',
                       color='coral', edgecolor='black')
        bars2 = ax.bar(x + width/2, english_values, width, label='English',
                       color='steelblue', edgecolor='black', alpha=0.7)
        
        ax.set_xlabel('Letter', fontsize=12)
        ax.set_ylabel('Frequency (%)', fontsize=12)
        ax.set_title(title, fontsize=14)
        ax.set_xticks(x)
        ax.set_xticklabels(self.letters)
        ax.legend()
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
        
        if show:
            plt.show()
        
        return fig, ax
    
    def plot_ic_by_keylength(self, ciphertext: str, max_length: int = 20,
                             save_path: str = None, show: bool = True):
        """
        Plot Index of Coincidence for different key lengths.
        
        Useful for Vigenère key length detection.
        """
        clean = ''.join(c.upper() for c in ciphertext if c.isalpha())
        
        key_lengths = list(range(1, max_length + 1))
        ic_values = []
        
        for kl in key_lengths:
            columns = [clean[i::kl] for i in range(kl)]
            avg_ic = sum(self.analyzer.index_of_coincidence(col) 
                        for col in columns) / kl
            ic_values.append(avg_ic)
        
        fig, ax = plt.subplots(figsize=(10, 5))
        
        ax.plot(key_lengths, ic_values, 'o-', color='steelblue', markersize=8)
        ax.axhline(y=0.067, color='green', linestyle='--', label='English IC (0.067)')
        ax.axhline(y=0.038, color='red', linestyle='--', label='Random IC (0.038)')
        
        ax.set_xlabel('Key Length', fontsize=12)
        ax.set_ylabel('Average IC', fontsize=12)
        ax.set_title('Index of Coincidence by Key Length', fontsize=14)
        ax.legend()
        ax.set_xticks(key_lengths)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
        
        if show:
            plt.show()
        
        return fig, ax
    
    def plot_sorted_frequency(self, text: str, title: str = "Sorted Frequency Distribution",
                              save_path: str = None, show: bool = True):
        """
        Plot frequencies sorted by occurrence (most to least common).
        """
        freq = self.analyzer.analyze(text)
        sorted_freq = sorted(freq.items(), key=lambda x: -x[1])
        
        letters = [item[0] for item in sorted_freq]
        values = [item[1] * 100 for item in sorted_freq]
        
        fig, ax = plt.subplots(figsize=(12, 5))
        
        bars = ax.bar(letters, values, color='steelblue', edgecolor='black')
        
        ax.set_xlabel('Letter (sorted by frequency)', fontsize=12)
        ax.set_ylabel('Frequency (%)', fontsize=12)
        ax.set_title(title, fontsize=14)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
        
        if show:
            plt.show()
        
        return fig, ax


if __name__ == "__main__":
    plotter = FrequencyPlotter()
    
    # Example usage
    plaintext = "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG"
    ciphertext = "WKH TXLFN EURZQ IRA MXPSV RYHU WKH ODCB GRJ"
    
    print("Generating frequency plots...")
    print("Close each plot window to continue.\n")
    
    # Plot ciphertext frequency
    plotter.plot_frequency(ciphertext, title="Caesar Cipher Frequency")
    
    # Compare to English
    plotter.compare_to_english(ciphertext, title="Ciphertext vs English")
