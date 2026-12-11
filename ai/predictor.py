from datetime import date
from collections import defaultdict
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge

class ExpensePredictor:
    """
    Advanced forecasting engine combining historical moving averages,
    trend momentum, and blended non-linear regression with confidence intervals.
    """

    MIN_MONTHS_REQUIRED = 2

    def __init__(self, transactions):
        self.transactions = [t for t in transactions if t.transaction_type == 'Expense']

    def get_monthly_aggregates(self):
        month_map = defaultdict(lambda: {'total': 0.0, 'categories': defaultdict(float)})

        for t in self.transactions:
            key = (t.transaction_date.year, t.transaction_date.month)
            month_map[key]['total'] += t.amount
            month_map[key]['categories'][t.category] += t.amount

        sorted_keys = sorted(month_map.keys())
        result = []
        for y, m in sorted_keys:
            result.append({
                'year': y,
                'month': m,
                'label': date(y, m, 1).strftime('%b %Y'),
                'total': round(month_map[(y, m)]['total'], 2),
                'categories': dict(month_map[(y, m)]['categories'])
            })
        return result

    def predict_next_month(self):
        history = self.get_monthly_aggregates()
        today = date.today()

        next_m = today.month + 1
        next_y = today.year
        if next_m > 12:
            next_m = 1
            next_y += 1
        next_label = date(next_y, next_m, 1).strftime('%B %Y')

        if len(history) < self.MIN_MONTHS_REQUIRED:
            return {
                'has_sufficient_data': False,
                'message': (
                    f"At least {self.MIN_MONTHS_REQUIRED} months of transaction records are needed "
                    f"for AI forecasting. You currently have {len(history)} month(s) recorded."
                ),
                'history_count': len(history),
                'predicted_total': None,
                'predicted_range': None,
                'category_predictions': [],
                'historical_series': history,
                'next_month_label': next_label
            }

        totals = [h['total'] for h in history]
        n = len(totals)

        # 1. Feature Engineering & Multi-Model Forecasting
        if n >= 3:
            # Build lag and trend features
            X_train = []
            y_train = []
            for i in range(1, n):
                lag1 = totals[i-1]
                X_train.append([i, lag1])
                y_train.append(totals[i])

            X_next = [[n, totals[-1]]]

            # Fit Random Forest
            rf = RandomForestRegressor(n_estimators=150, max_depth=3, random_state=42)
            rf.fit(X_train, y_train)
            pred_rf = float(rf.predict(X_next)[0])

            # Fit Regularized Ridge Trend
            ridge = Ridge(alpha=1.0)
            ridge.fit(X_train, y_train)
            pred_ridge = float(ridge.predict(X_next)[0])

            # Ensemble Blend: 60% RF, 40% Ridge
            pred_total = (0.60 * pred_rf) + (0.40 * pred_ridge)
        else:
            # Dynamic momentum weighted average for 2 historical periods
            w = np.array([0.35, 0.65])
            pred_base = float(np.sum(np.array(totals) * w))
            diff = totals[1] - totals[0]
            # Moderate damping factor to avoid over-amplifying short volatility
            pred_total = max(500.0, pred_base + (0.25 * diff))

        # Standard deviation estimation for 80% prediction interval
        std_est = float(np.std(totals)) if len(totals) > 1 else (pred_total * 0.12)
        std_est = max(std_est, pred_total * 0.08)

        lower_bound = max(100.0, round(pred_total - 1.28 * std_est, 2))
        upper_bound = round(pred_total + 1.28 * std_est, 2)
        pred_total = round(max(100.0, pred_total), 2)

        # 2. Category Allocations via Exponential Smoothing on Historical Proportions
        category_weights = defaultdict(list)
        for idx, h in enumerate(history):
            m_total = h['total']
            recency_weight = 1.0 + (idx * 0.3) # Give higher weight to recent months
            if m_total > 0:
                for cat, amt in h['categories'].items():
                    category_weights[cat].append((amt / m_total, recency_weight))

        category_predictions = []
        for cat, weighted_ratios in category_weights.items():
            ratios = [r[0] for r in weighted_ratios]
            w = [r[1] for r in weighted_ratios]
            avg_ratio = float(np.average(ratios, weights=w))
            predicted_cat_amount = round(pred_total * avg_ratio, 2)
            if predicted_cat_amount > 0:
                category_predictions.append({
                    'category': cat,
                    'predicted_amount': predicted_cat_amount,
                    'percentage': round(avg_ratio * 100, 1)
                })

        category_predictions.sort(key=lambda x: x['predicted_amount'], reverse=True)

        return {
            'has_sufficient_data': True,
            'message': 'Ensemble regression (Random Forest + Ridge) with 80% confidence interval.',
            'history_count': len(history),
            'predicted_total': pred_total,
            'predicted_range': {
                'lower': lower_bound,
                'upper': upper_bound
            },
            'category_predictions': category_predictions,
            'historical_series': history,
            'next_month_label': next_label
        }
