"""
Model Eğitim Scripti
Doğal dil sorgularını sınıflandırmak için makine öğrenmesi modeli eğitir
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
import joblib
import json
import os
import re
from datetime import datetime
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

from training_data import TrainingData

def turkish_lower(text: str) -> str:
    """Türkçe karakterlere uygun şekilde küçük harfe çevir"""
    if not text:
        return ""
    text = text.replace('İ', 'i').replace('I', 'ı')
    return text.lower()

class NLPSQLTrainer:
    """NLP'den SQL'e dönüşüm için model eğitici"""
    
    def __init__(self, model_type='random_forest'):
        self.model_type = model_type
        self.vectorizer = None
        self.classifier = None
        self.label_encoder = LabelEncoder()
        self.pipeline = None
        
        # Model parametreleri
        self.models = {
            'random_forest': {
                'class': RandomForestClassifier,
                'params': {
                    'n_estimators': 200,
                    'max_depth': 20,
                    'min_samples_split': 5,
                    'min_samples_leaf': 2,
                    'random_state': 42
                }
            },
            'gradient_boosting': {
                'class': GradientBoostingClassifier,
                'params': {
                    'n_estimators': 200,
                    'learning_rate': 0.1,
                    'max_depth': 5,
                    'random_state': 42
                }
            }
        }
    
    def prepare_data(self, training_data: TrainingData = None):
        """Verileri hazırla"""
        if training_data is None:
            training_data = TrainingData()
        
        df = training_data.get_dataframe()
        
        # SQL sorgularını sınıflandır
        df['query_type'] = df['sql_query'].apply(self._classify_sql)
        
        # Verileri ayır ve Türkçe karakterleri normalize et
        X = df['natural_query'].apply(turkish_lower)
        y = df['query_type']
        
        # Label encoding
        y_encoded = self.label_encoder.fit_transform(y)
        self.classes_ = self.label_encoder.classes_
        
        return X, y_encoded, df
    
    def _classify_sql(self, sql: str) -> str:
        """SQL sorgusunu sınıflandır"""
        sql_upper = sql.upper()
        
        # JOIN sorguları
        if 'JOIN' in sql_upper:
            return 'join'
        
        # Aggregate sorguları
        if 'COUNT' in sql_upper or 'AVG' in sql_upper or 'SUM' in sql_upper or 'MAX' in sql_upper or 'MIN' in sql_upper:
            if 'GROUP BY' in sql_upper:
                return 'aggregate_group'
            return 'aggregate'
        
        # ORDER BY
        if 'ORDER BY' in sql_upper:
            return 'order'
        
        # WHERE
        if 'WHERE' in sql_upper:
            return 'where'
        
        # LIMIT
        if 'LIMIT' in sql_upper:
            return 'limit'
        
        # SELECT
        if 'SELECT' in sql_upper:
            return 'select'
        
        return 'unknown'
    
    def build_pipeline(self, vectorizer_type='tfidf'):
        """Pipeline oluştur"""
        # Vektörleştirici seç
        if vectorizer_type == 'tfidf':
            self.vectorizer = TfidfVectorizer(
                max_features=5000,
                ngram_range=(1, 3),
                stop_words=['türkçe', 'ingilizce', 'falan', 'filan']
            )
        else:
            self.vectorizer = CountVectorizer(
                max_features=5000,
                ngram_range=(1, 3)
            )
        
        # Model seç
        model_config = self.models.get(self.model_type, self.models['random_forest'])
        self.classifier = model_config['class'](**model_config['params'])
        
        # Pipeline oluştur
        self.pipeline = Pipeline([
            ('vectorizer', self.vectorizer),
            ('classifier', self.classifier)
        ])
        
        return self.pipeline
    
    def train(self, training_data: TrainingData = None, vectorizer_type='tfidf', test_size=0.2):
        """Modeli eğit"""
        print("[DATA] Veriler hazırlanıyor...")
        X, y, df = self.prepare_data(training_data)
        
        print(f"[STATS] Toplam örnek sayısı: {len(X)}")
        print(f"[CLASS] Sınıflar: {self.classes_}")
        
        # Eğitim ve test setlerine ayır
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        print(f"[TRAIN] Eğitim seti: {len(X_train)} örnek")
        print(f"[TEST_SET] Test seti: {len(X_test)} örnek")
        
        # Pipeline oluştur
        print("[LOOP] Pipeline oluşturuluyor...")
        self.build_pipeline(vectorizer_type)
        
        # Modeli eğit
        print("[START] Model eğitiliyor...")
        self.pipeline.fit(X_train, y_train)
        
        # Tahminler
        print("[TEST] Test seti üzerinde tahmin yapılıyor...")
        y_pred = self.pipeline.predict(X_test)
        
        # Metrikler
        accuracy = accuracy_score(y_test, y_pred)
        print(f"\n[SUCCESS] Model doğruluğu: {accuracy:.2%}")
        
        # Detaylı rapor
        print("\n[REPORT] Detaylı Sınıflandırma Raporu:")
        print(classification_report(y_test, y_pred, labels=list(range(len(self.classes_))), target_names=self.classes_))
        
        # Cross-validation (isteğe bağlı)
        # print("\n[LOOP] Cross-validation sonuçları:")
        # cv_scores = cross_val_score(self.pipeline, X, y, cv=5)
        # print(f"Ortalama CV doğruluğu: {cv_scores.mean():.2%} (+/- {cv_scores.std() * 2:.2%})")
        
        # Modeli kaydet
        self.save_model()
        
        # Rapor oluştur
        self.generate_report(y_test, y_pred, X_test)
        
        return self.pipeline, accuracy
    
    def save_model(self, directory='models'):
        """Modeli kaydet"""
        os.makedirs(directory, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        model_path = f"{directory}/nlp_sql_model_{timestamp}.pkl"
        vectorizer_path = f"{directory}/vectorizer_{timestamp}.pkl"
        encoder_path = f"{directory}/label_encoder_{timestamp}.pkl"
        
        # Pipeline'ı kaydet
        joblib.dump(self.pipeline, model_path)
        
        # Ayrıca vectorizer ve encoder'ı da kaydet
        joblib.dump(self.vectorizer, vectorizer_path)
        joblib.dump(self.label_encoder, encoder_path)
        
        # Metadata kaydet
        metadata = {
            'timestamp': timestamp,
            'model_type': self.model_type,
            'classes': list(self.classes_),
            'accuracy': self.last_accuracy if hasattr(self, 'last_accuracy') else None
        }
        
        with open(f"{directory}/metadata_{timestamp}.json", 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"[SUCCESS] Model kaydedildi: {model_path}")
        
        # Son model olarak kaydet
        latest_path = f"{directory}/latest_model.pkl"
        joblib.dump(self.pipeline, latest_path)
        print(f"[SUCCESS] Son model olarak kaydedildi: {latest_path}")
    
    def load_model(self, model_path='models/latest_model.pkl'):
        """Modeli yükle"""
        self.pipeline = joblib.load(model_path)
        print(f"[SUCCESS] Model yüklendi: {model_path}")
        return self.pipeline
    
    def predict(self, query: str) -> Dict:
        """Yeni bir sorguyu tahmin et"""
        if self.pipeline is None:
            raise Exception("Model henüz eğitilmemiş veya yüklenmemiş!")
        
        query_lower = turkish_lower(query)
        prediction = self.pipeline.predict([query_lower])[0]
        prediction_label = self.label_encoder.inverse_transform([prediction])[0]
        
        # Olasılıkları getir
        probabilities = self.pipeline.predict_proba([query])[0]
        confidence = max(probabilities)
        
        return {
            'query': query,
            'prediction': prediction_label,
            'confidence': confidence,
            'all_probabilities': {
                label: prob 
                for label, prob in zip(self.classes_, probabilities)
            }
        }
    
    def batch_predict(self, queries: list) -> list:
        """Toplu tahmin yap"""
        results = []
        for query in queries:
            results.append(self.predict(query))
        return results
    
    def generate_report(self, y_true, y_pred, X_test):
        """Eğitim raporu oluştur"""
        print("\n[STATS] Eğitim Raporu:")
        print("=" * 60)
        
        # Confusion matrix
        cm = confusion_matrix(y_true, y_pred)
        
        # Görselleştirme
        plt.figure(figsize=(10, 8))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                    xticklabels=self.classes_,
                    yticklabels=self.classes_)
        plt.title('Confusion Matrix - NLP to SQL Classifier')
        plt.xlabel('Predicted')
        plt.ylabel('Actual')
        plt.tight_layout()
        plt.savefig('models/confusion_matrix.png')
        plt.close()
        
        print("[SUCCESS] Confusion matrix görseli kaydedildi: models/confusion_matrix.png")
        
        # Feature importance (Random Forest için)
        if hasattr(self.classifier, 'feature_importances_'):
            importances = self.classifier.feature_importances_
            feature_names = self.vectorizer.get_feature_names_out()
            
            # En önemli 20 özelliği göster
            indices = np.argsort(importances)[-20:]
            
            plt.figure(figsize=(12, 8))
            plt.barh(range(20), importances[indices])
            plt.yticks(range(20), [feature_names[i] for i in indices])
            plt.xlabel('Feature Importance')
            plt.title('Top 20 Important Features')
            plt.tight_layout()
            plt.savefig('models/feature_importance.png')
            plt.close()
            
            print("[SUCCESS] Feature importance görseli kaydedildi: models/feature_importance.png")
    
    def test_sample_queries(self):
        """Örnek sorgularla test et"""
        test_queries = [
            "müşterileri göster",
            "istanbul'daki müşteriler",
            "ortalama yaş kaç",
            "en pahalı ürün",
            "şehre göre müşteri sayısı",
            "en genç müşteriler",
            "ilk 5 sipariş",
            "müşterilerin siparişleri",
            "toplam sipariş tutarı"
        ]
        
        print("\n[TEST] Örnek Sorgu Testleri:")
        print("=" * 60)
        
        results = self.batch_predict(test_queries)
        for result in results:
            print(f"Sorgu: {result['query']}")
            print(f"Tahmin: {result['prediction']} (güven: {result['confidence']:.2%})")
            print("-" * 40)

class AdvancedTrainer(NLPSQLTrainer):
    """Gelişmiş eğitici - ek özelliklerle"""
    
    def __init__(self):
        super().__init__()
        self.vectorizer_options = ['tfidf', 'count']
        self.model_options = ['random_forest', 'gradient_boosting']
    
    def hyperparameter_tuning(self, training_data: TrainingData = None):
        """Hiperparametre optimizasyonu"""
        from sklearn.model_selection import GridSearchCV
        
        print("[CONFIG] Hiperparametre optimizasyonu başlıyor...")
        
        X, y, _ = self.prepare_data(training_data)
        
        # Parametre grid
        param_grid = {
            'vectorizer__max_features': [1000, 3000, 5000],
            'vectorizer__ngram_range': [(1, 2), (1, 3)],
            'classifier__n_estimators': [100, 200, 300],
            'classifier__max_depth': [10, 20, None]
        }
        
        # Grid search
        grid_search = GridSearchCV(
            self.pipeline,
            param_grid,
            cv=5,
            scoring='accuracy',
            n_jobs=-1,
            verbose=1
        )
        
        grid_search.fit(X, y)
        
        print(f"[SUCCESS] En iyi parametreler: {grid_search.best_params_}")
        print(f"[SUCCESS] En iyi skor: {grid_search.best_score_:.2%}")
        
        self.pipeline = grid_search.best_estimator_
        return self.pipeline

# Kullanım örneği
if __name__ == "__main__":
    print("[START] NLP'den SQL'e Model Eğitimi")
    print("=" * 60)
    
    # Eğitim verilerini hazırla
    training_data = TrainingData()
    
    # Model eğitici oluştur
    trainer = NLPSQLTrainer(model_type='random_forest')
    
    # Modeli eğit
    pipeline, accuracy = trainer.train(
        training_data=training_data,
        vectorizer_type='tfidf',
        test_size=0.2
    )
    
    # Örnek sorgularla test et
    trainer.test_sample_queries()
    
    # Gelişmiş eğitici ile dene
    print("\n" + "=" * 60)
    print("[START] Gelişmiş Model Eğitimi")
    print("=" * 60)
    
    advanced_trainer = AdvancedTrainer()
    advanced_pipeline, _ = advanced_trainer.train(
        training_data=training_data,
        vectorizer_type='tfidf'
    )
    
    print("\n[SUCCESS] Eğitim tamamlandı!")
    print("[INFO] Modeller 'models' klasörüne kaydedildi.")
