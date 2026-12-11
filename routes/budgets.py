from datetime import date
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models.database import db, Budget, Transaction
from forms import BudgetForm

budgets_bp = Blueprint('budgets', __name__, url_prefix='/budgets')

@budgets_bp.route('/', methods=['GET', 'POST'])
@login_required
def manage_budgets():
    today = date.today()
    selected_month = request.args.get('month', today.month, type=int)
    selected_year = request.args.get('year', today.year, type=int)

    form = BudgetForm()
    if request.method == 'GET':
        form.month.data = str(selected_month)
        form.year.data = selected_year

    if form.validate_on_submit():
        category = form.category.data
        budget_amount = form.budget_amount.data
        month = int(form.month.data)
        year = form.year.data

        # Check if budget already exists for this user, category, month, and year
        existing_budget = Budget.query.filter_by(
            user_id=current_user.id,
            category=category,
            month=month,
            year=year
        ).first()

        if existing_budget:
            existing_budget.budget_amount = budget_amount
            flash(f'Budget for {category} ({month}/{year}) updated to ₹{budget_amount:,.2f}.', 'success')
        else:
            new_budget = Budget(
                user_id=current_user.id,
                category=category,
                budget_amount=budget_amount,
                month=month,
                year=year
            )
            db.session.add(new_budget)
            flash(f'Budget for {category} ({month}/{year}) set to ₹{budget_amount:,.2f}.', 'success')

        db.session.commit()
        return redirect(url_for('budgets.manage_budgets', month=month, year=year))

    # Fetch all budgets for the selected month and year
    budgets = Budget.query.filter_by(
        user_id=current_user.id,
        month=selected_month,
        year=selected_year
    ).all()

    # Calculate actual spending for each budget
    budget_cards = []
    overall_budget = None
    overall_spent = 0.0

    # Get all expenses for this user in selected month and year
    month_expenses = Transaction.query.filter(
        Transaction.user_id == current_user.id,
        Transaction.transaction_type == 'Expense',
        db.extract('month', Transaction.transaction_date) == selected_month,
        db.extract('year', Transaction.transaction_date) == selected_year
    ).all()

    overall_spent = sum(t.amount for t in month_expenses)

    for b in budgets:
        if b.category == 'Overall':
            overall_budget = b
            spent = overall_spent
        else:
            spent = sum(t.amount for t in month_expenses if t.category == b.category)

        remaining = max(0.0, b.budget_amount - spent)
        overspent = max(0.0, spent - b.budget_amount)
        utilization = (spent / b.budget_amount * 100.0) if b.budget_amount > 0 else 0.0

        if utilization > 100.0:
            status = 'danger'
            status_text = 'Exceeded'
        elif utilization >= 80.0:
            status = 'warning'
            status_text = 'Near Limit'
        else:
            status = 'success'
            status_text = 'On Track'

        budget_cards.append({
            'id': b.id,
            'category': b.category,
            'budget_amount': b.budget_amount,
            'spent': spent,
            'remaining': remaining,
            'overspent': overspent,
            'utilization': round(utilization, 1),
            'status': status,
            'status_text': status_text
        })

    month_name = date(2000, selected_month, 1).strftime('%B')

    return render_template(
        'budgets.html',
        form=form,
        budget_cards=budget_cards,
        overall_budget=overall_budget,
        overall_spent=overall_spent,
        selected_month=selected_month,
        selected_year=selected_year,
        month_name=month_name,
        title='Budget Management'
    )


@budgets_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete_budget(id):
    budget = Budget.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    cat = budget.category
    m = budget.month
    y = budget.year
    db.session.delete(budget)
    db.session.commit()
    flash(f'Budget for {cat} ({m}/{y}) has been deleted.', 'info')
    return redirect(url_for('budgets.manage_budgets', month=m, year=y))
