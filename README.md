# بقالة العامري - نظام نقاط البيع

نظام نقاط بيع سطح مكتب لمتجر بقالة صغير. يعمل محلياً دون اتصال بالإنترنت.

## المتطلبات

- Python 3.12 أو أحدث
- Windows / Linux / macOS

## التثبيت

```bash
# إنشاء بيئة افتراضية (موصى به)
python -m venv venv

# تفعيل البيئة الافتراضية
# Windows:
venv\Scripts\activate

# Linux/macOS:
source venv/bin/activate

# تثبيت المتطلبات
pip install -r requirements.txt
```

## التشغيل

```bash
python main.py
```

## تهيئة قاعدة البيانات والبيانات الأولية

```bash
# إنشاء الجداول فقط
python scripts/init_db.py

# إنشاء الجداول + إدخال البيانات الأولية (مالك، كاشير، وحدات، إلخ)
python scripts/init_db.py --seed
```

**بيانات الدخول الافتراضية:**
- مالك: `owner` / `owner123`
- كاشير: `cashier` / `cashier123`

**بعد ترقية نظام المصادقة (bcrypt):** إذا كانت قاعدة البيانات تحتوي على مستخدمين قديمين، نفّذ:
```bash
python scripts/init_db.py --update-passwords
```

## هيكل المشروع

```
Alamery_System_Store/
├── config/              # الإعدادات
│   └── settings.py
├── src/
│   ├── core/            # قاعدة البيانات والكلاسات الأساسية
│   │   ├── base.py      # SQLAlchemy Base
│   │   └── database.py  # اتصال قاعدة البيانات
│   ├── models/          # نماذج SQLAlchemy (للتوسع)
│   ├── repositories/    # طبقة الوصول للبيانات (للتوسع)
│   ├── services/        # منطق الأعمال (للتوسع)
│   └── ui/              # واجهة المستخدم
│       ├── login_window.py
│       └── dashboard.py
├── data/                # قاعدة البيانات (تُنشأ تلقائياً)
├── main.py              # نقطة الدخول
├── requirements.txt
└── README.md
```

## الوحدات المخططة (مراحل مستقبلية)

- المبيعات (POS)
- المخزون
- ديون العملاء
- الموردون
- المشتريات
- المرتجعات
- المصروفات
- ورديات الكاشير
- التقارير
- طباعة الإيصالات الحرارية
- صلاحيات المستخدمين
- النسخ الاحتياطي عند الإغلاق

## الرخصة

للاستخدام الداخلي - بقالة العامري
