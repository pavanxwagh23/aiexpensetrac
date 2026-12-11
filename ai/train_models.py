import os
import sys

# Ensure root workspace directory is in python path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from ai.categorizer import ExpenseCategorizer

def main():
    print("=== Training AI Categorization Model ===")
    categorizer = ExpenseCategorizer()
    categorizer.train()

    test_phrases = [
        "Purchased groceries from supermarket",
        "Uber cab payment to downtown",
        "Monthly electricity bill payment",
        "Ordered cheese pizza on Swiggy",
        "Bought new Nike running shoes",
        "Apollo pharmacy medicines and cough syrup",
        "Coursera data science certification fee",
        "PVR movie tickets and popcorn",
        "Flight ticket booking on MakeMyTrip"
    ]

    print("\n--- Model Prediction Verification ---")
    for phrase in test_phrases:
        cat, conf = categorizer.predict(phrase)
        print(f"Input: '{phrase}' => Predicted: {cat} (Confidence: {conf*100:.1f}%)")

if __name__ == '__main__':
    main()
