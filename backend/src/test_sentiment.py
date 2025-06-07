# --- src/test_sentiment.py (Standalone Sentiment Engine Test Script) ---
import os
import sys

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.prediction_service import calculate_sentiment_metrics, VADER_ANALYZER, FINBERT_PIPELINE

def run_sentiment_tests():
    print("=== Starting Standalone Sentiment Analysis Tests ===")
    
    test_headlines = [
        "Reliance Industries announces strategic partnership with Google to expand 5G infrastructure in India.",
        "TCS reports disappointing quarterly earnings, missing analyst growth estimates by 4%.",
        "Infosys receives regulatory approval for acquisition, shares rise by 2% in early trade.",
        "Market volatility increases as global inflation concerns raise interest rate hike expectations."
    ]
    
    print("\nInitializing NLP analyzers...")
    print("VADER Lexicon Status: Loaded")
    print(f"FinBERT Model Pipeline: {FINBERT_PIPELINE.model.name_or_path}\n")

    for i, headline in enumerate(test_headlines, 1):
        print(f"\nTest #{i}: \"{headline}\"")
        # Run calculation
        metrics = calculate_sentiment_metrics(headline)
        
        # Calculate raw sub-scores for logging
        vader_scores = VADER_ANALYZER.polarity_scores(headline)
        finbert_output = FINBERT_PIPELINE(headline, truncation=True)[0]
        
        print(f"  - VADER Compound Polarity: {vader_scores['compound']:.4f}")
        print(f"  - FinBERT Output Category: {finbert_output['label']} (Conf: {finbert_output['score']:.4f})")
        print(f"  - Aggregated Score Vector: {metrics['finbert_score'] + metrics['vader_compound']:.4f}")

if __name__ == '__main__':
    run_sentiment_tests()
