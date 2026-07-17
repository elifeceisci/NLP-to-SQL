from flask import Flask, render_template, request, jsonify, session
import json
from nlp_sql_engine import NLPSQLEngine
from database import DatabaseConnection, create_sample_database
from model_trainer import NLPSQLTrainer
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Bileşenleri başlat
nlp_engine = NLPSQLEngine()
db = DatabaseConnection()
trainer = NLPSQLTrainer()

# Örnek veritabanını oluştur
if not os.path.exists('sample.db'):
    create_sample_database()

@app.route('/')
def index():
    """Ana sayfa"""
    # Örnek sorgu önerileri
    sample_queries = nlp_engine.get_similar_queries('')
    return render_template('index.html', sample_queries=sample_queries)

@app.route('/convert', methods=['POST'])
def convert():
    """Doğal dili SQL'e çevir"""
    data = request.json
    natural_query = data.get('query', '')
    
    if not natural_query:
        return jsonify({'error': 'Sorgu boş olamaz'}), 400
    
    try:
        # NLP işlemi
        result = nlp_engine.parse_query(natural_query)
        
        # Sorguyu çalıştır
        query_result = db.execute_query(result['sql'])
        
        return jsonify({
            'success': True,
            'natural_query': natural_query,
            'sql_query': result['sql'],
            'table': result['table'],
            'confidence': result.get('confidence', 0.85),
            'result': query_result
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/execute', methods=['POST'])
def execute_sql():
    """SQL sorgusunu doğrudan çalıştır"""
    data = request.json
    sql_query = data.get('sql', '')
    
    if not sql_query:
        return jsonify({'error': 'SQL sorgusu boş olamaz'}), 400
    
    try:
        result = db.execute_query(sql_query)
        return jsonify({
            'success': True,
            'result': result
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/suggest', methods=['GET'])
def suggest():
    """Benzer sorgu önerileri getir"""
    query = request.args.get('query', '')
    suggestions = nlp_engine.get_similar_queries(query)
    return jsonify({
        'success': True,
        'suggestions': suggestions
    })

@app.route('/train', methods=['POST'])
def train_model():
    """Modeli yeniden eğit"""
    try:
        trainer.train()
        return jsonify({
            'success': True,
            'message': 'Model başarıyla yeniden eğitildi!'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    # Modeller klasörünü oluştur
    os.makedirs('models', exist_ok=True)
    app.run(debug=True, host='0.0.0.0', port=5000)