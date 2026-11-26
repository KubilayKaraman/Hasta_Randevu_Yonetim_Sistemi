# Hasta Randevu Yönetim Sistemi

Bu proje, hastaların sisteme kayıt olabildiği, poliklinik randevusu alabildiği ve randevularını iptal edebildiği bir Flask tabanlı web uygulamasıdır. 

## Özellikler
- Şifrelerin güvenli şekilde hash'lenerek saklanması (Werkzeug).
- Aynı TC Kimlik numarası ile çift kaydın engellenmesi.
- SQLite tabanlı ilişkisel veritabanı yapısı (Hasta ve Randevu tabloları).

## Kurulum
1. Gerekli kütüphaneleri yükleyin: `pip install -r requirements.txt`
2. Uygulamayı başlatın: `python app.py`
3. Tarayıcıda `http://127.0.0.1:5000` adresine gidin.