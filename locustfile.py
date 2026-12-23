from locust import HttpUser, task, between


class HastaKullanicisi(HttpUser):
    # Sanal kullanıcılar her istek arasında 1 ile 3 saniye bekler
    wait_time = between(1, 3)

    @task(3)
    def ana_sayfa(self):
        self.client.get("/")

    @task(2)
    def kayit_sayfasi(self):
        self.client.get("/register")

    @task(1)
    def giris_sayfasi(self):
        self.client.get("/login")