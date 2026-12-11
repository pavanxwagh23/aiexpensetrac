from datetime import date
from collections import defaultdict
import numpy as np
from sklearn.ensemble import IsolationForest

class ExpenseAnomalyDetector:
    """
    Advanced multi-feature anomaly detection engine using category-normalized
    Median Absolute Deviation (MAD) combined with Isolation Forest tree ensembles.
    """

    def __init__(self, transactions):
        self.transactions = [t for t in transactions if t.transaction_type == 'Expense']

    def detect_anomalies(self):
        """
        Detects statistical spending anomalies by evaluating category-relative deviation,
        historical medians, and tree isolation path lengths.
        """
        if len(self.transactions) < 5:
            return []

        # 1. Compute Category Baselines using robust statistics (Median & MAD)
        cat_amounts = defaultdict(list)
        for t in self.transactions:
            cat_amounts[t.category].append(float(t.amount))

        cat_stats = {}
        for cat, amounts in cat_amounts.items():
            arr = np.array(amounts)
            med = float(np.median(arr))
            # Median Absolute Deviation (MAD) is robust against existing outliers
            mad = float(np.median(np.abs(arr - med)))
            if mad == 0.0:
                mad = float(np.std(arr)) if len(arr) > 1 else max(100.0, med * 0.2)

            cat_stats[cat] = {
                'median': med,
                'mean': float(np.mean(arr)),
                'mad': max(50.0, mad),
                'count': len(arr),
                'max': float(np.max(arr))
            }

        # 2. Build Multi-Feature Space for Isolation Forest
        # Features: [Amount, Category_Ratio, Robust_Z_Score]
        feature_matrix = []
        for t in self.transactions:
            stat = cat_stats[t.category]
            ratio = t.amount / max(1.0, stat['median'])
            robust_z = (t.amount - stat['median']) / stat['mad']
            feature_matrix.append([t.amount, ratio, robust_z])

        X = np.array(feature_matrix)

        # 3. Fit Isolation Forest on Normalized Features
        iso = IsolationForest(
            n_estimators=150,
            contamination=0.08,
            max_samples='auto',
            random_state=42
        )
        preds = iso.fit_predict(X)
        decision_scores = iso.decision_function(X) # lower = more abnormal

        flagged = []
        for i, t in enumerate(self.transactions):
            stat = cat_stats[t.category]
            med = stat['median']
            mean = stat['mean']
            ratio = t.amount / max(1.0, med)
            robust_z = (t.amount - med) / stat['mad']
            is_tree_outlier = (preds[i] == -1)

            # Heuristic thresholds:
            # Trigger if:
            # 1. Isolation Forest flags as outlier AND ratio >= 2.0x of median
            # OR 2. Extreme Z-score >= 3.5 above median with >= 2 previous category transactions
            is_anomaly = (is_tree_outlier and ratio >= 2.0) or (robust_z >= 3.5 and stat['count'] >= 2)

            if is_anomaly and t.amount > 500.0:
                # Calculate anomaly severity score (0 to 100)
                # Derived from ratio and decision score
                raw_score = (ratio * 15.0) + (robust_z * 8.0) - (decision_scores[i] * 50.0)
                severity_score = int(min(99, max(45, raw_score)))

                multiplier = round(t.amount / mean, 1) if mean > 0 else 1.0
                flagged.append({
                    'transaction_id': t.id,
                    'description': t.description,
                    'category': t.category,
                    'amount': t.amount,
                    'transaction_date': t.transaction_date,
                    'category_average': round(mean, 2),
                    'category_median': round(med, 2),
                    'multiplier': multiplier,
                    'severity_score': severity_score,
                    'severity': 'high' if severity_score >= 75 else 'moderate',
                    'reason': f"Expense of ₹{t.amount:,.2f} is {multiplier}x higher than your usual {t.category} average of ₹{mean:,.2f}."
                })

        # Sort by anomaly severity descending
        flagged.sort(key=lambda x: (x['severity_score'], x['transaction_date']), reverse=True)
        return flagged
