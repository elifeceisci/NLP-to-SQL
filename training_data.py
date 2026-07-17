"""
Eğitim verileri - Doğal dil sorguları ve karşılık gelen SQL sorguları
Bu veriler modelin eğitilmesi için kullanılacak
"""

import json
import pandas as pd
from typing import List, Dict, Tuple

class TrainingData:
    """Eğitim verilerini yöneten sınıf"""
    
    def __init__(self):
        self.data = []
        self._load_base_data()
    
    def _load_base_data(self):
        """Temel eğitim verilerini yükle"""
        
        # SELECT sorguları - Müşteriler
        self.data.extend([
            # Basit SELECT
            ("müşterileri göster", "SELECT * FROM customers;"),
            ("tüm müşterileri listele", "SELECT * FROM customers;"),
            ("müşteri listesi", "SELECT * FROM customers;"),
            ("bütün müşteriler", "SELECT * FROM customers;"),
            ("müşterileri getir", "SELECT * FROM customers;"),
            ("müşterileri sırala", "SELECT * FROM customers ORDER BY name;"),
            
            # SELECT - Belirli kolonlar
            ("müşteri isimleri", "SELECT name FROM customers;"),
            ("müşteri adları", "SELECT name FROM customers;"),
            ("müşterilerin isimleri", "SELECT name FROM customers;"),
            ("müşteri email adresleri", "SELECT email FROM customers;"),
            ("müşteri telefon numaraları", "SELECT phone FROM customers;"),
            ("müşteri şehirleri", "SELECT city FROM customers;"),
            ("müşteri yaşları", "SELECT age FROM customers;"),
            
            # SELECT - Ürünler
            ("ürünleri göster", "SELECT * FROM products;"),
            ("tüm ürünler", "SELECT * FROM products;"),
            ("ürün listesi", "SELECT * FROM products;"),
            ("ürünleri getir", "SELECT * FROM products;"),
            ("ürün isimleri", "SELECT name FROM products;"),
            ("ürün kategorileri", "SELECT category FROM products;"),
            ("ürün fiyatları", "SELECT price FROM products;"),
            ("stoktaki ürünler", "SELECT * FROM products WHERE stock > 0;"),
            
            # SELECT - Siparişler
            ("siparişleri göster", "SELECT * FROM orders;"),
            ("tüm siparişler", "SELECT * FROM orders;"),
            ("sipariş listesi", "SELECT * FROM orders;"),
            ("siparişleri getir", "SELECT * FROM orders;"),
            ("sipariş ürünleri", "SELECT product FROM orders;"),
            ("sipariş durumları", "SELECT status FROM orders;"),
        ])
        
        # WHERE sorguları - Şehir bazlı
        self.data.extend([
            ("istanbul'daki müşteriler", "SELECT * FROM customers WHERE city = 'İstanbul';"),
            ("istanbul'daki müşterileri göster", "SELECT * FROM customers WHERE city = 'İstanbul';"),
            ("istanbul müşterileri", "SELECT * FROM customers WHERE city = 'İstanbul';"),
            ("ankara'daki müşteriler", "SELECT * FROM customers WHERE city = 'Ankara';"),
            ("ankara müşterileri", "SELECT * FROM customers WHERE city = 'Ankara';"),
            ("izmir'deki müşteriler", "SELECT * FROM customers WHERE city = 'İzmir';"),
            ("bursa'daki müşteriler", "SELECT * FROM customers WHERE city = 'Bursa';"),
            ("antalya'daki müşteriler", "SELECT * FROM customers WHERE city = 'Antalya';"),
        ])
        
        # WHERE sorguları - Yaş bazlı
        self.data.extend([
            ("yaşı 30'dan büyük müşteriler", "SELECT * FROM customers WHERE age > 30;"),
            ("30 yaşından büyük müşteriler", "SELECT * FROM customers WHERE age > 30;"),
            ("30 yaş üstü müşteriler", "SELECT * FROM customers WHERE age > 30;"),
            ("yaşı 25'ten küçük müşteriler", "SELECT * FROM customers WHERE age < 25;"),
            ("25 yaşından küçük müşteriler", "SELECT * FROM customers WHERE age < 25;"),
            ("yaşı 25 ile 35 arası müşteriler", "SELECT * FROM customers WHERE age BETWEEN 25 AND 35;"),
            ("30 yaşındaki müşteriler", "SELECT * FROM customers WHERE age = 30;"),
        ])
        
        # WHERE sorguları - Fiyat bazlı
        self.data.extend([
            ("fiyatı 5000'den büyük ürünler", "SELECT * FROM products WHERE price > 5000;"),
            ("5000 liradan pahalı ürünler", "SELECT * FROM products WHERE price > 5000;"),
            ("fiyatı 1000'den az ürünler", "SELECT * FROM products WHERE price < 1000;"),
            ("1000 liradan ucuz ürünler", "SELECT * FROM products WHERE price < 1000;"),
            ("fiyatı 2000 ile 5000 arası ürünler", "SELECT * FROM products WHERE price BETWEEN 2000 AND 5000;"),
        ])
        
        # WHERE sorguları - Durum bazlı
        self.data.extend([
            ("teslim edilen siparişler", "SELECT * FROM orders WHERE status = 'Teslim Edildi';"),
            ("teslim edilmiş siparişler", "SELECT * FROM orders WHERE status = 'Teslim Edildi';"),
            ("kargodaki siparişler", "SELECT * FROM orders WHERE status = 'Kargoda';"),
            ("kargoda olan siparişler", "SELECT * FROM orders WHERE status = 'Kargoda';"),
            ("hazırlanan siparişler", "SELECT * FROM orders WHERE status = 'Hazırlanıyor';"),
            ("iptal edilen siparişler", "SELECT * FROM orders WHERE status = 'İptal Edildi';"),
            ("iptal siparişler", "SELECT * FROM orders WHERE status = 'İptal Edildi';"),
        ])
        
        # AGGREGATE sorguları - COUNT
        self.data.extend([
            ("toplam müşteri sayısı", "SELECT COUNT(*) FROM customers;"),
            ("kaç müşteri var", "SELECT COUNT(*) FROM customers;"),
            ("müşteri adedi", "SELECT COUNT(*) FROM customers;"),
            ("toplam sipariş sayısı", "SELECT COUNT(*) FROM orders;"),
            ("kaç sipariş var", "SELECT COUNT(*) FROM orders;"),
            ("sipariş adedi", "SELECT COUNT(*) FROM orders;"),
            ("toplam ürün sayısı", "SELECT COUNT(*) FROM products;"),
            ("kaç ürün var", "SELECT COUNT(*) FROM products;"),
            ("ürün adedi", "SELECT COUNT(*) FROM products;"),
            
            # Şehir bazlı sayılar
            ("istanbul'daki müşteri sayısı", "SELECT COUNT(*) FROM customers WHERE city = 'İstanbul';"),
            ("ankara'daki müşteri sayısı", "SELECT COUNT(*) FROM customers WHERE city = 'Ankara';"),
            ("izmir'deki müşteri sayısı", "SELECT COUNT(*) FROM customers WHERE city = 'İzmir';"),
        ])
        
        # AGGREGATE sorguları - AVG
        self.data.extend([
            ("ortalama müşteri yaşı", "SELECT AVG(age) FROM customers;"),
            ("müşterilerin yaş ortalaması", "SELECT AVG(age) FROM customers;"),
            ("ortalama yaş", "SELECT AVG(age) FROM customers;"),
            ("ortalama ürün fiyatı", "SELECT AVG(price) FROM products;"),
            ("ürün fiyat ortalaması", "SELECT AVG(price) FROM products;"),
            ("ortalama sipariş fiyatı", "SELECT AVG(price) FROM orders;"),
            ("sipariş fiyat ortalaması", "SELECT AVG(price) FROM orders;"),
        ])
        
        # AGGREGATE sorguları - SUM
        self.data.extend([
            ("toplam sipariş tutarı", "SELECT SUM(price * quantity) FROM orders;"),
            ("siparişlerin toplamı", "SELECT SUM(price * quantity) FROM orders;"),
            ("toplam ürün fiyatı", "SELECT SUM(price) FROM products;"),
            ("ürünlerin toplam fiyatı", "SELECT SUM(price) FROM products;"),
        ])
        
        # AGGREGATE sorguları - MAX/MIN
        self.data.extend([
            ("en yüksek fiyatlı ürün", "SELECT MAX(price) FROM products;"),
            ("en pahalı ürün", "SELECT MAX(price) FROM products;"),
            ("en ucuz ürün", "SELECT MIN(price) FROM products;"),
            ("en düşük fiyatlı ürün", "SELECT MIN(price) FROM products;"),
            ("en yüksek fiyatlı sipariş", "SELECT MAX(price) FROM orders;"),
            ("en pahalı sipariş", "SELECT MAX(price) FROM orders;"),
            ("en yaşlı müşteri", "SELECT MAX(age) FROM customers;"),
            ("en genç müşteri", "SELECT MIN(age) FROM customers;"),
        ])
        
        # GROUP BY sorguları
        self.data.extend([
            ("şehre göre müşteri sayısı", "SELECT city, COUNT(*) FROM customers GROUP BY city;"),
            ("şehir bazında müşteri sayısı", "SELECT city, COUNT(*) FROM customers GROUP BY city;"),
            ("her şehirdeki müşteri sayısı", "SELECT city, COUNT(*) FROM customers GROUP BY city;"),
            ("ürüne göre sipariş sayısı", "SELECT product, COUNT(*) FROM orders GROUP BY product;"),
            ("ürün bazında sipariş sayısı", "SELECT product, COUNT(*) FROM orders GROUP BY product;"),
            ("her üründen kaç sipariş var", "SELECT product, COUNT(*) FROM orders GROUP BY product;"),
            ("duruma göre sipariş sayısı", "SELECT status, COUNT(*) FROM orders GROUP BY status;"),
            ("sipariş durumlarına göre sayı", "SELECT status, COUNT(*) FROM orders GROUP BY status;"),
            ("kategoriye göre ürün sayısı", "SELECT category, COUNT(*) FROM products GROUP BY category;"),
        ])
        
        # ORDER BY sorguları
        self.data.extend([
            ("en yüksek fiyatlı ürünler", "SELECT * FROM products ORDER BY price DESC;"),
            ("en pahalıdan en ucuza ürünler", "SELECT * FROM products ORDER BY price DESC;"),
            ("en ucuz ürünler", "SELECT * FROM products ORDER BY price ASC;"),
            ("en düşük fiyatlı ürünler", "SELECT * FROM products ORDER BY price ASC;"),
            ("en yaşlı müşteriler", "SELECT * FROM customers ORDER BY age DESC;"),
            ("en genç müşteriler", "SELECT * FROM customers ORDER BY age ASC;"),
            ("en yüksek fiyatlı siparişler", "SELECT * FROM orders ORDER BY price DESC;"),
            ("en düşük fiyatlı siparişler", "SELECT * FROM orders ORDER BY price ASC;"),
        ])
        
        # LIMIT sorguları
        self.data.extend([
            ("ilk 5 müşteri", "SELECT * FROM customers LIMIT 5;"),
            ("ilk 3 müşteri", "SELECT * FROM customers LIMIT 3;"),
            ("en pahalı 3 ürün", "SELECT * FROM products ORDER BY price DESC LIMIT 3;"),
            ("en yüksek fiyatlı ilk 5 sipariş", "SELECT * FROM orders ORDER BY price DESC LIMIT 5;"),
            ("en genç 3 müşteri", "SELECT * FROM customers ORDER BY age ASC LIMIT 3;"),
        ])
        
        # JOIN sorguları
        self.data.extend([
            ("müşterilerin siparişleri", 
             "SELECT c.name, o.* FROM customers c JOIN orders o ON c.id = o.customer_id;"),
            ("müşteri siparişleri", 
             "SELECT c.name, o.* FROM customers c JOIN orders o ON c.id = o.customer_id;"),
            ("hangi müşteri hangi siparişi verdi", 
             "SELECT c.name, o.product FROM customers c JOIN orders o ON c.id = o.customer_id;"),
            ("sipariş veren müşteriler", 
             "SELECT DISTINCT c.name FROM customers c JOIN orders o ON c.id = o.customer_id;"),
            ("siparişi olan müşteriler", 
             "SELECT DISTINCT c.name FROM customers c JOIN orders o ON c.id = o.customer_id;"),
            ("istanbul'daki müşterilerin siparişleri", 
             "SELECT o.* FROM orders o JOIN customers c ON o.customer_id = c.id WHERE c.city = 'İstanbul';"),
        ])
        
        # Kompleks sorgular
        self.data.extend([
            ("en çok sipariş veren müşteri",
             "SELECT c.name, COUNT(o.id) as siparis_sayisi FROM customers c LEFT JOIN orders o ON c.id = o.customer_id GROUP BY c.id ORDER BY siparis_sayisi DESC LIMIT 1;"),
            ("toplam harcama en yüksek müşteri",
             "SELECT c.name, SUM(o.price * o.quantity) as total FROM customers c JOIN orders o ON c.id = o.customer_id GROUP BY c.id ORDER BY total DESC LIMIT 1;"),
            ("siparişi olmayan müşteriler",
             "SELECT c.* FROM customers c LEFT JOIN orders o ON c.id = o.customer_id WHERE o.id IS NULL;"),
            ("her şehirdeki ortalama müşteri yaşı",
             "SELECT city, AVG(age) as ortalama_yas FROM customers GROUP BY city;"),
            ("toplam sipariş tutarı en yüksek şehir",
             "SELECT c.city, SUM(o.price * o.quantity) as total FROM customers c JOIN orders o ON c.id = o.customer_id GROUP BY c.city ORDER BY total DESC LIMIT 1;"),
        ])
    
    def get_data(self) -> List[Tuple[str, str]]:
        """Tüm eğitim verilerini döndür"""
        return self.data
    
    def get_dataframe(self) -> pd.DataFrame:
        """Verileri DataFrame olarak döndür"""
        return pd.DataFrame(self.data, columns=['natural_query', 'sql_query'])
    
    def get_queries_by_type(self, query_type: str) -> List[Tuple[str, str]]:
        """Belirli tipteki sorguları getir"""
        # Basit sınıflandırma
        type_keywords = {
            'select': ['göster', 'listele', 'getir', 'tüm', 'bütün', 'isimleri', 'adları'],
            'where': ['daki', 'deki', 'büyük', 'küçük', 'üstü', 'altı', 'arası'],
            'aggregate': ['toplam', 'ortalama', 'kaç', 'adedi', 'sayısı', 'en yüksek', 'en düşük'],
            'group': ['göre', 'bazında', 'her'],
            'order': ['sırala', 'artan', 'azalan', 'en yüksek', 'en düşük'],
            'limit': ['ilk', 'top'],
            'join': ['siparişleri', 'veren', 'olan']
        }
        
        filtered = []
        keywords = type_keywords.get(query_type, [])
        
        for natural, sql in self.data:
            if any(keyword in natural.lower() for keyword in keywords):
                filtered.append((natural, sql))
        
        return filtered
    
    def save_to_json(self, filename: str = 'training_data.json'):
        """Verileri JSON dosyasına kaydet"""
        data_dict = [
            {'natural_query': n, 'sql_query': s} 
            for n, s in self.data
        ]
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data_dict, f, ensure_ascii=False, indent=2)
        print(f"[SUCCESS] Veriler {filename} dosyasına kaydedildi.")
    
    def load_from_json(self, filename: str = 'training_data.json'):
        """JSON dosyasından verileri yükle"""
        with open(filename, 'r', encoding='utf-8') as f:
            data_dict = json.load(f)
        self.data = [(item['natural_query'], item['sql_query']) for item in data_dict]
        print(f"[SUCCESS] Veriler {filename} dosyasından yüklendi.")
    
    def add_custom_data(self, natural: str, sql: str):
        """Özel veri ekle"""
        self.data.append((natural, sql))
    
    def export_to_csv(self, filename: str = 'training_data.csv'):
        """Verileri CSV olarak dışa aktar"""
        df = self.get_dataframe()
        df.to_csv(filename, index=False, encoding='utf-8')
        print(f"[SUCCESS] Veriler {filename} dosyasına CSV olarak kaydedildi.")
    
    def get_statistics(self) -> Dict:
        """Veri istatistiklerini göster"""
        df = self.get_dataframe()
        
        stats = {
            'total_samples': len(self.data),
            'unique_natural_queries': df['natural_query'].nunique(),
            'unique_sql_queries': df['sql_query'].nunique(),
            'sample_types': {}
        }
        
        # Sorgu tiplerine göre dağılım
        for sql in df['sql_query'].unique():
            if 'COUNT' in sql or 'AVG' in sql or 'SUM' in sql or 'MAX' in sql or 'MIN' in sql:
                if 'GROUP BY' in sql:
                    qtype = 'aggregate_group'
                else:
                    qtype = 'aggregate'
            elif 'JOIN' in sql:
                qtype = 'join'
            elif 'ORDER BY' in sql:
                qtype = 'order'
            elif 'WHERE' in sql:
                qtype = 'where'
            else:
                qtype = 'select'
            
            stats['sample_types'][qtype] = stats['sample_types'].get(qtype, 0) + 1
        
        return stats


