# Python 3.10 sürümünün hafif bir versiyonunu kullanıyoruz
FROM python:3.10-slim

# Konteyner içinde çalışma dizinimizi belirliyoruz
WORKDIR /app

# Gereksinim dosyamızı konteynere kopyalıyoruz
COPY requirements.txt .

# Kütüphaneleri kuruyoruz
RUN pip install --no-cache-dir -r requirements.txt

# Projemizin geri kalan tüm dosyalarını kopyalıyoruz
COPY . .

# Flask'ın çalışacağı portu açıyoruz
EXPOSE 5000

# Uygulamayı başlatma komutu
CMD ["python", "-m", "flask", "run", "--host=0.0.0.0"]