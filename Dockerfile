# Dockerfile
FROM python:3.11-slim-bullseye

LABEL maintainer="Soufiane" \
    version="6.0.0" \
    description="Cisco Auditor Pro - Enterprise Captive Portal Security Auditor"

# تحديث النظام وتثبيت المتطلبات
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# إنشاء مستخدم غير root (أفضل ممارسات الأمان)
RUN useradd -m -s /bin/bash auditor

# تعيين مجلد العمل
WORKDIR /app

# نسخ متطلبات Python
COPY requirements.txt .

# تثبيت المكتبات (مع حذف الـ cache لتقليل حجم الصورة)
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# نسخ الكود
COPY . .

# إنشاء المجلدات المطلوبة
RUN mkdir -p reports && \
    chown -R auditor:auditor /app

# استخدام المستخدم غير root
USER auditor

# المتغيرات البيئية
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# نقطة الدخول
ENTRYPOINT ["python", "main.py"]
CMD []
