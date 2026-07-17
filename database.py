from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

class DatabaseConnection:
    def __init__(self):
        # Örnek veritabanı - SQLite kullanıyoruz
        self.database_url = os.getenv('DATABASE_URL', 'sqlite:///sample.db')
        self.engine = create_engine(self.database_url)
        self.Session = sessionmaker(bind=self.engine)
    
    def get_session(self):
        return self.Session()
    
    def execute_query(self, query):
        """SQL sorgusunu çalıştır"""
        session = self.get_session()
        try:
            result = session.execute(text(query))
            session.commit()
            # Sonuçları formatla
            if result.returns_rows:
                columns = list(result.keys())
                rows = [list(row) for row in result.fetchall()]
                return {'columns': columns, 'rows': rows, 'success': True}
            else:
                return {'success': True, 'message': 'Sorgu başarıyla çalıştırıldı'}
        except Exception as e:
            session.rollback()
            return {'success': False, 'error': str(e)}
        finally:
            session.close()

# Örnek veritabanı oluştur
def create_sample_database():
    """Örnek veritabanı oluştur"""
    db = DatabaseConnection()
    session = db.get_session()
    
    # Eski tabloları temizle
    session.execute(text("DROP TABLE IF EXISTS orders;"))
    session.execute(text("DROP TABLE IF EXISTS customers;"))
    session.execute(text("DROP TABLE IF EXISTS products;"))
    
    # Tabloları oluştur
    session.execute(text("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            phone TEXT,
            city TEXT,
            age INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """))
    
    session.execute(text("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            product TEXT,
            quantity INTEGER,
            price REAL,
            order_date DATE,
            status TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    """))
    
    session.execute(text("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            category TEXT,
            price REAL,
            stock INTEGER
        )
    """))
    
    # 40 Müşteri ekle
    session.execute(text("""
        INSERT OR IGNORE INTO customers (name, email, phone, city, age) VALUES
        ('Ahmet Yılmaz', 'ahmet@email.com', '555-1234', 'İstanbul', 32),
        ('Ayşe Demir', 'ayse@email.com', '555-5678', 'Ankara', 28),
        ('Mehmet Kaya', 'mehmet@email.com', '555-9012', 'İzmir', 45),
        ('Fatma Şahin', 'fatma@email.com', '555-3456', 'Bursa', 35),
        ('Ali Öztürk', 'ali@email.com', '555-7890', 'Antalya', 29),
        ('Zeynep Çelik', 'zeynep@email.com', '555-0123', 'Eskişehir', 24),
        ('Mustafa Yıldız', 'mustafa@email.com', '555-4567', 'Adana', 52),
        ('Emine Koç', 'emine@email.com', '555-8901', 'Konya', 41),
        ('Hüseyin Özdemir', 'huseyin@email.com', '555-2345', 'Trabzon', 38),
        ('Hatice Aydın', 'hatice@email.com', '555-6789', 'Gaziantep', 31),
        ('Ömer Arslan', 'omer@email.com', '555-3412', 'Kocaeli', 36),
        ('İrem Polat', 'irem@email.com', '555-7823', 'Mersin', 27),
        ('Can Yurtseven', 'can@email.com', '555-9034', 'Diyarbakır', 33),
        ('Selin Yılmaz', 'selin@email.com', '555-1245', 'Samsun', 22),
        ('Burak Şen', 'burak@email.com', '555-5656', 'Denizli', 47),
        ('Merve Çetin', 'merve@email.com', '555-9078', 'Sakarya', 26),
        ('Serkan Kurt', 'serkan@email.com', '555-3489', 'Muğla', 50),
        ('Aslıhan Kara', 'aslihan@email.com', '555-7812', 'Kayseri', 39),
        ('Gökhan Bulut', 'gokhan@email.com', '555-9056', 'Sivas', 43),
        ('Büşra Şimşek', 'busra@email.com', '555-3478', 'Şanlıurfa', 25),
        ('Hakan Demir', 'hakan@email.com', '555-7845', 'Balıkesir', 30),
        ('Pelin Aksoy', 'pelin@email.com', '555-9089', 'Çanakkale', 23),
        ('Yusuf Can', 'yusuf@email.com', '555-1278', 'Rize', 55),
        ('Elif Kaya', 'elif@email.com', '555-5690', 'Ordu', 34),
        ('Murat Yıldırım', 'murat@email.com', '555-9023', 'Giresun', 48),
        ('Seda Güler', 'seda@email.com', '555-3401', 'Manisa', 29),
        ('Cem Uzun', 'cem@email.com', '555-7834', 'Aydın', 37),
        ('Gizem Yılmaz', 'gizem@email.com', '555-9090', 'Tekirdağ', 31),
        ('Furkan Ak', 'furkan@email.com', '555-1290', 'Edirne', 26),
        ('Buse Karaca', 'buse@email.com', '555-5612', 'Kars', 28),
        ('Tarık Solak', 'tarik@email.com', '555-9011', 'Çorum', 42),
        ('Nihan Kılıç', 'nihan@email.com', '555-3422', 'Amasya', 35),
        ('Tolga Genç', 'tolga@email.com', '555-7899', 'Sinop', 33),
        ('Duygu Avcı', 'duygu@email.com', '555-9088', 'Zonguldak', 29),
        ('Sinan Efe', 'sinan@email.com', '555-1211', 'Bolu', 45),
        ('Ebru Tan', 'ebru@email.com', '555-5622', 'Yalova', 27),
        ('Kerem Yıldız', 'kerem@email.com', '555-9033', 'Kırklareli', 31),
        ('Melis Aslan', 'melis@email.com', '555-3444', 'Bartın', 24),
        ('Onur Tekin', 'onur@email.com', '555-7855', 'Karabük', 36),
        ('Damla Yılmaz', 'damla@email.com', '555-9066', 'Düzce', 30)
    """))
    
    # 15 Ürün ekle
    session.execute(text("""
        INSERT OR IGNORE INTO products (name, category, price, stock) VALUES
        ('Laptop', 'Elektronik', 25000.0, 15),
        ('Telefon', 'Elektronik', 18000.0, 25),
        ('Kulaklık', 'Aksesuar', 1500.0, 50),
        ('Akıllı Saat', 'Aksesuar', 4500.0, 30),
        ('Tablet', 'Elektronik', 8500.0, 20),
        ('Klavye', 'Aksesuar', 1200.0, 40),
        ('Mouse', 'Aksesuar', 800.0, 45),
        ('Monitör', 'Elektronik', 6500.0, 10),
        ('Hoparlör', 'Aksesuar', 2200.0, 15),
        ('Yazıcı', 'Ofis', 5500.0, 8),
        ('Kahve Makinesi', 'Ev Aletleri', 4500.0, 12),
        ('Çalışma Masası', 'Ofis', 3500.0, 0),
        ('Ofis Koltuğu', 'Ofis', 2800.0, 6),
        ('Taşınabilir Disk', 'Elektronik', 1800.0, 35),
        ('Şarj Cihazı', 'Aksesuar', 600.0, 100)
    """))
    
    # 30 Sipariş ekle
    session.execute(text("""
        INSERT OR IGNORE INTO orders (customer_id, product, quantity, price, order_date, status) VALUES
        (1, 'Laptop', 1, 25000.0, '2024-01-15', 'Teslim Edildi'),
        (2, 'Telefon', 2, 18000.0, '2024-01-20', 'Kargoda'),
        (3, 'Tablet', 1, 8500.0, '2024-02-05', 'Teslim Edildi'),
        (4, 'Akıllı Saat', 1, 4500.0, '2024-02-10', 'İptal Edildi'),
        (5, 'Kulaklık', 3, 1500.0, '2024-02-12', 'Teslim Edildi'),
        (6, 'Laptop', 1, 25000.0, '2024-02-14', 'Kargoda'),
        (7, 'Monitör', 1, 6500.0, '2024-02-18', 'Hazırlanıyor'),
        (8, 'Klavye', 1, 1200.0, '2024-02-20', 'Teslim Edildi'),
        (9, 'Mouse', 2, 800.0, '2024-02-22', 'Teslim Edildi'),
        (10, 'Yazıcı', 1, 5500.0, '2024-02-24', 'Kargoda'),
        (11, 'Taşınabilir Disk', 1, 1800.0, '2024-03-01', 'Teslim Edildi'),
        (12, 'Şarj Cihazı', 2, 600.0, '2024-03-03', 'Hazırlanıyor'),
        (13, 'Kahve Makinesi', 1, 4500.0, '2024-03-05', 'Teslim Edildi'),
        (14, 'Ofis Koltuğu', 1, 2800.0, '2024-03-08', 'Teslim Edildi'),
        (15, 'Laptop', 1, 25000.0, '2024-03-10', 'İptal Edildi'),
        (16, 'Telefon', 1, 18000.0, '2024-03-12', 'Kargoda'),
        (17, 'Tablet', 2, 8500.0, '2024-03-14', 'Teslim Edildi'),
        (18, 'Akıllı Saat', 1, 4500.0, '2024-03-16', 'Teslim Edildi'),
        (19, 'Kulaklık', 1, 1500.0, '2024-03-18', 'Hazırlanıyor'),
        (20, 'Hoparlör', 1, 2200.0, '2024-03-20', 'Teslim Edildi'),
        (21, 'Laptop', 1, 25000.0, '2024-03-22', 'Kargoda'),
        (22, 'Mouse', 1, 800.0, '2024-03-24', 'Teslim Edildi'),
        (23, 'Klavye', 1, 1200.0, '2024-03-26', 'İptal Edildi'),
        (24, 'Monitör', 1, 6500.0, '2024-03-28', 'Teslim Edildi'),
        (25, 'Taşınabilir Disk', 2, 1800.0, '2024-03-30', 'Teslim Edildi'),
        (26, 'Şarj Cihazı', 1, 600.0, '2024-04-01', 'Hazırlanıyor'),
        (27, 'Telefon', 1, 18000.0, '2024-04-03', 'Teslim Edildi'),
        (28, 'Tablet', 1, 8500.0, '2024-04-05', 'Kargoda'),
        (29, 'Hoparlör', 2, 2200.0, '2024-04-08', 'Teslim Edildi'),
        (30, 'Kahve Makinesi', 1, 4500.0, '2024-04-10', 'Teslim Edildi')
    """))
    
    session.commit()
    session.close()
    print("[SUCCESS] Örnek veritabanı oluşturuldu!")

if __name__ == "__main__":
    create_sample_database()