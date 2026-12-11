from datetime import datetime, date
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models.database import db, Transaction
from forms import TransactionForm, CATEGORIES, PAYMENT_METHODS, TRANSACTION_TYPES

transactions_bp = Blueprint('transactions', __name__, url_prefix='/transactions')

@transactions_bp.route('/')
@login_required
def list_transactions():
    # Filtering query parameters
    search_query = request.args.get('search', '').strip()
    category = request.args.get('category', '')
    transaction_type = request.args.get('type', '')
    payment_method = request.args.get('payment_method', '')
    start_date_str = request.args.get('start_date', '')
    end_date_str = request.args.get('end_date', '')
    sort_by = request.args.get('sort_by', 'date_desc')
    page = request.args.get('page', 1, type=int)

    query = Transaction.query.filter_by(user_id=current_user.id)

    # Search filter
    if search_query:
        query = query.filter(
            (Transaction.description.ilike(f'%{search_query}%')) |
            (Transaction.notes.ilike(f'%{search_query}%'))
        )

    # Category filter
    if category and category != 'All':
        query = query.filter_by(category=category)

    # Type filter
    if transaction_type and transaction_type != 'All':
        query = query.filter_by(transaction_type=transaction_type)

    # Payment Method filter
    if payment_method and payment_method != 'All':
        query = query.filter_by(payment_method=payment_method)

    # Date range filter
    if start_date_str:
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            query = query.filter(Transaction.transaction_date >= start_date)
        except ValueError:
            pass

    if end_date_str:
        try:
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            query = query.filter(Transaction.transaction_date <= end_date)
        except ValueError:
            pass

    # Sorting
    if sort_by == 'date_asc':
        query = query.order_by(Transaction.transaction_date.asc(), Transaction.id.asc())
    elif sort_by == 'amount_desc':
        query = query.order_by(Transaction.amount.desc())
    elif sort_by == 'amount_asc':
        query = query.order_by(Transaction.amount.asc())
    else:  # date_desc default
        query = query.order_by(Transaction.transaction_date.desc(), Transaction.id.desc())

    # Calculate filtered aggregates
    all_matching = query.all()
    filtered_income = sum(t.amount for t in all_matching if t.transaction_type == 'Income')
    filtered_expense = sum(t.amount for t in all_matching if t.transaction_type == 'Expense')
    filtered_net = filtered_income - filtered_expense

    # Pagination
    pagination = query.paginate(page=page, per_page=12, error_out=False)
    transactions = pagination.items

    return render_template(
        'transactions.html',
        transactions=transactions,
        pagination=pagination,
        categories=[c[0] for c in CATEGORIES],
        payment_methods=[p[0] for p in PAYMENT_METHODS],
        transaction_types=[t[0] for t in TRANSACTION_TYPES],
        search_query=search_query,
        selected_category=category,
        selected_type=transaction_type,
        selected_payment_method=payment_method,
        start_date=start_date_str,
        end_date=end_date_str,
        sort_by=sort_by,
        filtered_income=filtered_income,
        filtered_expense=filtered_expense,
        filtered_net=filtered_net,
        total_count=len(all_matching),
        title='Transaction Records'
    )


@transactions_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_transaction():
    form = TransactionForm()

    if form.validate_on_submit():
        transaction = Transaction(
            user_id=current_user.id,
            amount=form.amount.data,
            description=form.description.data.strip(),
            category=form.category.data,
            transaction_type=form.transaction_type.data,
            payment_method=form.payment_method.data,
            transaction_date=form.transaction_date.data,
            notes=form.notes.data.strip() if form.notes.data else None
        )
        db.session.add(transaction)
        db.session.commit()

        flash(f'Transaction "{transaction.description}" of ₹{transaction.amount:,.2f} added successfully!', 'success')
        return redirect(url_for('transactions.list_transactions'))

    return render_template('add_transaction.html', form=form, is_edit=False, title='Record New Transaction')


@transactions_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_transaction(id):
    transaction = Transaction.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    form = TransactionForm(obj=transaction)

    if form.validate_on_submit():
        transaction.amount = form.amount.data
        transaction.description = form.description.data.strip()
        transaction.category = form.category.data
        transaction.transaction_type = form.transaction_type.data
        transaction.payment_method = form.payment_method.data
        transaction.transaction_date = form.transaction_date.data
        transaction.notes = form.notes.data.strip() if form.notes.data else None

        db.session.commit()
        flash(f'Transaction #{transaction.id} updated successfully!', 'success')
        return redirect(url_for('transactions.list_transactions'))

    return render_template('add_transaction.html', form=form, is_edit=True, transaction=transaction, title='Edit Transaction')


@transactions_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete_transaction(id):
    transaction = Transaction.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    description = transaction.description
    amount = transaction.amount

    db.session.delete(transaction)
    db.session.commit()

    flash(f'Transaction "{description}" (₹{amount:,.2f}) deleted successfully.', 'info')
    return redirect(url_for('transactions.list_transactions'))
