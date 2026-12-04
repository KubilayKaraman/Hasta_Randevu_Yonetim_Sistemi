import pytest
from app import app

@pytest.fixture
def client():
    # Uygulamayı test modunda başlatıyoruz
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_login_sayfasi_durumu(client):
    """
    /login sayfasının hatasız çalıştığını ve HTTP 200 (Başarılı) 
    durum kodu döndürdüğünü test eder.
    """
    response = client.get('/login')
    assert response.status_code == 200