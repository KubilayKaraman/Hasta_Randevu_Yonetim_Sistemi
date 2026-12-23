# API ve Rota Dokümantasyonu

Bu belge, **PenguinRandevu (Hasta Randevu Yönetim Sistemi)** Flask uygulamasındaki mevcut web rotalarını, HTTP metotlarını, veritabanı tablolarını ve beklenen yanıtları özetler.

**Yerel Temel Adres (Base URL):** `http://127.0.0.1:5000`

---

## Rotalar (Endpoints)

| Metot | Yol (Endpoint) | Açıklama | Durum |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Ana sayfayı (`index.html`) döndürür. | Aktif |
| `GET` | `/register` | Hasta kayıt formunu (`register.html`) gösterir. | Aktif |
| `POST` | `/register` | Yeni hasta kaydı oluşturur, şifreyi hashleyerek kaydeder. | Aktif |
| `GET`, `POST` | `/login` | TC Kimlik No ve şifre ile oturum açar, `/panel` sayfasına yönlendirir. | Aktif |
| `GET` | `/logout` | Hasta oturumunu sonlandırır ve `/login` sayfasına yönlendirir. | Aktif |
| `GET` | `/panel` | Oturum korumalı takvim, saat slotları ve randevu listesi (`panel.html`). | Aktif |
| `POST` | `/randevu_al` | Geçmiş tarih/saat ve çakışma kontrollü randevu oluşturur. | Aktif |
| `POST` | `/randevu_iptal/<int:randevu_id>` | Oturumdaki hastanın kendi randevusunu iptal eder. | Aktif |
| `GET`, `POST` | `/admin/login` | `.env` içindeki `ADMIN_PASSWORD` ile yönetici girişi yapar. | Aktif |
| `GET` | `/admin` | Kayıtlı hastaları ve tüm randevuları listeler (`admin.html`). | Aktif |
| `POST` | `/admin/hasta_sil/<int:hasta_id>` | Seçili hastayı ve bağlı randevularını siler. | Aktif |
| `POST` | `/admin/randevu_sil/<int:randevu_id>` | Seçili randevuyu siler. | Aktif |
| `GET` | `/admin/logout` | Yönetici oturumunu kapatır. | Aktif |
| `GET` | `/hata-test` | Sentry entegrasyonunu doğrulamak için `ZeroDivisionError` tetikler. | Test / İzleme |

---

## Rota Detayları

### 1. Ana Sayfa
- **İstek:** `GET /`
- **Yanıt:** `200 OK` — `templates/index.html` HTML sayfası.

### 2. Hasta Kayıt Formu ve Kayıt İşlemi
- **Form Görüntüleme:** `GET /register` -> `200 OK` (`templates/register.html`)
- **Kayıt Gönderimi:** `POST /register` (`application/x-www-form-urlencoded`)

| Form Alanı | Tip | Zorunluluk | Açıklama |
| :--- | :--- | :--- | :--- |
| `tc_kimlik` | string (en fazla 11 karakter) | Evet | Benzersiz olmalıdır; aynı TC ile ikinci kayıt engellenir. |
| `ad_soyad` | string (en fazla 100 karakter) | Evet | Hastanın adı ve soyadı. |
| `telefon` | string (en fazla 15 karakter) | Evet | İletişim numarası. |
| `sifre` | string | Evet | `werkzeug.security.generate_password_hash` ile hashlenerek saklanır. |

- **Yanıtlar:**
  - **Başarılı kayıt:** Flash mesajı (`success`: `"Kayıt başarıyla oluşturuldu. Giriş yapabilirsiniz."`) ile `/login` rotasına yönlendirme (`302`).
  - **Mükerrer TC:** Flash mesajı (`danger`: `"Bu TC ile sistemde zaten kaydınız bulunmaktadır!"`) ile `/register` rotasına yönlendirme (`302`).

