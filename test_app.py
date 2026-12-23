import os
import pytest
from werkzeug.security import generate_password_hash
from app import app, db, Hasta


@pytest.fixture
def client():
    os.environ.setdefault("SECRET_KEY", "test-secret-key")
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    with app.app_context():
        db.create_all()
        test_hasta = Hasta(
            tc_kimlik="12345678901",
            ad_soyad="Test Hasta",
            telefon="5550000000",
            sifre_hash=generate_password_hash("123456"),
        )
        db.session.add(test_hasta)
        db.session.commit()

        with app.test_client() as test_client:
            yield test_client

        db.session.remove()
        db.drop_all()


def test_login_sayfasi_durumu(client):
    response = client.get("/login")
    assert response.status_code == 200


def test_mukerrer_tc_kaydi_engellenir(client):
    response = client.post(
        "/register",
        data={
            "tc_kimlik": "12345678901",
            "ad_soyad": "Tekrar Kayit",
            "telefon": "5551112233",
            "sifre": "123456",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert "zaten kaydınız bulunmaktadır" in response.get_data(as_text=True)


def test_korumali_paneller_oturumsuz_yonlendirir(client):
    panel_resp = client.get("/panel", follow_redirects=False)
    admin_resp = client.get("/admin", follow_redirects=False)

    assert panel_resp.status_code == 302
    assert "/login" in panel_resp.headers["Location"]
    assert admin_resp.status_code == 302
    assert "/admin/login" in admin_resp.headers["Location"]


def test_giris_ve_cikis_akisi(client):
    login_resp = client.post(
        "/login",
        data={"tc_kimlik": "12345678901", "sifre": "123456"},
        follow_redirects=False,
    )
    assert login_resp.status_code == 302
    assert "/panel" in login_resp.headers["Location"]

    panel_resp = client.get("/panel")
    assert panel_resp.status_code == 200

    logout_resp = client.get("/logout", follow_redirects=False)
    assert logout_resp.status_code == 302
    assert "/login" in logout_resp.headers["Location"]