import re
import json
from typing import Dict, List, Tuple
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class NLPSQLEngine:
    def __init__(self):
        # Türkçe için uygun model - arka planda yükle
        self.model = None
        import threading
        def _bg_load_model():
            try:
                model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')
                self.model = model
                print("[SUCCESS] SentenceTransformer model loaded successfully in the background!")
            except Exception as e:
                print(f"[WARNING] Could not load SentenceTransformer model ({e}). Using rule-based fallback for similar queries.")
        
        self.load_thread = threading.Thread(target=_bg_load_model, daemon=True)
        self.load_thread.start()
        self.table_schemas = self._load_schema()
        self.query_patterns = self._load_patterns()
        
    def _load_schema(self) -> Dict:
        """Veritabanı şemasını yükle"""
        return {
            'customers': {
                'columns': ['id', 'name', 'email', 'phone', 'city', 'age', 'created_at'],
                'description': 'müşteriler tablosu',
                'primary_key': 'id'
            },
            'orders': {
                'columns': ['id', 'customer_id', 'product', 'quantity', 'price', 'order_date', 'status'],
                'description': 'siparişler tablosu',
                'primary_key': 'id',
                'foreign_key': 'customer_id'
            },
            'products': {
                'columns': ['id', 'name', 'category', 'price', 'stock'],
                'description': 'ürünler tablosu',
                'primary_key': 'id'
            }
        }
    
    def _load_patterns(self) -> Dict:
        """Sorgu kalıplarını yükle"""
        return {
            'select': {
                'patterns': [
                    r'(göster|listele|sırala|getir|bul|ara|ver|bak|nedir|kaç tane)',
                    r'(kaç (adet|tane|kişi|müşteri))',
                    r'(en (büyük|küçük|yüksek|düşük))'
                ],
                'keywords': ['göster', 'listele', 'getir', 'bul', 'kaç']
            },
            'where': {
                'conditions': {
                    'greater': ['büyük', 'fazla', 'yüksek'],
                    'less': ['küçük', 'az', 'düşük'],
                    'equal': ['eşit', 'olan', 'gibi'],
                    'contains': ['içeren', 'geçen', 'bulunan']
                }
            },
            'aggregate': {
                'sum': ['toplam'],
                'avg': ['ortalama'],
                'count': ['sayı', 'adet', 'tane', 'kaç'],
                'max': ['maksimum', 'en yüksek', 'en büyük'],
                'min': ['minimum', 'en düşük', 'en küçük']
            }
        }
    
    def turkish_lower(self, text: str) -> str:
        """Türkçe karakterlere uygun şekilde küçük harfe çevir"""
        if not text:
            return ""
        text = text.replace('İ', 'i').replace('I', 'ı')
        return text.lower()

    def parse_query(self, natural_language_query: str) -> Dict:
        """Doğal dil sorgusunu parse et"""
        query = self.turkish_lower(natural_language_query).strip()
        
        # 1. Hangi tabloyu sorgulayacağını belirle
        table = self._identify_table(query)
        
        # 2. Hangi kolonları seçeceğini belirle
        columns = self._identify_columns(query, table)
        
        # 3. WHERE koşullarını belirle
        conditions = self._identify_conditions(query, table)
        
        # 4. GROUP BY ve ORDER BY işlemleri
        group_by = self._identify_group_by(query, table)
        order_by = self._identify_order_by(query)
        
        # 5. LIMIT belirle
        limit = self._identify_limit(query)
        
        # 6. SQL sorgusunu oluştur
        sql_query = self._generate_sql(table, columns, conditions, group_by, order_by, limit)
        
        return {
            'natural_language': natural_language_query,
            'sql': sql_query,
            'table': table,
            'columns': columns,
            'conditions': conditions,
            'confidence': 0.85  # Basit bir confidence skoru
        }
    
    def _identify_table(self, query: str) -> str:
        """Hangi tablonun sorgulandığını belirle"""
        table_mappings = {
            'müşteri': 'customers',
            'müsteri': 'customers',
            'sipariş': 'orders',
            'siparis': 'orders',
            'ürün': 'products',
            'urun': 'products',
            'stok': 'products'
        }
        
        for key, value in table_mappings.items():
            if key in query:
                return value
        
        # Varsayılan olarak customers
        return 'customers'
    
    def _identify_columns(self, query: str, table: str) -> List[str]:
        """Hangi kolonların seçileceğini belirle"""
        columns = ['*']  # Varsayılan tüm kolonlar
        
        # Kelime bazlı kontrol (ad/isim eşleşmesinin bursadaki gibi ekleri yanlış yakalamasını önlemek için)
        words = query.split()
        has_name = any(
            w in ['ad', 'adı', 'adi', 'adlar', 'adları', 'adlari', 'isim', 'ismi', 'isimler', 'isimleri'] or 
            w.startswith('isim') or 
            w.startswith('adlar')
            for w in words
        )
        
        # Tabloya göre özel kolon seçimleri
        if table == 'customers':
            if has_name:
                columns = ['name']
            elif 'şehir' in query or 'sehir' in query:
                columns = ['name', 'city']
            elif 'email' in query:
                columns = ['name', 'email']
            elif 'yaş' in query or 'yas' in query:
                columns = ['name', 'age']
                
        elif table == 'orders':
            if 'ürün' in query or 'urun' in query:
                columns = ['product', 'quantity', 'price']
            elif 'fiyat' in query:
                columns = ['product', 'price', 'quantity']
            elif 'durum' in query:
                columns = ['product', 'status']
                
        elif table == 'products':
            if 'kategori' in query:
                columns = ['name', 'category']
            elif 'fiyat' in query:
                columns = ['name', 'price']
            elif 'stok' in query:
                columns = ['name', 'stock']
        
        # Toplama fonksiyonları
        if 'toplam' in query:
            top_col = columns[0] if len(columns) == 1 and columns[0] != '*' else ('price' if table == 'orders' or table == 'products' else '*')
            if table == 'orders' and 'tutar' in query:
                return ['SUM(price * quantity)']
            return [f'SUM({top_col})' if top_col != '*' else '*']
            
        if 'ortalama' in query:
            avg_col = columns[0] if len(columns) == 1 and columns[0] != '*' else ('price' if table == 'products' or table == 'orders' else 'age')
            return [f'AVG({avg_col})']
            
        if any(w in query for w in ['kaç', 'kac', 'adet', 'tane', 'sayı', 'sayisi', 'sayısı']):
            return ['COUNT(*)']
            
        return columns
    
    def _identify_conditions(self, query: str, table: str) -> List[Dict]:
        """WHERE koşullarını belirle"""
        conditions = []
        
        # Sayısal koşullar
        numbers = re.findall(r'\d+', query)
        
        # Stok koşulları
        if 'stok' in query or 'tüken' in query or 'tuken' in query:
            if 'olmayan' in query or 'tüken' in query or 'tuken' in query or 'yok' in query:
                conditions.append({
                    'column': 'stock',
                    'operator': '=',
                    'value': '0'
                })
            elif 'stoktaki' in query or 'stokta olan' in query:
                conditions.append({
                    'column': 'stock',
                    'operator': '>',
                    'value': '0'
                })

        # Fiyat koşulları
        if 'fiyat' in query:
            if 'büyük' in query or 'fazla' in query:
                if numbers:
                    conditions.append({
                        'column': 'price',
                        'operator': '>',
                        'value': numbers[0]
                    })
            elif 'küçük' in query or 'az' in query:
                if numbers:
                    conditions.append({
                        'column': 'price',
                        'operator': '<',
                        'value': numbers[0]
                    })
        
        # Yaş koşulları
        if 'yaş' in query or 'yas' in query:
            if numbers:
                if 'büyük' in query or 'fazla' in query:
                    conditions.append({
                        'column': 'age',
                        'operator': '>',
                        'value': numbers[0]
                    })
                elif 'küçük' in query or 'az' in query:
                    conditions.append({
                        'column': 'age',
                        'operator': '<',
                        'value': numbers[0]
                    })
        
        # Şehir koşulu
        city_mappings = {
            'istanbul': 'İstanbul',
            'ankara': 'Ankara',
            'izmir': 'İzmir',
            'bursa': 'Bursa',
            'antalya': 'Antalya',
            'adana': 'Adana',
            'konya': 'Konya',
            'trabzon': 'Trabzon',
            'eskişehir': 'Eskişehir',
            'eskisehir': 'Eskişehir',
            'gaziantep': 'Gaziantep',
            'kocaeli': 'Kocaeli',
            'mersin': 'Mersin',
            'diyarbakır': 'Diyarbakır',
            'diyarbakir': 'Diyarbakır',
            'samsun': 'Samsun',
            'denizli': 'Denizli',
            'sakarya': 'Sakarya',
            'muğla': 'Muğla',
            'mugla': 'Muğla',
            'kayseri': 'Kayseri',
            'sivas': 'Sivas',
            'şanlıurfa': 'Şanlıurfa',
            'sanliurfa': 'Şanlıurfa',
            'balıkesir': 'Balıkesir',
            'balikesir': 'Balıkesir',
            'çanakkale': 'Çanakkale',
            'canakkale': 'Çanakkale',
            'rize': 'Rize',
            'ordu': 'Ordu',
            'giresun': 'Giresun',
            'manisa': 'Manisa',
            'aydın': 'Aydın',
            'aydin': 'Aydın',
            'tekirdağ': 'Tekirdağ',
            'tekirdag': 'Tekirdağ',
            'edirne': 'Edirne'
        }
        for city_key, db_city in city_mappings.items():
            if city_key in query:
                conditions.append({
                    'column': 'city',
                    'operator': '=',
                    'value': f"'{db_city}'"
                })
                break
        
        # Durum koşulu
        statuses = ['teslim', 'kargo', 'iptal', 'hazırlan']
        for status in statuses:
            if status in query:
                conditions.append({
                    'column': 'status',
                    'operator': 'LIKE',
                    'value': f"'%{status}%'"
                })
        
        return conditions
    
    def _identify_group_by(self, query: str, table: str = 'customers') -> List[str]:
        """GROUP BY için gerekli kolonları belirle"""
        if not any(ind in query for ind in ['göre', 'bazında', 'her', 'gore', 'bazinda']):
            return []
            
        group_columns = []
        if 'şehir' in query or 'sehir' in query:
            group_columns.append('city')
        if 'ürün' in query or 'urun' in query:
            if table == 'products':
                group_columns.append('name')
            else:
                group_columns.append('product')
        if 'durum' in query:
            group_columns.append('status')
        if 'kategori' in query:
            group_columns.append('category')
            
        return group_columns
    
    def _identify_order_by(self, query: str) -> Dict:
        """ORDER BY için kolon ve yön belirle"""
        order_by = None
        
        if 'en büyük' in query or 'en yüksek' in query:
            if 'fiyat' in query:
                order_by = {'column': 'price', 'direction': 'DESC'}
            elif 'yaş' in query or 'yas' in query:
                order_by = {'column': 'age', 'direction': 'DESC'}
        elif 'en küçük' in query or 'en düşük' in query:
            if 'fiyat' in query:
                order_by = {'column': 'price', 'direction': 'ASC'}
            elif 'yaş' in query or 'yas' in query:
                order_by = {'column': 'age', 'direction': 'ASC'}
                
        return order_by
    
    def _identify_limit(self, query: str) -> int:
        """LIMIT değerini belirle"""
        numbers = re.findall(r'\d+', query)
        if numbers and ('ilk' in query or 'top' in query):
            return int(numbers[0])
        return None
    
    def _generate_sql(self, table: str, columns: List[str], 
                      conditions: List[Dict], group_by: List[str],
                      order_by: Dict, limit: int) -> str:
        """SQL sorgusunu oluştur"""
        # SELECT
        if '*' in columns and len(columns) > 1:
            columns = ['*']
        
        sql = f"SELECT {', '.join(columns)} FROM {table}"
        
        # WHERE
        if conditions:
            where_clauses = []
            for cond in conditions:
                where_clauses.append(f"{cond['column']} {cond['operator']} {cond['value']}")
            sql += f" WHERE {' AND '.join(where_clauses)}"
        
        # GROUP BY
        if group_by:
            sql += f" GROUP BY {', '.join(group_by)}"
        
        # ORDER BY
        if order_by:
            sql += f" ORDER BY {order_by['column']} {order_by['direction']}"
        
        # LIMIT
        if limit:
            sql += f" LIMIT {limit}"
        
        return sql + ";"

    def get_similar_queries(self, query: str, n: int = 3) -> List[str]:
        """Benzer sorguları getir (öneri sistemi)"""
        sample_queries = [
            "İstanbul'daki müşterileri göster",
            "En yüksek fiyatlı siparişleri listele",
            "Yaşı 30'dan büyük müşterileri getir",
            "Toplam sipariş sayısı kaç?",
            "Ankara'daki müşterilerin isimleri",
            "Teslim edilen siparişler",
            "En pahalı ürün nedir?",
            "İzmir'deki müşterilerin yaş ortalaması",
            "İptal edilen siparişlerin toplam fiyatı",
            "Bursa'dan kaç müşteri var?"
        ]
        if not query or self.model is None:
            if query:
                matches = [q for q in sample_queries if self.turkish_lower(query) in self.turkish_lower(q)]
                if matches:
                    return matches[:n]
            return sample_queries[:n]
        
        try:
            # Encode the queries
            query_embedding = self.model.encode([query])
            sample_embeddings = self.model.encode(sample_queries)
            
            # Compute cosine similarities
            similarities = cosine_similarity(query_embedding, sample_embeddings)[0]
            
            # Sort and get top n
            top_indices = np.argsort(similarities)[::-1][:n]
            return [sample_queries[idx] for idx in top_indices]
        except Exception as e:
            # Fallback to simple substring match or default queries
            print(f"Semantic search error: {e}")
            matches = [q for q in sample_queries if self.turkish_lower(query) in self.turkish_lower(q)]
            if matches:
                return matches[:n]
            return sample_queries[:n]