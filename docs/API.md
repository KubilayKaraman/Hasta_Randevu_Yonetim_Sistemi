# API ve Rota Dokümantasyonu

Bu belge, **Hasta Randevu Yönetim Sistemi** Flask uygulamasındaki mevcut web rotalarını, HTTP metotlarını, veritabanı tablolarını ve beklenen yanıtları özetler.

**Yerel Temel Adres (Base URL):** `http://127.0.0.1:5000`

---

## Rotalar (Endpoints)

| Metot | Yol (Endpoint) | Açıklama | Durum |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Ana sayfayı (`index.html`) döndürür. | Aktif |
| `GET` | `/register` | Hasta kayıt formunu (`register.html`) gösterir. | Aktif |
| `POST` | `/register` | Yeni hasta kaydı oluşturur, şifreyi hashleyerek kaydeder. | Aktif |
| `POST` | `/randevu_al` | Randevu alma işlemi için metin yanıtı döndürür. | Temel / Taslak |
| `POST` | `/randevu_iptal/<int:randevu_id>` | Belirtilen `randevu_id` için iptal mesajı döndürür. | Temel / Taslak |
| `GET` | `/login` | Kullanıcı girişi sayfası taslak mesajını döndürür. | Taslak |
| `GET` | `/hata-test` | Sentry entegrasyonunu doğrulamak için `ZeroDivisionError` tetikler. | Test / İzleme |

---

## Rota Detayları

### 1. Ana Sayfa
* **İstek:** `GET /`
* **Yanıt:** `200 OK` — `templates/index.html` HTML sayfası.

### 2. Hasta Kayıt Formu ve Kayıt İşlemi
* **Form Görüntüleme:** `GET /register` -> `200 OK` (`templates/register.html`)
* **Kayıt Gönderimi:** `POST /register` (`application/x-www-form-urlencoded`)

| Form Alanı | Tip | Zorunluluk | Açıklama |
| :--- | :--- | :--- | :--- |
| `tc_kimlik` | string (en fazla 11 karakter) | Evet | Benzersiz olmalıdır; aynı TC ile ikinci kayıt engellenir. |
| `ad_soyad` | string (en fazla 100 karakter) | Evet | Hastanın adı ve soyadı. |
| `telefon` | string (en fazla 15 karakter) | Evet | İletişim numarası. |
| `sifre` | string | Evet | `werkzeug.security.generate_password_hash` ile hashlenerek saklanır. |

* **Yanıtlar:**
  * **Başarılı kayıt:** Flash mesajı (`success`: `"Kayıt başarıyla oluşturuldu."`) ile `/` rotasına yönlendirme (`302`).
  * **Mükerrer TC:** Flash mesajı (`danger`: `"Bu TC ile sistemde zaten kaydınız bulunmaktadır!"`) ile `/register` rotasına yönlendirme (`302`).

### 3. Randevu Alma *(Temel / Taslak)*
* **İstek:** `POST /randevu_al`
* **Yanıt:** `200 OK` — `"Randevu alma işlemi başarıyla gerçekleşti."`

### 4. Randevu İptal *(Temel / Taslak)*
* **İstek:** `POST /randevu_iptal/<int:randevu_id>`
* **Parametre:** `randevu_id` (integer, yol parametresi)
* **Yanıt:** `200 OK` — `"Randevu <randevu_id> iptal edildi."`

### 5. Kullanıcı Girişi *(Taslak)*
* **İstek:** `GET /login`
* **Yanıt:** `200 OK` — `"Kullanıcı Giriş Sayfası Yapım Aşamasında..."`

### 6. Sentry Hata Testi *(Geliştirme / Doğrulama)*
* **İstek:** `GET /hata-test`
* **Yanıt:** `500 Internal Server Error` (`1 / 0` işlemiyle `ZeroDivisionError` üretir ve `SENTRY_DSN` tanımlıysa hatayı Sentry paneline gönderir.)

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