# Test ve örnek kullanım
if __name__ == "__main__":
    # Eğitim verilerini oluştur
    trainer = TrainingData()
    
    # İstatistikleri göster
    stats = trainer.get_statistics()
    print("\n[STATS] Eğitim Verisi İstatistikleri:")
    print(f"Toplam örnek sayısı: {stats['total_samples']}")
    print(f"Benzersiz doğal dil sorgusu: {stats['unique_natural_queries']}")
    print(f"Benzersiz SQL sorgusu: {stats['unique_sql_queries']}")
    print("\nSorgu tiplerine göre dağılım:")
    for qtype, count in stats['sample_types'].items():
        print(f"  - {qtype}: {count} örnek")
    
    # Örnek verileri göster
    print("\n[REPORT] Örnek veriler (ilk 5):")
    for i, (natural, sql) in enumerate(trainer.get_data()[:5], 1):
        print(f"{i}. Doğal dil: {natural}")
        print(f"   SQL: {sql}")
        print()
    
    # Verileri kaydet
    trainer.save_to_json('training_data.json')
    trainer.export_to_csv('training_data.csv')
    
    # Belirli tipteki sorguları getir
    print("\n[TEST] 'where' tipindeki sorgu örnekleri:")
    where_queries = trainer.get_queries_by_type('where')
    for natural, sql in where_queries[:3]:
        print(f"  - {natural} -> {sql}")
