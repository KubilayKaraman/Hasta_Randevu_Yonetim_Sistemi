# Hasta Randevu Yönetim Sistemi

Hastaların sisteme kayıt olabildiği ve poliklinik randevu süreçlerinin temel rotalarını barındıran, uçtan uca **DevOps** pratikleriyle (CI pipeline, konteynerizasyon, kod kalitesi, güvenlik taraması, migrasyon, yük testi ve otomatik hata izleme) geliştirilmiş Flask tabanlı web uygulamasıdır.

> Ayrıntılı rota ve veritabanı şeması için [`docs/API.md`](docs/API.md) dosyasına göz atabilirsiniz.

---

## Kullanılan Teknolojiler ve DevOps Araçları

* **Web & Backend:** Python, Flask (`3.0.0`), Flask-SQLAlchemy (`3.1.1`), Werkzeug (`3.0.0`), HTML/CSS
* **Veritabanı & Migrasyon:** SQLite (`randevu.db`), Flask-Migrate (`migrations/`)
* **Versiyon Kontrolü:** Git & GitHub (Branching & Pull Request akışı)
* **CI Pipeline:** GitHub Actions (`.github/workflows/ci.yaml`)
* **Otomatik Test:** pytest (`7.4.3`, `test_app.py`)
* **Kod Kalitesi (Linting):** Flake8 (PEP 8 uyumu)
* **Güvenlik (DevSecOps):** Bandit (SAST taraması), `python-dotenv`, `.env` & `.gitignore` ile gizli veri yönetimi
* **Yük ve Performans Testi:** Locust (`locustfile.py`)
* **Konteynerizasyon & Dağıtım:** Docker (`Dockerfile`), Docker Hub (`kubilaykaraman/hasta-randevu-app:latest`)
* **İzleme & Hata Takibi:** Sentry (`sentry-sdk[flask]`, Error monitoring), `docker logs`, `docker stats`

---

## Proje Dosya Yapısı

```text
devops proje/
├── .github/workflows/
│   └── ci.yaml              # GitHub Actions CI iş akışı
├── docs/
│   └── API.md               # Rota ve veritabanı dokümantasyonu
├── migrations/              # Flask-Migrate veritabanı versiyon dosyaları
├── templates/
│   ├── index.html           # Ana sayfa arayüzü
│   └── register.html        # Hasta kayıt arayüzü
├── .env.example             # Örnek ortam değişkenleri şablonu
├── .gitignore               # .env gibi hassas dosyaları Git dışında tutar
├── app.py                   # Ana Flask uygulaması ve modeller
├── Dockerfile               # Konteyner imaj tanımı
├── locustfile.py            # Locust yük testi senaryosu
├── README.md                # Proje dokümantasyonu
├── requirements.txt         # Uygulama bağımlılıkları
└── test_app.py              # pytest birim testi
```

---

## Kurulum ve Çalıştırma

### Seçenek 1: Docker ile Çalıştırma (Önerilen)

Docker Hub'daki hazır imajı tek komutla başlatabilirsiniz:

```bash
docker run -d -p 5000:5000 --name randevu-app kubilaykaraman/hasta-randevu-app:latest
```

* Uygulama adresi: `http://localhost:5000`
* Logları izleme: `docker logs randevu-app`
* Kaynak tüketimini izleme: `docker stats randevu-app`

### Seçenek 2: Yerel Ortamda Çalıştırma (Python)

1. **Depoyu klonlayın:**
   ```bash
   git clone [https://github.com/KubilayKaraman/Hasta_Randevu_Yonetim_Sistemi.git](https://github.com/KubilayKaraman/Hasta_Randevu_Yonetim_Sistemi.git)
   cd Hasta_Randevu_Yonetim_Sistemi
   ```

2. **Bağımlılıkları yükleyin:**
   ```bash
   pip install -r requirements.txt
   ```
   *(Windows ortamında `py -m pip install -r requirements.txt` kullanabilirsiniz.)*

