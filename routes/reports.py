import io
import csv
from datetime import datetime, date, timedelta
from calendar import monthrange
from flask import Blueprint, render_template, request, Response, send_file
from flask_login import login_required, current_user
from models.database import db, Transaction

# ReportLab imports for professional PDF generation
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')

def get_report_date_range(timeframe, start_str=None, end_str=None):
    today = date.today()

    if timeframe == 'this_week':
        start = today - timedelta(days=today.weekday())
        end = today
        label = f"This Week ({start.strftime('%d %b')} - {end.strftime('%d %b %Y')})"
    elif timeframe == 'last_month':
        first_this_month = date(today.year, today.month, 1)
        last_day_prev = first_this_month - timedelta(days=1)
        start = date(last_day_prev.year, last_day_prev.month, 1)
        end = last_day_prev
        label = f"Last Month ({start.strftime('%B %Y')})"
    elif timeframe == 'this_year':
        start = date(today.year, 1, 1)
        end = today
        label = f"This Year ({today.year})"
    elif timeframe == 'custom' and start_str and end_str:
        try:
            start = datetime.strptime(start_str, '%Y-%m-%d').date()
            end = datetime.strptime(end_str, '%Y-%m-%d').date()
            label = f"Custom ({start.strftime('%d %b %Y')} to {end.strftime('%d %b %Y')})"
        except ValueError:
            start = date(today.year, today.month, 1)
            end = today
            label = f"This Month ({today.strftime('%B %Y')})"
    else:  # default 'this_month'
        start = date(today.year, today.month, 1)
        end = today
        label = f"This Month ({today.strftime('%B %Y')})"

    return start, end, label


@reports_bp.route('/')
@login_required
def view_reports():
    timeframe = request.args.get('timeframe', 'this_month')
    start_str = request.args.get('start_date', '')
    end_str = request.args.get('end_date', '')

    start_date, end_date, period_label = get_report_date_range(timeframe, start_str, end_str)

    # Query transactions in the period
    txs = Transaction.query.filter(
        Transaction.user_id == current_user.id,
        Transaction.transaction_date >= start_date,
        Transaction.transaction_date <= end_date
    ).order_by(Transaction.transaction_date.desc(), Transaction.id.desc()).all()

    total_income = sum(t.amount for t in txs if t.transaction_type == 'Income')
    total_expenses = sum(t.amount for t in txs if t.transaction_type == 'Expense')
    net_savings = total_income - total_expenses
    savings_rate = (net_savings / total_income * 100.0) if total_income > 0 else 0.0

    # Category Breakdown (Expenses)
    category_map = {}
    for t in txs:
        if t.transaction_type == 'Expense':
            category_map[t.category] = category_map.get(t.category, 0.0) + t.amount

    sorted_categories = sorted(category_map.items(), key=lambda x: x[1], reverse=True)
    category_breakdown = [
        {
            'category': cat,
            'amount': amt,
            'percentage': round((amt / total_expenses * 100.0), 1) if total_expenses > 0 else 0.0
        }
        for cat, amt in sorted_categories
    ]

    # Payment Method Breakdown
    payment_map = {}
    for t in txs:
        if t.transaction_type == 'Expense':
            payment_map[t.payment_method] = payment_map.get(t.payment_method, 0.0) + t.amount

    payment_breakdown = [
        {
            'method': meth,
            'amount': amt,
            'percentage': round((amt / total_expenses * 100.0), 1) if total_expenses > 0 else 0.0
        }
        for meth, amt in sorted(payment_map.items(), key=lambda x: x[1], reverse=True)
    ]

    return render_template(
        'reports.html',
        transactions=txs,
        total_income=total_income,
        total_expenses=total_expenses,
        net_savings=net_savings,
        savings_rate=round(savings_rate, 1),
        category_breakdown=category_breakdown,
        payment_breakdown=payment_breakdown,
        timeframe=timeframe,
        period_label=period_label,
        start_date=start_date.isoformat(),
        end_date=end_date.isoformat(),
        title='Financial Reports & Export'
    )


@reports_bp.route('/export/csv')
@login_required
def export_csv():
    timeframe = request.args.get('timeframe', 'this_month')
    start_str = request.args.get('start_date', '')
    end_str = request.args.get('end_date', '')

    start_date, end_date, period_label = get_report_date_range(timeframe, start_str, end_str)

    txs = Transaction.query.filter(
        Transaction.user_id == current_user.id,
        Transaction.transaction_date >= start_date,
        Transaction.transaction_date <= end_date
    ).order_by(Transaction.transaction_date.asc(), Transaction.id.asc()).all()

    output = io.StringIO()
    writer = csv.writer(output)

    # CSV Header
    writer.writerow([
        'Transaction ID',
        'Date',
        'Description',
        'Category',
        'Type',
        'Payment Method',
        'Amount (INR)',
        'Notes'
    ])

    for t in txs:
        writer.writerow([
            t.id,
            t.transaction_date.isoformat(),
            t.description,
            t.category,
            t.transaction_type,
            t.payment_method,
            f"{t.amount:.2f}",
            t.notes or ''
        ])

    output.seek(0)
    filename = f"Expense_Report_{start_date}_{end_date}.csv"

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment;filename={filename}"}
    )


