from datetime import date
from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from models.database import db, Transaction, Budget, AIInsight
from ai.categorizer import categorizer
from ai.predictor import ExpensePredictor
from ai.anomaly_detector import ExpenseAnomalyDetector
from ai.recommendations import ExpenseRecommendationEngine
from ai.llm_advisor import (
    generate_llm_financial_advice,
    ask_ai_chat_assistant,
    parse_unstructured_text_receipt,
    is_llm_active
)

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/analytics/insights')
@login_required
def ai_insights():
    # Fetch all user transactions
    transactions = Transaction.query.filter_by(user_id=current_user.id).order_by(Transaction.transaction_date.desc()).all()

    # 1. Local Scikit-Learn Habits & Recommendations
    rec_engine = ExpenseRecommendationEngine(transactions)
    habits = rec_engine.analyze_spending_habits()
    recommendations = rec_engine.generate_recommendations()

    # 2. Local Isolation Forest Anomaly Detection
    anomaly_detector = ExpenseAnomalyDetector(transactions)
    anomalies = anomaly_detector.detect_anomalies()

    # 3. Active Budgets
    active_budgets = Budget.query.filter_by(user_id=current_user.id).all()

    # 4. Optional Gemini LLM Financial Advisor (Hybrid Architecture)
    llm_advice = generate_llm_financial_advice(current_user, habits, anomalies, active_budgets)

    # 5. Synchronize recommendations with AIInsight database records
    for rec in recommendations[:3]:
        exists = AIInsight.query.filter_by(
            user_id=current_user.id,
            insight_type=rec['type'],
            message=rec['message']
        ).first()
        if not exists:
            new_insight = AIInsight(
                user_id=current_user.id,
                insight_type=rec['type'],
                message=rec['message']
            )
            db.session.add(new_insight)
    db.session.commit()

    return render_template(
        'ai_insights.html',
        habits=habits,
        recommendations=recommendations,
        anomalies=anomalies,
        llm_advice=llm_advice,
        is_llm_configured=is_llm_active(),
        title='AI Financial Habits & Insights'
    )


@analytics_bp.route('/analytics/predictions')
@login_required
def predictions():
    transactions = Transaction.query.filter_by(user_id=current_user.id).all()
    predictor = ExpensePredictor(transactions)
    prediction_data = predictor.predict_next_month()

    return render_template(
        'predictions.html',
        prediction=prediction_data,
        title='AI Expense Prediction'
    )


@analytics_bp.route('/ai/api/predict-category')
def api_predict_category():
    description = request.args.get('desc', '').strip()
    if not description:
        return jsonify({'category': 'Other', 'confidence': 0.0})

    cat, conf = categorizer.predict(description)
    return jsonify({
        'category': cat,
        'confidence': conf
    })


@analytics_bp.route('/analytics/api/ai-chat', methods=['POST'])
@login_required
def api_ai_chat():
    """Interactive endpoint for conversational financial Q&A via Gemini."""
    data = request.get_json() or {}
    question = data.get('question', '').strip()

    if not question:
        return jsonify({'success': False, 'error': 'Please provide a valid question.'}), 400

    recent_txs = Transaction.query.filter_by(user_id=current_user.id)\
        .order_by(Transaction.transaction_date.desc()).limit(40).all()
    rec_engine = ExpenseRecommendationEngine(recent_txs)
    habits = rec_engine.analyze_spending_habits()

    res = ask_ai_chat_assistant(current_user, question, recent_txs, habits)
    if res['success']:
        return jsonify({
            'success': True,
            'reply': res['content'],
            'model': res.get('model', 'GPT-4o-mini')
        })
    else:
        return jsonify({
            'success': False,
            'error': res['error']
        }), 400


@analytics_bp.route('/transactions/api/parse-receipt', methods=['POST'])
@login_required
def api_parse_receipt():
    """Parses natural language receipt text into structured transactions via Gemini."""
    data = request.get_json() or {}
    text = data.get('text', '').strip()

    if not text:
        return jsonify({'success': False, 'error': 'Please provide receipt or expense text.'}), 400

    res = parse_unstructured_text_receipt(text)
    return jsonify(res)
