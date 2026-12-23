import os
import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from werkzeug.security import generate_password_hash

load_dotenv()

sentry_sdk.init(
    dsn=os.environ.get("SENTRY_DSN"),
    integrations=[FlaskIntegration()],
)

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///randevu.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
migrate = Migrate(app, db)

# 1. TABLOLAR (Hasta ve Randevu)


class Hasta(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tc_kimlik = db.Column(db.String(11), unique=True, nullable=False)
    ad_soyad = db.Column(db.String(100), nullable=False)
    telefon = db.Column(db.String(15), nullable=False)
    sifre_hash = db.Column(db.String(256), nullable=False)
    randevular = db.relationship('Randevu', backref='hasta', lazy=True)


class Randevu(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hasta_id = db.Column(db.Integer, db.ForeignKey('hasta.id'), nullable=False)
    tarih = db.Column(db.String(10), nullable=False)
    saat = db.Column(db.String(5), nullable=False)
    bolum = db.Column(db.String(50), nullable=False)

# 2. ROTALAR (Routes)

# Ana Sayfa Rotası


@app.route('/')
def index():
    return render_template('index.html')

# Hasta Kayıt Rotası


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        tc = request.form.get('tc_kimlik')
        ad = request.form.get('ad_soyad')
        tel = request.form.get('telefon')
        sifre = request.form.get('sifre')

        # Aynı TC ile kayıt kontrolü
        mevcut_hasta = Hasta.query.filter_by(tc_kimlik=tc).first()
        if mevcut_hasta:
            flash(
                "Bu TC ile sistemde zaten kaydınız bulunmaktadır!",
                "danger")
            return redirect(url_for('register'))

        # Şifre hashleme ve kaydetme
        hashli_sifre = generate_password_hash(sifre)
        yeni_hasta = Hasta(
            tc_kimlik=tc,
            ad_soyad=ad,
            telefon=tel,
            sifre_hash=hashli_sifre)

        db.session.add(yeni_hasta)
        db.session.commit()

        flash("Kayıt başarıyla oluşturuldu.", "success")
        return redirect(url_for('index'))

    return render_template('register.html')

# Randevu Alma Rotası


@app.route('/randevu_al', methods=['POST'])
def randevu_al():
    return "Randevu alma işlemi başarıyla gerçekleşti."

# Randevu İptal Rotası


@app.route('/randevu_iptal/<int:randevu_id>', methods=['POST'])
def randevu_iptal(randevu_id):
    return f"Randevu {randevu_id} iptal edildi."

# Kullanıcı Girişi Rotası (Taslak)


@app.route('/login')
def login():
    return "Kullanıcı Giriş Sayfası Yapım Aşamasında..."

# Hata Test Rotası (Sentry Doğrulama)


@app.route('/hata-test')
def hata_test():
    return 1 / 0


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=False)
