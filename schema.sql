-- Trainers Table
CREATE TABLE IF NOT EXISTS trainers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    specialty TEXT,
    phone TEXT,
    email TEXT UNIQUE
);

-- Packages Table
CREATE TABLE IF NOT EXISTS packages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    duration_months INTEGER NOT NULL,
    price REAL NOT NULL,
    description TEXT
);

-- Members Table
CREATE TABLE IF NOT EXISTS members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE,
    phone TEXT,
    gender TEXT,
    birth_date DATE,
    trainer_id INTEGER,
    package_id INTEGER,
    join_date DATE DEFAULT CURRENT_DATE,
    end_date DATE,
    FOREIGN KEY (trainer_id) REFERENCES trainers (id) ON DELETE SET NULL,
    FOREIGN KEY (package_id) REFERENCES packages (id) ON DELETE SET NULL
);

-- Member Stats Table
CREATE TABLE IF NOT EXISTS member_stats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    member_id INTEGER NOT NULL UNIQUE,
    steps INTEGER DEFAULT 3500,
    water REAL DEFAULT 2.25,
    calories INTEGER DEFAULT 1500,
    heart_rate INTEGER DEFAULT 110,
    FOREIGN KEY (member_id) REFERENCES members (id) ON DELETE CASCADE
);

-- Payments Table
CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    member_id INTEGER NOT NULL,
    amount REAL NOT NULL,
    payment_date DATE DEFAULT CURRENT_DATE,
    payment_method TEXT,
    FOREIGN KEY (member_id) REFERENCES members (id) ON DELETE CASCADE
);

-- Initial Data
INSERT INTO trainers (name, specialty, phone, email) VALUES 
('Ahmet Yılmaz', 'Bodybuilding', '0555 111 2233', 'ahmet@gym.com'),
('Ayşe Kaya', 'Yoga', '0555 222 3344', 'ayse@gym.com'),
('Mehmet Demir', 'Crossfit', '0555 333 4455', 'mehmet@gym.com'),
('Fatma Çelik', 'Pilates', '0555 444 5566', 'fatma@gym.com'),
('Can Özkan', 'Boxing', '0555 555 6677', 'can@gym.com');

INSERT INTO packages (name, duration_months, price, description) VALUES 
('Aylık Standart', 1, 500, 'Tüm ekipman kullanımı dahil'),
('3 Aylık Bronz', 3, 1350, 'Ekonomik paket'),
('6 Aylık Gümüş', 6, 2500, 'Özel indirimli paket'),
('Yıllık Altın', 12, 4500, 'En avantajlı yıllık paket'),
('VIP Paket', 1, 1000, 'Özel hoca eşliğinde');
