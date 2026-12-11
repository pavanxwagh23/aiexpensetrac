from datetime import date, datetime, timedelta
from calendar import monthrange
from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from sqlalchemy import func
from models.database import db, Transaction, Budget, AIInsight

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
@login_required
def index():
    today = date.today()
    current_month = today.month
    current_year = today.year

    # 1. Total Income & Total Expenses (All-time for current user)
    all_transactions = Transaction.query.filter_by(user_id=current_user.id).all()
    total_income = sum(t.amount for t in all_transactions if t.transaction_type == 'Income')
    total_expenses = sum(t.amount for t in all_transactions if t.transaction_type == 'Expense')
    available_balance = total_income - total_expenses

    # 2. Monthly Summary (Current Month)
    month_transactions = [
        t for t in all_transactions
        if t.transaction_date.month == current_month and t.transaction_date.year == current_year
    ]
    monthly_income = sum(t.amount for t in month_transactions if t.transaction_type == 'Income')
    monthly_expenses = sum(t.amount for t in month_transactions if t.transaction_type == 'Expense')
    monthly_savings = monthly_income - monthly_expenses
    savings_rate = (monthly_savings / monthly_income * 100.0) if monthly_income > 0 else 0.0

    # 3. Recent Transactions (Latest 6)
    recent_transactions = Transaction.query.filter_by(user_id=current_user.id)\
        .order_by(Transaction.transaction_date.desc(), Transaction.id.desc())\
        .limit(6).all()

    # 4. Top Spending Categories (Current Month)
    category_totals = {}
    for t in month_transactions:
        if t.transaction_type == 'Expense':
            category_totals[t.category] = category_totals.get(t.category, 0.0) + t.amount

    sorted_categories = sorted(category_totals.items(), key=lambda x: x[1], reverse=True)
    top_categories = []
    for cat, amt in sorted_categories[:5]:
        pct = (amt / monthly_expenses * 100.0) if monthly_expenses > 0 else 0.0
        top_categories.append({
            'category': cat,
            'amount': amt,
            'percentage': round(pct, 1)
        })

    # 5. Monthly Budget Status & Warnings
    active_budgets = Budget.query.filter_by(
        user_id=current_user.id,
        month=current_month,
        year=current_year
    ).all()

    budget_alerts = []
    for b in active_budgets:
        if b.category == 'Overall':
            spent = monthly_expenses
        else:
            spent = category_totals.get(b.category, 0.0)

        utilization = (spent / b.budget_amount * 100.0) if b.budget_amount > 0 else 0.0
        if utilization > 100.0:
            budget_alerts.append({
                'category': b.category,
                'type': 'danger',
                'message': f"Budget exceeded for {b.category}! Spent ₹{spent:,.2f} of ₹{b.budget_amount:,.2f} ({utilization:.1f}%)"
            })
        elif utilization >= 80.0:
            budget_alerts.append({
                'category': b.category,
                'type': 'warning',
                'message': f"Approaching limit for {b.category}: {utilization:.1f}% used (Spent ₹{spent:,.2f} of ₹{b.budget_amount:,.2f})"
            })

    # 6. Monthly Spending Trends (Last 6 months)
    trends = []
    for i in range(5, -1, -1):
        # Calculate target month and year
        target_month = current_month - i
        target_year = current_year
        while target_month <= 0:
            target_month += 12
            target_year -= 1

        m_name = date(target_year, target_month, 1).strftime('%b %Y')
        m_txs = [
            t for t in all_transactions
            if t.transaction_date.month == target_month and t.transaction_date.year == target_year
        ]
        inc = sum(t.amount for t in m_txs if t.transaction_type == 'Income')
        exp = sum(t.amount for t in m_txs if t.transaction_type == 'Expense')
        trends.append({
            'month_label': m_name,
            'income': round(inc, 2),
            'expense': round(exp, 2)
        })

    # 7. Recent AI Insights
    recent_insights = AIInsight.query.filter_by(user_id=current_user.id)\
        .order_by(AIInsight.created_at.desc()).limit(3).all()

    return render_template(
        'dashboard.html',
        total_income=total_income,
        total_expenses=total_expenses,
        available_balance=available_balance,
        monthly_income=monthly_income,
        monthly_expenses=monthly_expenses,
        monthly_savings=monthly_savings,
        savings_rate=round(savings_rate, 1),
        recent_transactions=recent_transactions,
        top_categories=top_categories,
        budget_alerts=budget_alerts,
        trends=trends,
        recent_insights=recent_insights,
        current_month_name=today.strftime('%B %Y'),
        title='Financial Dashboard'
    )


@dashboard_bp.route('/api/dashboard/chart-data')
@login_required
def chart_data():
    today = date.today()
    current_month = today.month
    current_year = today.year

    all_txs = Transaction.query.filter_by(user_id=current_user.id).all()

    # Category Breakdown for current month expenses
    cat_map = {}
    for t in all_txs:
        if t.transaction_type == 'Expense' and t.transaction_date.month == current_month and t.transaction_date.year == current_year:
            cat_map[t.category] = cat_map.get(t.category, 0.0) + t.amount

    # Last 6 months trend
    months = []
    income_series = []
    expense_series = []
    for i in range(5, -1, -1):
        m = current_month - i
        y = current_year
        while m <= 0:
            m += 12
            y -= 1
        label = date(y, m, 1).strftime('%b %y')
        m_txs = [t for t in all_txs if t.transaction_date.month == m and t.transaction_date.year == y]
        months.append(label)
        income_series.append(round(sum(t.amount for t in m_txs if t.transaction_type == 'Income'), 2))
        expense_series.append(round(sum(t.amount for t in m_txs if t.transaction_type == 'Expense'), 2))

    return jsonify({
        'categories': {
            'labels': list(cat_map.keys()),
            'data': [round(v, 2) for v in cat_map.values()]
        },
        'trends': {
            'labels': months,
            'income': income_series,
            'expenses': expense_series
        }
    })
