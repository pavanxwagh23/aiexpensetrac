from datetime import date
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, FloatField, SelectField, TextAreaField, DateField, IntegerField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError, NumberRange, Optional
from models.database import User

CATEGORIES = [
    ('Food', 'Food'),
    ('Groceries', 'Groceries'),
    ('Shopping', 'Shopping'),
    ('Transportation', 'Transportation'),
    ('Utilities', 'Utilities'),
    ('Rent', 'Rent'),
    ('Entertainment', 'Entertainment'),
    ('Healthcare', 'Healthcare'),
    ('Education', 'Education'),
    ('Travel', 'Travel'),
    ('Salary', 'Salary'),
    ('Business', 'Business'),
    ('Other', 'Other')
]

PAYMENT_METHODS = [
    ('Cash', 'Cash'),
    ('Credit Card', 'Credit Card'),
    ('Debit Card', 'Debit Card'),
    ('UPI', 'UPI'),
    ('Net Banking', 'Net Banking'),
    ('Other', 'Other')
]

TRANSACTION_TYPES = [
    ('Expense', 'Expense'),
    ('Income', 'Income')
]

class RegistrationForm(FlaskForm):
    name = StringField('Full Name', validators=[
        DataRequired(message="Please enter your full name."),
        Length(min=2, max=100, message="Name must be between 2 and 100 characters.")
    ])
    email = StringField('Email Address', validators=[
        DataRequired(message="Please enter your email address."),
        Email(message="Please enter a valid email address.")
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message="Password is required."),
        Length(min=6, max=128, message="Password must be at least 6 characters.")
    ])
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(message="Please confirm your password."),
        EqualTo('password', message="Passwords must match.")
    ])
    submit = SubmitField('Create Account')

    def validate_email(self, field):
        user = User.query.filter_by(email=field.data.lower().strip()).first()
        if user:
            raise ValidationError('This email is already registered. Please log in or use a different email.')


class LoginForm(FlaskForm):
    email = StringField('Email Address', validators=[
        DataRequired(message="Please enter your email address."),
        Email(message="Please enter a valid email address.")
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message="Please enter your password.")
    ])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Sign In')


class UpdateProfileForm(FlaskForm):
    name = StringField('Full Name', validators=[
        DataRequired(message="Please enter your full name."),
        Length(min=2, max=100, message="Name must be between 2 and 100 characters.")
    ])
    email = StringField('Email Address', validators=[
        DataRequired(message="Please enter your email address."),
        Email(message="Please enter a valid email address.")
    ])
    current_password = PasswordField('Current Password (leave blank if not changing)', validators=[])
    new_password = PasswordField('New Password', validators=[
        Optional(),
        Length(min=6, max=128, message="New password must be at least 6 characters.")
    ])
    confirm_new_password = PasswordField('Confirm New Password', validators=[
        EqualTo('new_password', message="New passwords must match.")
    ])
    submit = SubmitField('Update Profile')


class TransactionForm(FlaskForm):
    amount = FloatField('Amount (₹)', validators=[
        DataRequired(message="Please enter an amount."),
        NumberRange(min=0.01, message="Amount must be greater than zero.")
    ])
    description = StringField('Description', validators=[
        DataRequired(message="Please enter a description."),
        Length(min=2, max=255, message="Description must be between 2 and 255 characters.")
    ])
    category = SelectField('Category', choices=CATEGORIES, validators=[
        DataRequired(message="Please select a category.")
    ])
    transaction_type = SelectField('Transaction Type', choices=TRANSACTION_TYPES, default='Expense', validators=[
        DataRequired()
    ])
    payment_method = SelectField('Payment Method', choices=PAYMENT_METHODS, default='UPI', validators=[
        DataRequired()
    ])
    transaction_date = DateField('Transaction Date', default=date.today, validators=[
        DataRequired(message="Please specify the date.")
    ])
    notes = TextAreaField('Additional Notes', validators=[
        Optional(),
        Length(max=500, message="Notes cannot exceed 500 characters.")
    ])
    submit = SubmitField('Save Transaction')


class BudgetForm(FlaskForm):
    category = SelectField('Category', choices=[('Overall', 'Overall Total Budget')] + CATEGORIES, validators=[
        DataRequired()
    ])
    budget_amount = FloatField('Budget Amount (₹)', validators=[
        DataRequired(message="Please enter a budget amount."),
        NumberRange(min=1.0, message="Budget must be at least ₹1.00.")
    ])
    month = SelectField('Month', choices=[(str(i), date(2000, i, 1).strftime('%B')) for i in range(1, 13)], validators=[
        DataRequired()
    ])
    year = IntegerField('Year', default=date.today().year, validators=[
        DataRequired(),
        NumberRange(min=2020, max=2050)
    ])
    submit = SubmitField('Set Budget')