### 3. Kullanıcı Girişi ve Çıkışı
- **Giriş Formu:** `GET /login` -> `200 OK` (`templates/login.html`, oturum açıksa `/panel` yönlendirmesi `302`)
- **Giriş Gönderimi:** `POST /login` (`tc_kimlik`, `sifre`) -> Başarılıysa oturum açıp `/panel` yönlendirmesi (`302`), hatalıysa `danger` flash mesajı ile `/login`.
- **Çıkış:** `GET /logout` -> Oturumu temizler ve `/login` yönlendirmesi (`302`).

### 4. Randevu Paneli
- **İstek:** `GET /panel` (oturum gerekli; giriş yapılmadıysa `/login` yönlendirmesi `302`)
- **Yanıt:** `200 OK` — `templates/panel.html` (aylık takvim, bölüm/tarih/saat slotları, geçmiş saat kilidi ve randevu tablosu).

### 5. Randevu Alma
- **İstek:** `POST /randevu_al` (`bolum`, `tarih`, `saat`)
- **Kontroller:** Oturum kontrolü, geçerli bölüm/saat listesi, geçmiş tarih ve bugünkü geçmiş saat engeli, bölüm/tarih/saat doluluk kontrolü ve kullanıcının kendi saat çakışması.
- **Yanıt:** Flash mesajı ile `/panel` yönlendirmesi (`302`).

### 6. Randevu İptal
- **İstek:** `POST /randevu_iptal/<int:randevu_id>`
- **Parametre:** `randevu_id` (integer, yol parametresi)
- **Kontroller:** Yalnızca oturumdaki hastaya ait randevu silinebilir.
- **Yanıt:** Flash mesajı (`"Randevu #<id> iptal edildi."`) ile `/panel` yönlendirmesi (`302`).

### 7. Yönetici Paneli (`/admin`)
- **Giriş:** `GET`, `POST /admin/login` (`sifre` alanı `.env` içindeki `ADMIN_PASSWORD` ile sabit zamanlı karşılaştırılır).
- **Panel:** `GET /admin` -> `200 OK` (`templates/admin.html`, kayıtlı hastalar ve tüm randevular).
- **Hasta Silme:** `POST /admin/hasta_sil/<int:hasta_id>` -> Hastayı ve bağlı randevularını siler, `/admin` yönlendirmesi (`302`).
- **Randevu Silme:** `POST /admin/randevu_sil/<int:randevu_id>` -> Randevuyu siler, `/admin` yönlendirmesi (`302`).
- **Çıkış:** `GET /admin/logout` -> Yönetici oturumunu kapatır, `/admin/login` yönlendirmesi (`302`).

### 8. Sentry Hata Testi *(Geliştirme / Doğrulama)*
- **İstek:** `GET /hata-test`
- **Yanıt:** `500 Internal Server Error` (`1 / 0` işlemiyle `ZeroDivisionError` üretir ve `SENTRY_DSN` tanımlıysa hatayı Sentry paneline gönderir.)

> **Not:** `/hata-test` rotası demo ve doğrulama amaçlıdır; gerçek üretim ortamına geçişte kaldırılması önerilir.

---

## Veritabanı Şeması (SQLite — `randevu.db`)

Veritabanı tabloları **Flask-SQLAlchemy** modelleriyle tanımlanır ve **Flask-Migrate** (`migrations/`) ile versiyonlanır.

### `hasta` Tablosu
| Sütun | Tip | Kısıtlama |
| :--- | :--- | :--- |
| `id` | Integer | Primary Key |
| `tc_kimlik` | String(11) | Unique, Not Null |
| `ad_soyad` | String(100) | Not Null |
| `telefon` | String(15) | Not Null |
| `sifre_hash` | String(256) | Not Null |

### `randevu` Tablosu
| Sütun | Tip | Kısıtlama |
| :--- | :--- | :--- |
| `id` | Integer | Primary Key |
| `hasta_id` | Integer | Foreign Key (`hasta.id`), Not Null |
| `tarih` | String(10) | Not Null |
| `saat` | String(5) | Not Null |
| `bolum` | String(50) | Not Null |