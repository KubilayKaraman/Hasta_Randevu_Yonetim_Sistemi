# Hasta Randevu Yönetim Sistemi 🏥

Bu proje, hastaların kolayca randevu alabilmesi için geliştirilmiş web tabanlı bir uygulamadır. Tüm süreç DevOps prensipleri (CI/CD, Konteynerizasyon) gözetilerek tasarlanmıştır.

## 🛠 Kullanılan Teknolojiler
* **Uygulama:** Python, Flask, HTML/CSS
* **Konteynerizasyon:** Docker, Docker Hub
* **CI/CD Pipeline:** GitHub Actions
* **Sürüm Kontrolü:** Git, GitHub

## 🚀 Projeyi Çalıştırma (Docker ile)
Bilgisayarınızda herhangi bir Python kütüphanesi kurmanıza gerek kalmadan, sadece Docker kullanarak projeyi tek komutla başlatabilirsiniz. 

Terminalinize aşağıdaki komutu yapıştırın:
```bash
docker run -d -p 5000:5000 --name randevu-app kubilaykaraman/hasta-randevu-app:latest