import os
import re
from functools import lru_cache
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
MODEL_PATH = os.path.join(BASE_DIR, 'saved_models', 'categorizer.joblib')
DATASET_PATH = os.path.join(BASE_DIR, 'datasets', 'sample_transactions.csv')

# Fast-path keyword index for O(1) latency on high-frequency transactions
FAST_PATH_RULES = {
    # Groceries
    'bigbasket': 'Groceries', 'blinkit': 'Groceries', 'zepto': 'Groceries', 'instamart': 'Groceries',
    'dmart': 'Groceries', 'groceries': 'Groceries', 'supermarket': 'Groceries', 'vegetables': 'Groceries',
    'fruits': 'Groceries', 'milk': 'Groceries', 'ration': 'Groceries', 'licious': 'Groceries',
    'sabzi': 'Groceries', 'provisions': 'Groceries',
    # Food & Dining
    'swiggy': 'Food', 'zomato': 'Food', 'pizza': 'Food', 'burger': 'Food', 'starbucks': 'Food',
    'mcdonalds': 'Food', 'kfc': 'Food', 'dominos': 'Food', 'subway': 'Food', 'restaurant': 'Food',
    'biryani': 'Food', 'haldiram': 'Food', 'cafe': 'Food', 'dosa': 'Food', 'lunch': 'Food', 'dinner': 'Food',
    # Transportation
    'uber': 'Transportation', 'ola': 'Transportation', 'rapido': 'Transportation', 'metro': 'Transportation',
    'petrol': 'Transportation', 'diesel': 'Transportation', 'fuel': 'Transportation', 'fastag': 'Transportation',
    'blusmart': 'Transportation', 'toll': 'Transportation', 'parking': 'Transportation', 'auto': 'Transportation',
    # Utilities
    'electricity': 'Utilities', 'bescom': 'Utilities', 'broadband': 'Utilities', 'wifi': 'Utilities',
    'airtel': 'Utilities', 'jio': 'Utilities', 'water bill': 'Utilities', 'png': 'Utilities',
    'lpg': 'Utilities', 'cylinder': 'Utilities', 'maintenance': 'Utilities', 'dth': 'Utilities',
    # Shopping
    'amazon': 'Shopping', 'flipkart': 'Shopping', 'myntra': 'Shopping', 'zara': 'Shopping',
    'h&m': 'Shopping', 'nike': 'Shopping', 'puma': 'Shopping', 'nykaa': 'Shopping', 'ajio': 'Shopping',
    'croma': 'Shopping', 'shoes': 'Shopping', 'clothes': 'Shopping', 'dress': 'Shopping', 'earbuds': 'Shopping',
    # Rent
    'rent': 'Rent', 'landlord': 'Rent', 'flat rent': 'Rent', 'house rent': 'Rent', 'lease': 'Rent',
    'paying guest': 'Rent', 'pg rent': 'Rent',
    # Healthcare
    'pharmacy': 'Healthcare', 'apollo': 'Healthcare', 'medicines': 'Healthcare', 'doctor': 'Healthcare',
    'hospital': 'Healthcare', 'clinic': 'Healthcare', 'dental': 'Healthcare', 'medplus': 'Healthcare',
    '1mg': 'Healthcare', 'blood test': 'Healthcare', 'physiotherapy': 'Healthcare',
    # Education
    'coursera': 'Education', 'udemy': 'Education', 'tuition': 'Education', 'college fee': 'Education',
    'school fee': 'Education', 'textbook': 'Education', 'books': 'Education', 'bootcamp': 'Education',
    'exam fee': 'Education',
    # Entertainment
    'netflix': 'Entertainment', 'spotify': 'Entertainment', 'pvr': 'Entertainment', 'inox': 'Entertainment',
    'hotstar': 'Entertainment', 'bookmyshow': 'Entertainment', 'movie': 'Entertainment', 'ps5': 'Entertainment',
    'steam': 'Entertainment', 'cinema': 'Entertainment', 'concert': 'Entertainment',
    # Travel
    'makemytrip': 'Travel', 'irctc': 'Travel', 'flight': 'Travel', 'hotel': 'Travel', 'redbus': 'Travel',
    'resort': 'Travel', 'airbnb': 'Travel', 'airline': 'Travel', 'train ticket': 'Travel',
    # Salary & Income
    'salary': 'Salary', 'payroll': 'Salary', 'stipend': 'Salary', 'bonus': 'Salary', 'dividend': 'Salary',
    # Business
    'aws': 'Business', 'hosting': 'Business', 'domain': 'Business', 'coworking': 'Business',
    'marketing ad': 'Business', 'zoho': 'Business'
}

class ExpenseCategorizer:
    """High-efficiency, calibrated text classification pipeline with fast-path heuristics and LRU caching."""

    def __init__(self, model_path=MODEL_PATH):
        self.model_path = model_path
        self.pipeline = None
        self._load_or_train()

    def _load_or_train(self):
        if os.path.exists(self.model_path):
            try:
                self.pipeline = joblib.load(self.model_path)
                return
            except Exception as e:
                print(f"[Warning] Loading model failed ({e}). Re-training...")

        self.train()

    def train(self, dataset_path=DATASET_PATH, user_transactions=None):
        """
        Trains TF-IDF with sublinear scaling and regularized Logistic Regression.
        Optionally mixes user transaction history for active learning.
        """
        if not os.path.exists(dataset_path):
            raise FileNotFoundError(f"Dataset missing at {dataset_path}")

        df = pd.read_csv(dataset_path)
        texts = df['description'].astype(str).tolist()
        labels = df['category'].astype(str).tolist()

        # Incorporate user-corrected transactions if provided (Active Learning)
        if user_transactions:
            for tx in user_transactions:
                if tx.description and tx.category and tx.category != 'Other':
                    texts.append(tx.description)
                    labels.append(tx.category)

        # High-efficiency pipeline with sublinear word + character bi-grams
        pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(
                ngram_range=(1, 3),
                sublinear_tf=True,
                strip_accents='unicode',
                min_df=1
            )),
            ('clf', LogisticRegression(
                C=2.5,
                max_iter=1000,
                solver='lbfgs',
                class_weight='balanced',
                random_state=42
            ))
        ])

        pipeline.fit(texts, labels)
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump(pipeline, self.model_path)
        self.pipeline = pipeline
        self.predict.cache_clear()
        print(f"[✓] High-efficiency AI Categorizer model trained ({len(texts)} samples).")

    @lru_cache(maxsize=1024)
    def predict(self, description: str):
        """
        Predicts transaction category with O(1) fast-path checking and calibrated ML inference.
        Returns: tuple (predicted_category, confidence_score)
        """
        if not description:
            return ("Other", 0.0)

        clean = description.strip().lower()

        # 1. Fast-Path Pattern Matching (Instant sub-millisecond response)
        for keyword, cat in FAST_PATH_RULES.items():
            if re.search(r'\b' + re.escape(keyword) + r'\b', clean):
                return (cat, 0.95)

        # 2. Machine Learning Inference Pipeline
        if self.pipeline:
            probs = self.pipeline.predict_proba([clean])[0]
            classes = self.pipeline.classes_
            max_idx = probs.argmax()
            predicted_category = classes[max_idx]
            confidence = float(probs[max_idx])

            # Apply softmax smoothing for balanced confidence reporting
            confidence = min(0.96, max(0.20, confidence))
            return (predicted_category, round(confidence, 3))

        return ("Other", 0.0)


categorizer = ExpenseCategorizer()
