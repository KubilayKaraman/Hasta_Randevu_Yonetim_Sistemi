from datetime import date, datetime
import hmac
import os
import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration
from dotenv import load_dotenv
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
)
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from werkzeug.security import generate_password_hash, check_password_hash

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

BOLUMLER = [
    "Dahiliye",
    "Kardiyoloji",
    "Göz Hastalıkları",
    "Ortopedi",
    "Nöroloji",
    "Dermatoloji",
    "Kulak Burun Boğaz",
    "Diş Sağlığı",
]

SAATLER = [
    "09:00",
    "09:30",
    "10:00",
    "10:30",
    "11:00",
    "11:30",
    "13:00",
    "13:30",
    "14:00",
    "14:30",
    "15:00",
    "15:30",
    "16:00",
    "16:30",
]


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
    hasta_id = db.Column(
        db.Integer, db.ForeignKey('hasta.id'), nullable=False
    )
    tarih = db.Column(db.String(10), nullable=False)
    saat = db.Column(db.String(5), nullable=False)
    bolum = db.Column(db.String(50), nullable=False)


# 2. ROTALAR (Routes)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        tc = request.form.get('tc_kimlik', '').strip()
        ad = request.form.get('ad_soyad', '').strip()
        tel = request.form.get('telefon', '').strip()
        sifre = request.form.get('sifre', '')

        mevcut_hasta = Hasta.query.filter_by(tc_kimlik=tc).first()
        if mevcut_hasta:
            flash(
                "Bu TC ile sistemde zaten kaydınız bulunmaktadır!",
                "danger",
            )
            return redirect(url_for('register'))

        hashli_sifre = generate_password_hash(sifre)
        yeni_hasta = Hasta(
            tc_kimlik=tc,
            ad_soyad=ad,
            telefon=tel,
            sifre_hash=hashli_sifre,
        )

        db.session.add(yeni_hasta)
        db.session.commit()

        flash(
            "Kayıt başarıyla oluşturuldu. Giriş yapabilirsiniz.",
            "success",
        )
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if session.get('hasta_id'):
        return redirect(url_for('panel'))

    if request.method == 'POST':
        tc = request.form.get('tc_kimlik', '').strip()
        sifre = request.form.get('sifre', '')

        hasta = Hasta.query.filter_by(tc_kimlik=tc).first()
        if hasta and check_password_hash(hasta.sifre_hash, sifre):
            session['hasta_id'] = hasta.id
            session['ad_soyad'] = hasta.ad_soyad
            flash("Hoş geldiniz, " + hasta.ad_soyad + "!", "success")
            return redirect(url_for('panel'))

        flash("TC Kimlik No veya şifre hatalı!", "danger")
        return redirect(url_for('login'))

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash("Çıkış yapıldı.", "info")
    return redirect(url_for('login'))


@app.route('/panel')
def panel():
    hasta_id = session.get('hasta_id')
    if not hasta_id:
        flash("Lütfen önce giriş yapın.", "warning")
        return redirect(url_for('login'))

    hasta = db.session.get(Hasta, hasta_id)
    if not hasta:
        session.clear()
        flash("Oturum bulunamadı. Lütfen tekrar giriş yapın.", "warning")
        return redirect(url_for('login'))

    randevular = (
        Randevu.query
        .filter_by(hasta_id=hasta_id)
        .order_by(Randevu.tarih.asc(), Randevu.saat.asc())
        .all()
    )

    bugun_dt = datetime.now()
    bugun = bugun_dt.date().isoformat()
    su_an = bugun_dt.strftime('%H:%M')
    yaklasan_sayi = sum(1 for r in randevular if r.tarih >= bugun)
    gecmis_sayi = len(randevular) - yaklasan_sayi

    dolu_saatler = [
        {"bolum": r.bolum, "tarih": r.tarih, "saat": r.saat}
        for r in Randevu.query.filter(Randevu.tarih >= bugun).all()
    ]
    randevu_verileri = [
        {
            "id": r.id,
            "bolum": r.bolum,
            "tarih": r.tarih,
            "saat": r.saat,
        }
        for r in randevular
    ]

    return render_template(
        'panel.html',
        hasta=hasta,
        randevular=randevular,
        randevu_verileri=randevu_verileri,
        dolu_saatler=dolu_saatler,
        bolumler=BOLUMLER,
        saatler=SAATLER,
        bugun=bugun,
        su_an=su_an,
        yaklasan_sayi=yaklasan_sayi,
        gecmis_sayi=gecmis_sayi,
    )