3. **Ortam değişkenlerini ayarlayın:**
   `.env.example` dosyasını `.env` olarak kopyalayıp kendi değerlerinizi girin:
   ```text
   SECRET_KEY=buraya_guclu_bir_gizli_anahtar_yazin
   SENTRY_DSN=[https://ORNEK_KEY@o000000.ingest.de.sentry.io/0000000](https://ORNEK_KEY@o000000.ingest.de.sentry.io/0000000)
   ```
   *(Not: `SENTRY_DSN` boş bırakılırsa Sentry hata gönderimi devre dışı kalır ve uygulama normal çalışmaya devam eder.)*

4. **Veritabanı migrasyonlarını uygulayın (ilk kurulum veya güncellemede):**
   ```bash
   flask db upgrade
   ```

5. **Uygulamayı başlatın:**
   ```bash
   python app.py
   ```
   *(Windows ortamında `py app.py` çalıştırabilirsiniz.)*
   Tarayıcıda `http://127.0.0.1:5000` adresini açın.

---

## Test, Kod Kalitesi ve Güvenlik Kontrolleri

* **Birim Testleri (pytest):**
  ```bash
  pytest
  ```
* **PEP 8 Kod Kalitesi Kontrolü (Flake8):**
  ```bash
  flake8 app.py
  ```
* **Statik Güvenlik Taraması (Bandit):**
  ```bash
  bandit -r app.py
  ```
  Son yerel taramada tüm önem seviyelerinde (`Low`, `Medium`, `High`, `Undefined`) **`0`** bulgu raporlanmıştır.

---

## Yük ve Performans Testi (Locust)

Testi yerel ortamda çalıştırmak için uygulama çalışırken ikinci bir terminalde:

```bash
locust
```

Ardından `http://localhost:8089` arayüzünden hedef host olarak `http://127.0.0.1:5000` seçilebilir.

**Kayıtlı Test Özeti (`/`, `/register`, `/login`):**
| Metrik | Sonuç |
| :--- | :--- |
| Eşzamanlı kullanıcı | 50 (saniyede +5 artış) |
| Toplam istek | 421 |
| Hata oranı | %0 |
| Ortalama yanıt süresi | 3.22 ms |
| Maksimum yanıt süresi | 19 ms |
| Ortalama RPS | ~25 istek/sn |

---

## Hata İzleme (Sentry)

Uygulama `sentry-sdk[flask]` ve `FlaskIntegration` ile yapılandırılmıştır. `SENTRY_DSN` değeri yalnızca `.env` ortam değişkeninden okunur ve kod deposuna eklenmez.

* Kurulumu yerel ortamda doğrulamak için uygulama çalışırken `http://127.0.0.1:5000/hata-test` adresine gidilebilir (`500 Internal Server Error` üretir).
* Tetiklenen `ZeroDivisionError` olayı Sentry **Issues** panelinde otomatik olarak kayıt altına alınır.

---

## Uygulanan DevOps Aşamaları

| Görev | İçerik |
| :--- | :--- |
| Task 1–2 | Proje kurulumu, SQLite tabloları (`Hasta`, `Randevu`), kayıt ve temel rotalar |
| Task 3 | Git versiyon kontrolü, feature branch ve Pull Request akışı |
| Task 4 | `pytest` birim testleri ve GitHub Actions CI pipeline |
| Task 5–6 | Dockerfile oluşturma ve Docker Hub imaj yayını |
| Task 7 | Konteyner log ve kaynak izleme (`docker logs`, `docker stats`) |
| Task 8 | İlk README ve demo hazırlığı |
| Task 9 | Flake8 ile PEP 8 statik kod analizi |
| Task 10 | Bandit ile DevSecOps güvenlik taraması |
| Task 11 | Flask-Migrate ile veritabanı şema versiyonlama |
| Task 12 | `.env` ve `.gitignore` ile gizli veri yönetimi |
| Task 13 | Locust ile yük ve performans testi |
| Task 14 | Sentry ile otomatik hata izleme (Error Tracking) |
| Task 15 | Gelişmiş `README.md`, `.env.example` ve `docs/API.md` dokümantasyonu |
