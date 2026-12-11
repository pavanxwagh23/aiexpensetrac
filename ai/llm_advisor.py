import os
import json
import requests
from dotenv import load_dotenv
from flask import current_app

GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
DEFAULT_MODEL = "gemini-flash-lite-latest"
FALLBACK_MODELS = ("gemini-flash-latest", "gemini-3.8-flash")


def get_effective_api_key():
    """
    Returns the globally configured Gemini API key.
    Always reloads .env (override) so a key added after server start is picked up.
    The key is NEVER stored per-user in the database.
    """
    load_dotenv(override=True)
    env_key = os.environ.get('GEMINI_API_KEY', '').strip()
    try:
        if current_app:
            if env_key:
                current_app.config['GEMINI_API_KEY'] = env_key
                return env_key
            key = (current_app.config.get('GEMINI_API_KEY') or '').strip()
            if key:
                return key
    except RuntimeError:
        pass  # No application context — fall through to env var
    return env_key


def is_llm_active():
    """Returns True if a Gemini API key is globally configured."""
    return bool(get_effective_api_key())


def call_gemini_chat(messages, api_key=None, model=DEFAULT_MODEL, temperature=0.6, max_tokens=800):
    """
    HTTP wrapper for Google Gemini generateContent API.
    `messages` uses OpenAI-style roles (system / user / assistant) and is mapped to Gemini format.
    Tries DEFAULT_MODEL then FALLBACK_MODELS on 404/503/timeout.
    """
    key = api_key or get_effective_api_key()
    if not key:
        return {
            'success': False,
            'error': 'Gemini API Key is not configured. Please set GEMINI_API_KEY in the .env file.'
        }

    system_parts = []
    contents = []
    for msg in messages:
        role = msg.get('role', 'user')
        text = msg.get('content', '')
        if role == 'system':
            system_parts.append(text)
        elif role == 'assistant':
            contents.append({'role': 'model', 'parts': [{'text': text}]})
        else:
            contents.append({'role': 'user', 'parts': [{'text': text}]})

    if not contents:
        return {'success': False, 'error': 'No user content provided for Gemini request.'}

    payload = {
        'contents': contents,
        'generationConfig': {
            'temperature': temperature,
            'maxOutputTokens': max_tokens,
        }
    }
    if system_parts:
        payload['system_instruction'] = {
            'parts': [{'text': '\n\n'.join(system_parts)}]
        }

    models_to_try = []
    for name in (model, DEFAULT_MODEL, *FALLBACK_MODELS):
        if name and name not in models_to_try:
            models_to_try.append(name)

    last_error = 'Gemini API request failed.'
    for model_name in models_to_try:
        url = f"{GEMINI_API_BASE}/{model_name}:generateContent"
        try:
            response = requests.post(url, params={'key': key}, json=payload, timeout=45)
            if response.status_code == 200:
                data = response.json()
                candidates = data.get('candidates') or []
                if not candidates:
                    block = data.get('promptFeedback', {}).get('blockReason', 'unknown')
                    last_error = f'Gemini returned no candidates (blocked: {block}).'
                    continue
                parts = candidates[0].get('content', {}).get('parts') or []
                content = ''.join(p.get('text', '') for p in parts).strip()
                if not content:
                    last_error = 'Gemini returned an empty response.'
                    continue
                return {'success': True, 'content': content, 'model': model_name}
            elif response.status_code in (401, 403):
                return {
                    'success': False,
                    'error': 'Invalid Gemini API Key (Authentication Failed). Check GEMINI_API_KEY in .env.'
                }
            elif response.status_code == 429:
                last_error = 'Gemini API rate limit or quota exceeded. Check your Google AI Studio usage.'
                continue
            elif response.status_code in (404, 503):
                last_error = f"Gemini API Error ({response.status_code}) on {model_name}: {response.text[:160]}"
                continue
            else:
                last_error = f"Gemini API Error ({response.status_code}): {response.text[:200]}"
                continue
        except requests.exceptions.Timeout:
            last_error = f'Gemini API request timed out on {model_name}. Please try again.'
            continue
        except Exception as e:
            last_error = f'Failed to connect to Gemini API: {str(e)}'
            continue

    return {'success': False, 'error': last_error}


