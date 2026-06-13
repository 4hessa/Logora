<<<<<<< HEAD
# 🐒 Logora

**محرك بحث متخصص للأخطاء التقنية يوفر التشخيص السريع والحلول الفعالة**

---

## ما هو Logora؟

Logora أداة بحث تقني تأخذ رسالة خطأ كمدخل وتعيد فوراً:

- سبب الخطأ المحتمل
- المكون المسؤول عنه
- خطوات التشخيص
- الحل المقترح

---

## أمثلة على المدخلات

```
ModuleNotFoundError: No module named 'torch'
CUDA out of memory
Connection refused
fatal: not a git repository
```

---

## التصنيفات المدعومة

| التصنيف | الأخطاء |
|---------|---------|
| Python | أخطاء وقت التشغيل، المكتبات، PyTorch |
| Linux | الأوامر، الصلاحيات، الشبكة |
| CUDA | GPU، الذاكرة، التعريفات |
| Git | المستودعات، التعارضات، المصادقة |
| Docker | الحاويات، الشبكة، الصور |

---

## تشغيل المشروع محلياً

```bash
# استنساخ المستودع
git clone https://github.com/4HESSA/logora.git
cd logora

# تفعيل البيئة
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

# تشغيل التطبيق
python app.py
```

ثم افتح المتصفح على `http://localhost:5000`

---

## هيكل المشروع

```
logora/
├── app.py            # الخادم والواجهة
├── errors_db.json    # قاعدة بيانات 100 خطأ
├── requirements.txt  # المتطلبات
└── README.md
```

---

## المرحلة القادمة

تدريب نموذج لغوي صغير على هذه البيانات لتحسين دقة البحث وتوليد إجابات أكثر ذكاءً.

---

## المطورة

**Hessa** — طالبة ذكاء اصطناعي
=======
# Logora
محرك بحث متخصص للأخطاء التقنية يوفر التشخيص السريع والحلول الفعالة. A specialized search engine for technical errors that provides rapid diagnosis and effective solutions.
>>>>>>> 0734a334e8e62ed2451ddb6edd73d15e2031b88e
