from datetime import date
from collections import defaultdict, Counter
import numpy as np

# Needs vs Wants category classifications for 50/30/20 rule
NEEDS_CATEGORIES = {'Rent', 'Groceries', 'Utilities', 'Healthcare', 'Education'}
WANTS_CATEGORIES = {'Shopping', 'Entertainment', 'Food', 'Travel', 'Other'}

class ExpenseRecommendationEngine:
    """
    Intelligent personal finance recommendation engine evaluating
    budget allocation ratios (50/30/20), discretionary elasticity,
    and actionable rupee-saving opportunities.
    """

    def __init__(self, transactions):
        self.all_transactions = transactions
        self.expenses = [t for t in transactions if t.transaction_type == 'Expense']
        self.incomes = [t for t in transactions if t.transaction_type == 'Income']

    def analyze_spending_habits(self):
        today = date.today()
        current_m = today.month
        current_y = today.year

        prev_m = current_m - 1
        prev_y = current_y
        if prev_m == 0:
            prev_m = 12
            prev_y -= 1

        curr_txs = [t for t in self.expenses if t.transaction_date.month == current_m and t.transaction_date.year == current_y]
        prev_txs = [t for t in self.expenses if t.transaction_date.month == prev_m and t.transaction_date.year == prev_y]

        curr_income = sum(t.amount for t in self.incomes if t.transaction_date.month == current_m and t.transaction_date.year == current_y)
        curr_expense = sum(t.amount for t in curr_txs)
        prev_expense = sum(t.amount for t in prev_txs)

        cat_curr = defaultdict(float)
        for t in curr_txs:
            cat_curr[t.category] += t.amount

        cat_prev = defaultdict(float)
        for t in prev_txs:
            cat_prev[t.category] += t.amount

        highest_cat = None
        lowest_cat = None
        if cat_curr:
            sorted_cats = sorted(cat_curr.items(), key=lambda x: x[1], reverse=True)
            highest_cat = sorted_cats[0]
            lowest_cat = sorted_cats[-1]

        total_expense_all = sum(t.amount for t in self.expenses)
        if self.expenses:
            first_date = min(t.transaction_date for t in self.expenses)
            days_span = max(1, (today - first_date).days + 1)
            avg_daily = total_expense_all / days_span
        else:
            avg_daily = 0.0

        months_set = {(t.transaction_date.year, t.transaction_date.month) for t in self.expenses}
        avg_monthly = total_expense_all / max(1, len(months_set))

        savings_amount = curr_income - curr_expense
        savings_pct = (savings_amount / curr_income * 100.0) if curr_income > 0 else 0.0

        mom_change_pct = None
        if prev_expense > 0:
            mom_change_pct = round(((curr_expense - prev_expense) / prev_expense) * 100.0, 1)

        # 50/30/20 Budget Breakdown for current month
        needs_total = sum(cat_curr[c] for c in NEEDS_CATEGORIES if c in cat_curr)
        wants_total = sum(cat_curr[c] for c in WANTS_CATEGORIES if c in cat_curr)
        needs_pct = round((needs_total / curr_income * 100.0), 1) if curr_income > 0 else 0.0
        wants_pct = round((wants_total / curr_income * 100.0), 1) if curr_income > 0 else 0.0

        # Repeated expenses
        desc_counts = Counter(t.description.strip().title() for t in self.expenses)
        repeated_expenses = [
            {'description': desc, 'count': cnt}
            for desc, cnt in desc_counts.most_common(4) if cnt > 1
        ]

        return {
            'highest_category': {'name': highest_cat[0], 'amount': highest_cat[1]} if highest_cat else None,
            'lowest_category': {'name': lowest_cat[0], 'amount': lowest_cat[1]} if lowest_cat else None,
            'avg_daily': round(avg_daily, 2),
            'avg_monthly': round(avg_monthly, 2),
            'current_month_expense': curr_expense,
            'prev_month_expense': prev_expense,
            'mom_change_pct': mom_change_pct,
            'savings_pct': round(savings_pct, 1),
            'needs_pct': needs_pct,
            'wants_pct': wants_pct,
            'category_trends': {cat: {'curr': amt, 'prev': cat_prev.get(cat, 0.0)} for cat, amt in cat_curr.items()},
            'repeated_expenses': repeated_expenses
        }

    def generate_recommendations(self):
        habits = self.analyze_spending_habits()
        recommendations = []

        curr_expense = habits['current_month_expense']
        trends = habits['category_trends']
        savings_pct = habits['savings_pct']
        mom_change = habits['mom_change_pct']
        wants_pct = habits['wants_pct']

        # 1. Check 50/30/20 Discretionary "Wants" Threshold (Target: <= 30%)
        if wants_pct > 35.0:
            excess_pct = round(wants_pct - 30.0, 1)
            recommendations.append({
                'type': 'Budget Optimization',
                'title': 'High Discretionary Spending (50/30/20 Rule)',
                'message': f"Discretionary spending (Shopping, Dining, Entertainment) accounts for {wants_pct}% of your income (ideal target: ≤ 30%). Reducing lifestyle spending by {excess_pct}% will build a substantial safety buffer.",
                'icon': 'bi-pie-chart',
                'impact': 'High'
            })

        # 2. Check Month-over-Month Spike
        if mom_change is not None and mom_change > 15.0:
            recommendations.append({
                'type': 'Warning',
                'title': 'Overall Spending Acceleration',
                'message': f"You have spent {mom_change}% more this month compared to the previous month. Review recent large transactions to avoid dipping into personal savings.",
                'icon': 'bi-graph-up-arrow',
                'impact': 'High'
            })

        # 3. Check Specific Discretionary Category Surges
        for cat, data in trends.items():
            curr = data['curr']
            prev = data['prev']
            if prev > 0 and curr > prev * 1.25 and curr >= 1500.0:
                pct_increase = round(((curr - prev) / prev) * 100.0, 1)
                savings_target = round((curr - prev) * 0.40, 0)
                recommendations.append({
                    'type': 'Category Optimization',
                    'title': f'{cat} Expense Escalation',
                    'message': f"Your {cat.lower()} expenses rose by {pct_increase}% this month (₹{curr:,.2f} vs ₹{prev:,.2f}). Trimming discretionary items in {cat} could recover approximately ₹{savings_target:,.0f} next month.",
                    'icon': 'bi-tag-fill',
                    'impact': 'Medium'
                })

        # 4. Heavy Concentration in Single Category
        if habits['highest_category'] and curr_expense > 0:
            top_cat = habits['highest_category']
            top_pct = (top_cat['amount'] / curr_expense) * 100.0
            if top_pct >= 35.0 and top_cat['name'] not in ['Rent']:
                recommendations.append({
                    'type': 'Portfolio Balance',
                    'title': f'Heavy Allocation in {top_cat["name"]}',
                    'message': f"{top_cat['name']} dominates {top_pct:.1f}% (₹{top_cat['amount']:,.2f}) of your monthly outflows. Setting an active category budget cap will prevent financial leakage.",
                    'icon': 'bi-wallet-fill',
                    'impact': 'Medium'
                })

        # 5. Savings Rate Assessment
        if savings_pct >= 25.0:
            recommendations.append({
                'type': 'Positive Reinforcement',
                'title': 'Excellent Savings Rate',
                'message': f"Great financial discipline! You are saving {savings_pct}% of your monthly income. Consider automating transfers to high-yield savings or recurring deposits.",
                'icon': 'bi-check2-circle',
                'impact': 'Positive'
            })
        elif savings_pct < 10.0 and savings_pct >= 0:
            recommendations.append({
                'type': 'Budget Alert',
                'title': 'Low Savings Margin',
                'message': f"Your net savings rate is currently {savings_pct}%. Financial planners recommend maintaining at least a 20% savings cushion for emergencies.",
                'icon': 'bi-shield-exclamation',
                'impact': 'High'
            })

        # Fallback
        if not recommendations:
            recommendations.append({
                'type': 'General Advice',
                'title': 'Maintain Consistent Logging',
                'message': "Keep recording daily transactions to allow the machine learning models to detect subtle spending patterns and optimize your budget limits.",
                'icon': 'bi-lightbulb',
                'impact': 'Informational'
            })

        return recommendations