def generate_llm_financial_advice(user, habits, anomalies, active_budgets):
    """
    Generates tailored financial coaching using the globally configured Gemini key.
    Falls back gracefully if the key is not configured.
    """
    key = get_effective_api_key()
    if not key:
        return {
            'is_llm': False,
            'source': 'Local Machine Learning Engine',
            'advice': None,
            'notice': 'Gemini API key not configured. Using native Scikit-Learn behavioral recommendations.'
        }

    system_prompt = (
        "You are 'SmartExpense AI Advisor', a friendly, highly intelligent Certified Financial Planner (CFP). "
        "Analyze the user's spending data and provide warm, highly specific, actionable financial coaching in clean Markdown. "
        "Keep your advice under 250 words. Focus on: 1) What they are doing well, 2) Dangerous leakages or anomalies, "
        "and 3) 2 specific, realistic tips to save more money next month. Use INR (₹) formatting."
    )

    context_summary = f"""
User Profile: {user.name}
Current Month Total Expenses: ₹{habits.get('current_month_expense', 0):,.2f}
Previous Month Total Expenses: ₹{habits.get('prev_month_expense', 0):,.2f}
Net Savings Rate: {habits.get('savings_pct', 0)}%
Average Daily Burn Rate: ₹{habits.get('avg_daily', 0):,.2f}
Highest Spending Category: {habits.get('highest_category', {}).get('name', 'N/A')} (₹{habits.get('highest_category', {}).get('amount', 0):,.2f})
Needs vs Wants Ratio: {habits.get('needs_pct', 0)}% Needs, {habits.get('wants_pct', 0)}% Wants
Flagged Unusual Transactions: {len(anomalies)} anomalies detected.
Active Budgets Count: {len(active_budgets)}
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Here is my financial summary for this month:\n{context_summary}\nPlease analyze my finances and give me personalized advice."}
    ]

    res = call_gemini_chat(messages, api_key=key, model=DEFAULT_MODEL, temperature=0.7)
    if res['success']:
        return {
            'is_llm': True,
            'source': f"Google Gemini ({res.get('model', DEFAULT_MODEL)})",
            'advice': res['content'],
            'notice': None
        }
    else:
        return {
            'is_llm': False,
            'source': 'Local Machine Learning Engine (Fallback)',
            'advice': None,
            'notice': f"Gemini API Notice: {res['error']}. Displaying native Scikit-Learn recommendations."
        }


def ask_ai_chat_assistant(user, user_question, recent_transactions, habits):
    """
    Answers natural language questions about the user's finances using Gemini.
    """
    key = get_effective_api_key()
    if not key:
        return {
            'success': False,
            'error': 'AI Chat requires a Gemini API key. Please ask your administrator to configure GEMINI_API_KEY in the .env file.'
        }

    system_prompt = (
        "You are the AI Financial Assistant for 'Smart Expense Tracker'. "
        "You have direct access to the user's real transactions and habits. "
        "Answer the user's question accurately, concisely, and supportively using the provided financial ledger. "
        "All amounts are in Indian Rupees (₹)."
    )

    ledger_context = "\n".join([
        f"- {t.transaction_date.strftime('%d-%b-%Y')}: {t.transaction_type} of ₹{t.amount:,.2f} for '{t.description}' [{t.category}] via {t.payment_method}"
        for t in recent_transactions[:35]
    ])

    habits_context = (
        f"Monthly Expenses: ₹{habits.get('current_month_expense', 0):,.2f}, "
        f"Savings Rate: {habits.get('savings_pct', 0)}%, "
        f"Daily Average: ₹{habits.get('avg_daily', 0):,.2f}, "
        f"Highest Category: {habits.get('highest_category', {}).get('name', 'N/A')}"
    )

    prompt = f"""
Financial Context:
{habits_context}

Recent Transactions (last 35):
{ledger_context}

User Question: {user_question}
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": prompt}
    ]

    return call_gemini_chat(messages, api_key=key, model=DEFAULT_MODEL, temperature=0.6, max_tokens=500)


def parse_unstructured_text_receipt(text):
    """
    Extracts structured transactions from natural language or messy receipts using Gemini.
    E.g. "Bought milk for 60 at dairy and took 250 cab to office" -> JSON list of transactions.
    """
    key = get_effective_api_key()
    if not key:
        return {
            'success': False,
            'error': 'Natural Language Receipt Parsing requires a Gemini API key configured in .env.'
        }

    system_prompt = (
        "You are a financial parser. The user will provide raw text describing one or more expenses or incomes. "
        "Extract every transaction into a JSON list of objects with these exact keys: "
        "amount (float), description (string), category (one of: Food, Groceries, Shopping, Transportation, "
        "Utilities, Rent, Entertainment, Healthcare, Education, Travel, Salary, Business, Other), "
        "transaction_type (Expense or Income), payment_method (Cash, UPI, Credit Card, Debit Card, Net Banking, or Other). "
        "Respond ONLY with valid JSON. Do not wrap in markdown or backticks."
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": text}
    ]

    res = call_gemini_chat(messages, api_key=key, model=DEFAULT_MODEL, temperature=0.1, max_tokens=600)
    if not res['success']:
        return res

    raw_json = res['content'].strip()
    if raw_json.startswith("```json"):
        raw_json = raw_json[7:]
    if raw_json.startswith("```"):
        raw_json = raw_json[3:]
    if raw_json.endswith("```"):
        raw_json = raw_json[:-3]
    raw_json = raw_json.strip()

    try:
        parsed = json.loads(raw_json)
        if isinstance(parsed, dict) and 'transactions' in parsed:
            parsed = parsed['transactions']
        if not isinstance(parsed, list):
            parsed = [parsed]
        return {'success': True, 'transactions': parsed}
    except Exception as e:
        return {'success': False, 'error': f"Failed to parse AI output into structured data: {str(e)}"}