@reports_bp.route('/export/pdf')
@login_required
def export_pdf():
    timeframe = request.args.get('timeframe', 'this_month')
    start_str = request.args.get('start_date', '')
    end_str = request.args.get('end_date', '')

    start_date, end_date, period_label = get_report_date_range(timeframe, start_str, end_str)

    txs = Transaction.query.filter(
        Transaction.user_id == current_user.id,
        Transaction.transaction_date >= start_date,
        Transaction.transaction_date <= end_date
    ).order_by(Transaction.transaction_date.asc(), Transaction.id.asc()).all()

    total_income = sum(t.amount for t in txs if t.transaction_type == 'Income')
    total_expenses = sum(t.amount for t in txs if t.transaction_type == 'Expense')
    net_savings = total_income - total_expenses
    savings_rate = (net_savings / total_income * 100.0) if total_income > 0 else 0.0

    # Build PDF using ReportLab
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#0f172a')
    )
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#64748b')
    )
    heading_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=colors.HexColor('#1e293b'),
        spaceBefore=14,
        spaceAfter=6
    )
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#334155')
    )

    elements = []

    # Title & Metadata Header
    elements.append(Paragraph("AI-Based Smart Expense Tracker", title_style))
    elements.append(Paragraph(f"Financial Statement &bull; Period: {period_label}", subtitle_style))
    elements.append(Paragraph(f"Generated for: <b>{current_user.name}</b> ({current_user.email}) &bull; Date: {datetime.now().strftime('%d %B %Y, %I:%M %p')}", subtitle_style))
    elements.append(Spacer(1, 12))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#6366f1'), spaceAfter=14))

    # Executive Summary Cards Table
    summary_data = [
        ['Total Income', 'Total Expenses', 'Net Savings', 'Savings Rate'],
        [f"Rs. {total_income:,.2f}", f"Rs. {total_expenses:,.2f}", f"Rs. {net_savings:,.2f}", f"{savings_rate:.1f}%"]
    ]
    summary_table = Table(summary_data, colWidths=[135, 135, 135, 135])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#475569')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TEXTCOLOR', (0, 1), (0, 1), colors.HexColor('#059669')), # Green Income
        ('TEXTCOLOR', (1, 1), (1, 1), colors.HexColor('#dc2626')), # Red Expense
        ('TEXTCOLOR', (2, 1), (2, 1), colors.HexColor('#2563eb')), # Blue Savings
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, 1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 14))

    # Category Breakdown Table
    cat_map = {}
    for t in txs:
        if t.transaction_type == 'Expense':
            cat_map[t.category] = cat_map.get(t.category, 0.0) + t.amount

    if cat_map:
        elements.append(Paragraph("Category-Wise Expense Breakdown", heading_style))
        cat_rows = [['Category', 'Amount (INR)', 'Share (%)']]
        for c, amt in sorted(cat_map.items(), key=lambda x: x[1], reverse=True):
            pct = (amt / total_expenses * 100.0) if total_expenses > 0 else 0.0
            cat_rows.append([c, f"Rs. {amt:,.2f}", f"{pct:.1f}%"])

        cat_table = Table(cat_rows, colWidths=[240, 150, 150])
        cat_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f8fafc')),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8.5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        ]))
        elements.append(cat_table)
        elements.append(Spacer(1, 14))

    # Detailed Transactions Table
    elements.append(Paragraph("Itemized Transactions", heading_style))
    tx_rows = [['Date', 'Description', 'Category', 'Type', 'Amount (INR)']]
    for t in txs[:60]:  # Up to 60 transactions on summary statement
        amt_str = f"+Rs. {t.amount:,.2f}" if t.transaction_type == 'Income' else f"-Rs. {t.amount:,.2f}"
        tx_rows.append([
            t.transaction_date.strftime('%d-%b-%Y'),
            t.description[:32],
            t.category,
            t.transaction_type,
            amt_str
        ])

    if len(txs) > 60:
        tx_rows.append(['...', f'{len(txs) - 60} more transactions truncated in PDF view', '', '', ''])

    tx_table = Table(tx_rows, colWidths=[80, 190, 110, 70, 90])
    tx_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0f172a')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4.5),
        ('TOPPADDING', (0, 0), (-1, -1), 4.5),
        ('ALIGN', (4, 0), (4, -1), 'RIGHT'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
    ]))
    elements.append(tx_table)

    doc.build(elements)
    buffer.seek(0)
    pdf_filename = f"Financial_Report_{start_date}_{end_date}.pdf"

    return send_file(
        buffer,
        as_attachment=True,
        download_name=pdf_filename,
        mimetype='application/pdf'
    )