@app.route('/randevu_al', methods=['POST'])
def randevu_al():
    hasta_id = session.get('hasta_id')
    if not hasta_id:
        flash("Randevu almak için lütfen giriş yapın.", "warning")
        return redirect(url_for('login'))

    bolum = request.form.get('bolum', '').strip()
    tarih = request.form.get('tarih', '').strip()
    saat = request.form.get('saat', '').strip()
    simdi = datetime.now()
    bugun = simdi.date().isoformat()
    su_an = simdi.strftime('%H:%M')

    if bolum not in BOLUMLER or saat not in SAATLER or not tarih:
        flash("Lütfen geçerli bölüm, tarih ve saat seçin.", "danger")
        return redirect(url_for('panel'))

    try:
        secilen_tarih = date.fromisoformat(tarih)
    except ValueError:
        flash("Geçersiz tarih formatı.", "danger")
        return redirect(url_for('panel'))

    tarih = secilen_tarih.isoformat()
    if tarih < bugun:
        flash("Geçmiş bir tarihe randevu alınamaz.", "danger")
        return redirect(url_for('panel'))

    if tarih == bugun and saat <= su_an:
        flash("Geçmiş bir saate randevu alınamaz.", "danger")
        return redirect(url_for('panel'))

    mevcut = Randevu.query.filter_by(
        bolum=bolum,
        tarih=tarih,
        saat=saat,
    ).first()
    if mevcut:
        flash("Bu bölüm, tarih ve saat zaten dolu!", "danger")
        return redirect(url_for('panel'))

    kendi_cakisma = Randevu.query.filter_by(
        hasta_id=hasta_id,
        tarih=tarih,
        saat=saat,
    ).first()
    if kendi_cakisma:
        flash(
            "Aynı tarih ve saatte zaten başka randevunuz var!",
            "danger",
        )
        return redirect(url_for('panel'))

    yeni_randevu = Randevu(
        hasta_id=hasta_id,
        tarih=tarih,
        saat=saat,
        bolum=bolum,
    )
    db.session.add(yeni_randevu)
    db.session.commit()

    flash("Randevunuz başarıyla oluşturuldu.", "success")
    return redirect(url_for('panel'))


@app.route('/randevu_iptal/<int:randevu_id>', methods=['POST'])
def randevu_iptal(randevu_id):
    hasta_id = session.get('hasta_id')
    if not hasta_id:
        flash("Bu işlem için lütfen giriş yapın.", "warning")
        return redirect(url_for('login'))

    randevu = Randevu.query.filter_by(
        id=randevu_id,
        hasta_id=hasta_id,
    ).first()
    if not randevu:
        flash("İptal edilecek randevu bulunamadı.", "danger")
        return redirect(url_for('panel'))

    db.session.delete(randevu)
    db.session.commit()

    flash(f"Randevu #{randevu_id} iptal edildi.", "info")
    return redirect(url_for('panel'))


@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if session.get('is_admin'):
        return redirect(url_for('admin_panel'))

    if request.method == 'POST':
        admin_sifre = os.environ.get('ADMIN_PASSWORD')
        if not admin_sifre:
            flash(
                "ADMIN_PASSWORD .env dosyasında tanımlı değil!",
                "warning",
            )
            return redirect(url_for('admin_login'))

        girilen = request.form.get('sifre', '')
        if hmac.compare_digest(
            girilen.encode('utf-8'),
            admin_sifre.encode('utf-8'),
        ):
            session['is_admin'] = True
            flash("Yönetici girişi yapıldı.", "success")
            return redirect(url_for('admin_panel'))

        flash("Yönetici şifresi hatalı!", "danger")
        return redirect(url_for('admin_login'))

    return render_template('admin_login.html')


@app.route('/admin/logout')
def admin_logout():
    session.pop('is_admin', None)
    flash("Yönetici oturumu kapatıldı.", "info")
    return redirect(url_for('admin_login'))


@app.route('/admin')
def admin_panel():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))

    hastalar = Hasta.query.order_by(Hasta.id.asc()).all()
    randevular = (
        Randevu.query
        .order_by(Randevu.tarih.asc(), Randevu.saat.asc())
        .all()
    )
    bugun = date.today().isoformat()
    yaklasan_sayi = sum(1 for r in randevular if r.tarih >= bugun)

    return render_template(
        'admin.html',
        hastalar=hastalar,
        randevular=randevular,
        bugun=bugun,
        yaklasan_sayi=yaklasan_sayi,
    )


@app.route('/admin/hasta_sil/<int:hasta_id>', methods=['POST'])
def admin_hasta_sil(hasta_id):
    if not session.get('is_admin'):
        flash("Bu işlem için yönetici girişi gerekli.", "warning")
        return redirect(url_for('admin_login'))

    hasta = db.session.get(Hasta, hasta_id)
    if not hasta:
        flash("Silinecek hasta bulunamadı.", "danger")
        return redirect(url_for('admin_panel'))

    Randevu.query.filter_by(hasta_id=hasta_id).delete()
    ad_soyad = hasta.ad_soyad
    db.session.delete(hasta)
    db.session.commit()

    if session.get('hasta_id') == hasta_id:
        session.pop('hasta_id', None)
        session.pop('ad_soyad', None)

    flash(
        f"{ad_soyad} (#{hasta_id}) ve randevuları silindi.",
        "info",
    )
    return redirect(url_for('admin_panel'))


@app.route('/admin/randevu_sil/<int:randevu_id>', methods=['POST'])
def admin_randevu_sil(randevu_id):
    if not session.get('is_admin'):
        flash("Bu işlem için yönetici girişi gerekli.", "warning")
        return redirect(url_for('admin_login'))

    randevu = db.session.get(Randevu, randevu_id)
    if not randevu:
        flash("Silinecek randevu bulunamadı.", "danger")
        return redirect(url_for('admin_panel'))

    db.session.delete(randevu)
    db.session.commit()

    flash(f"Randevu #{randevu_id} silindi.", "info")
    return redirect(url_for('admin_panel'))


@app.route('/hata-test')
def hata_test():
    return 1 / 0


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=False)
