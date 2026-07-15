from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import check_password_hash
from db import query
from config import SECRET_KEY
from datetime import date

app = Flask(__name__)
app.secret_key = SECRET_KEY


# ============================================================
# AUTH (LOGIN / LOGOUT)
# ============================================================

def login_required(view_func):
    """Decorator: halaman hanya bisa diakses jika sudah login."""
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Silakan login terlebih dahulu.", "error")
            return redirect(url_for("login", next=request.path))
        return view_func(*args, **kwargs)
    return wrapped


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = query("SELECT * FROM users WHERE username=%s", (username,))
        if user and check_password_hash(user[0]["password_hash"], password):
            session["user_id"] = user[0]["id_user"]
            session["username"] = user[0]["username"]
            session["nama_lengkap"] = user[0].get("nama_lengkap") or user[0]["username"]
            flash(f"Selamat datang, {session['nama_lengkap']}!", "success")
            next_page = request.args.get("next")
            return redirect(next_page or url_for("dashboard"))
        else:
            flash("Username atau password salah.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Anda berhasil logout.", "success")
    return redirect(url_for("login"))


# ============================================================
# DASHBOARD
# ============================================================

@app.route("/")
@login_required
def dashboard():
    total_pelanggan = query("SELECT COUNT(*) AS total FROM pelanggan")[0]["total"]
    total_sepatu = query("SELECT COUNT(*) AS total FROM sepatu")[0]["total"]
    total_layanan = query("SELECT COUNT(*) AS total FROM layanan")[0]["total"]
    total_petugas = query("SELECT COUNT(*) AS total FROM petugas")[0]["total"]
    total_transaksi = query("SELECT COUNT(*) AS total FROM transaksi")[0]["total"]

    pendapatan = query(
        "SELECT COALESCE(SUM(total_bayar),0) AS total FROM transaksi WHERE status='Selesai'"
    )[0]["total"]

    transaksi_terbaru = query("""
        SELECT t.id_transaksi, p.nama_pelanggan, s.jenis_sepatu, l.nama_layanan,
               pt.nama_petugas, t.tanggal_transaksi, t.status, t.total_bayar
        FROM transaksi t
        JOIN pelanggan p ON t.id_pelanggan = p.id_pelanggan
        JOIN sepatu s ON t.id_sepatu = s.id_sepatu
        JOIN layanan l ON t.id_layanan = l.id_layanan
        JOIN petugas pt ON t.id_petugas = pt.id_petugas
        ORDER BY t.id_transaksi DESC
        LIMIT 5
    """)

    return render_template(
        "dashboard.html",
        total_pelanggan=total_pelanggan,
        total_sepatu=total_sepatu,
        total_layanan=total_layanan,
        total_petugas=total_petugas,
        total_transaksi=total_transaksi,
        pendapatan=pendapatan,
        transaksi_terbaru=transaksi_terbaru
    )


# ============================================================
# MODUL: PELANGGAN
# ============================================================

@app.route("/pelanggan")
@login_required
def pelanggan_list():
    keyword = request.args.get("q", "").strip()
    if keyword:
        data = query(
            "SELECT * FROM pelanggan WHERE nama_pelanggan LIKE %s OR no_hp LIKE %s ORDER BY id_pelanggan DESC",
            (f"%{keyword}%", f"%{keyword}%")
        )
    else:
        data = query("SELECT * FROM pelanggan ORDER BY id_pelanggan DESC")
    return render_template("pelanggan.html", data=data, keyword=keyword)


@app.route("/pelanggan/tambah", methods=["POST"])
@login_required
def pelanggan_tambah():
    nama = request.form["nama_pelanggan"].strip()
    hp = request.form["no_hp"].strip()
    if nama and hp:
        query("INSERT INTO pelanggan (nama_pelanggan, no_hp) VALUES (%s, %s)", (nama, hp), fetch=False)
        flash("Data pelanggan berhasil ditambahkan.", "success")
    else:
        flash("Nama dan No HP wajib diisi.", "error")
    return redirect(url_for("pelanggan_list"))


@app.route("/pelanggan/edit/<int:id_pelanggan>", methods=["POST"])
@login_required
def pelanggan_edit(id_pelanggan):
    nama = request.form["nama_pelanggan"].strip()
    hp = request.form["no_hp"].strip()
    query(
        "UPDATE pelanggan SET nama_pelanggan=%s, no_hp=%s WHERE id_pelanggan=%s",
        (nama, hp, id_pelanggan), fetch=False
    )
    flash("Data pelanggan berhasil diperbarui.", "success")
    return redirect(url_for("pelanggan_list"))


@app.route("/pelanggan/hapus/<int:id_pelanggan>")
@login_required
def pelanggan_hapus(id_pelanggan):
    query("DELETE FROM pelanggan WHERE id_pelanggan=%s", (id_pelanggan,), fetch=False)
    flash("Data pelanggan berhasil dihapus.", "success")
    return redirect(url_for("pelanggan_list"))


# ============================================================
# MODUL: SEPATU
# ============================================================

@app.route("/sepatu")
@login_required
def sepatu_list():
    data = query("""
        SELECT s.*, p.nama_pelanggan
        FROM sepatu s JOIN pelanggan p ON s.id_pelanggan = p.id_pelanggan
        ORDER BY s.id_sepatu DESC
    """)
    pelanggan = query("SELECT * FROM pelanggan ORDER BY nama_pelanggan")
    return render_template("sepatu.html", data=data, pelanggan=pelanggan)


@app.route("/sepatu/tambah", methods=["POST"])
@login_required
def sepatu_tambah():
    id_pelanggan = request.form["id_pelanggan"]
    jenis = request.form["jenis_sepatu"].strip()
    warna = request.form["warna_sepatu"].strip()
    query(
        "INSERT INTO sepatu (id_pelanggan, jenis_sepatu, warna_sepatu) VALUES (%s, %s, %s)",
        (id_pelanggan, jenis, warna), fetch=False
    )
    flash("Data sepatu berhasil ditambahkan.", "success")
    return redirect(url_for("sepatu_list"))


@app.route("/sepatu/edit/<int:id_sepatu>", methods=["POST"])
@login_required
def sepatu_edit(id_sepatu):
    id_pelanggan = request.form["id_pelanggan"]
    jenis = request.form["jenis_sepatu"].strip()
    warna = request.form["warna_sepatu"].strip()
    query(
        "UPDATE sepatu SET id_pelanggan=%s, jenis_sepatu=%s, warna_sepatu=%s WHERE id_sepatu=%s",
        (id_pelanggan, jenis, warna, id_sepatu), fetch=False
    )
    flash("Data sepatu berhasil diperbarui.", "success")
    return redirect(url_for("sepatu_list"))


@app.route("/sepatu/hapus/<int:id_sepatu>")
@login_required
def sepatu_hapus(id_sepatu):
    query("DELETE FROM sepatu WHERE id_sepatu=%s", (id_sepatu,), fetch=False)
    flash("Data sepatu berhasil dihapus.", "success")
    return redirect(url_for("sepatu_list"))


# ============================================================
# MODUL: LAYANAN
# ============================================================

@app.route("/layanan")
@login_required
def layanan_list():
    data = query("SELECT * FROM layanan ORDER BY id_layanan DESC")
    return render_template("layanan.html", data=data)


@app.route("/layanan/tambah", methods=["POST"])
@login_required
def layanan_tambah():
    nama = request.form["nama_layanan"].strip()
    tarif = request.form["tarif"]
    query("INSERT INTO layanan (nama_layanan, tarif) VALUES (%s, %s)", (nama, tarif), fetch=False)
    flash("Data layanan berhasil ditambahkan.", "success")
    return redirect(url_for("layanan_list"))


@app.route("/layanan/edit/<int:id_layanan>", methods=["POST"])
@login_required
def layanan_edit(id_layanan):
    nama = request.form["nama_layanan"].strip()
    tarif = request.form["tarif"]
    query(
        "UPDATE layanan SET nama_layanan=%s, tarif=%s WHERE id_layanan=%s",
        (nama, tarif, id_layanan), fetch=False
    )
    flash("Data layanan berhasil diperbarui.", "success")
    return redirect(url_for("layanan_list"))


@app.route("/layanan/hapus/<int:id_layanan>")
@login_required
def layanan_hapus(id_layanan):
    query("DELETE FROM layanan WHERE id_layanan=%s", (id_layanan,), fetch=False)
    flash("Data layanan berhasil dihapus.", "success")
    return redirect(url_for("layanan_list"))


# ============================================================
# MODUL: PETUGAS
# ============================================================

@app.route("/petugas")
@login_required
def petugas_list():
    data = query("SELECT * FROM petugas ORDER BY id_petugas DESC")
    return render_template("petugas.html", data=data)


@app.route("/petugas/tambah", methods=["POST"])
@login_required
def petugas_tambah():
    nama = request.form["nama_petugas"].strip()
    hp = request.form.get("no_hp", "").strip()
    query("INSERT INTO petugas (nama_petugas, no_hp) VALUES (%s, %s)", (nama, hp), fetch=False)
    flash("Data petugas berhasil ditambahkan.", "success")
    return redirect(url_for("petugas_list"))


@app.route("/petugas/edit/<int:id_petugas>", methods=["POST"])
@login_required
def petugas_edit(id_petugas):
    nama = request.form["nama_petugas"].strip()
    hp = request.form.get("no_hp", "").strip()
    query(
        "UPDATE petugas SET nama_petugas=%s, no_hp=%s WHERE id_petugas=%s",
        (nama, hp, id_petugas), fetch=False
    )
    flash("Data petugas berhasil diperbarui.", "success")
    return redirect(url_for("petugas_list"))


@app.route("/petugas/hapus/<int:id_petugas>")
@login_required
def petugas_hapus(id_petugas):
    query("DELETE FROM petugas WHERE id_petugas=%s", (id_petugas,), fetch=False)
    flash("Data petugas berhasil dihapus.", "success")
    return redirect(url_for("petugas_list"))


# ============================================================
# MODUL: TRANSAKSI (menggabungkan pelanggan, sepatu, layanan, petugas)
# ============================================================

@app.route("/transaksi")
@login_required
def transaksi_list():
    keyword = request.args.get("q", "").strip()
    base_sql = """
        SELECT t.id_transaksi, p.nama_pelanggan, s.jenis_sepatu, s.warna_sepatu,
               l.nama_layanan, pt.nama_petugas, t.tanggal_transaksi, t.status, t.total_bayar
        FROM transaksi t
        JOIN pelanggan p ON t.id_pelanggan = p.id_pelanggan
        JOIN sepatu s ON t.id_sepatu = s.id_sepatu
        JOIN layanan l ON t.id_layanan = l.id_layanan
        JOIN petugas pt ON t.id_petugas = pt.id_petugas
    """
    if keyword:
        data = query(
            base_sql + " WHERE p.nama_pelanggan LIKE %s ORDER BY t.id_transaksi DESC",
            (f"%{keyword}%",)
        )
    else:
        data = query(base_sql + " ORDER BY t.id_transaksi DESC")

    pelanggan = query("SELECT * FROM pelanggan ORDER BY nama_pelanggan")
    sepatu = query("SELECT * FROM sepatu ORDER BY id_sepatu DESC")
    layanan = query("SELECT * FROM layanan ORDER BY nama_layanan")
    petugas = query("SELECT * FROM petugas ORDER BY nama_petugas")

    return render_template(
        "transaksi.html", data=data, keyword=keyword,
        pelanggan=pelanggan, sepatu=sepatu, layanan=layanan, petugas=petugas,
        today=date.today().isoformat()
    )


@app.route("/transaksi/tambah", methods=["POST"])
@login_required
def transaksi_tambah():
    id_pelanggan = request.form["id_pelanggan"]
    id_sepatu = request.form["id_sepatu"]
    id_layanan = request.form["id_layanan"]
    id_petugas = request.form["id_petugas"]
    tanggal = request.form["tanggal_transaksi"]
    status = request.form["status"]

    tarif = query("SELECT tarif FROM layanan WHERE id_layanan=%s", (id_layanan,))
    total_bayar = tarif[0]["tarif"] if tarif else 0

    query("""
        INSERT INTO transaksi (id_pelanggan, id_sepatu, id_layanan, id_petugas, tanggal_transaksi, status, total_bayar)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (id_pelanggan, id_sepatu, id_layanan, id_petugas, tanggal, status, total_bayar), fetch=False)

    flash("Transaksi berhasil dicatat.", "success")
    return redirect(url_for("transaksi_list"))


@app.route("/transaksi/edit/<int:id_transaksi>", methods=["POST"])
@login_required
def transaksi_edit(id_transaksi):
    status = request.form["status"]
    query(
        "UPDATE transaksi SET status=%s WHERE id_transaksi=%s",
        (status, id_transaksi), fetch=False
    )
    flash("Status transaksi berhasil diperbarui.", "success")
    return redirect(url_for("transaksi_list"))


@app.route("/transaksi/hapus/<int:id_transaksi>")
@login_required
def transaksi_hapus(id_transaksi):
    query("DELETE FROM transaksi WHERE id_transaksi=%s", (id_transaksi,), fetch=False)
    flash("Transaksi berhasil dihapus.", "success")
    return redirect(url_for("transaksi_list"))


# ============================================================
# MODUL: LAPORAN (Pelanggan & Riwayat Transaksi)
# ============================================================

@app.route("/laporan")
@login_required
def laporan_list():
    """
    Menampilkan rekap pelanggan: berapa kali mereka bertransaksi
    dan total yang sudah dibelanjakan. Diurutkan dari yang paling sering.
    Bisa difilter minimal berapa kali transaksi lewat parameter ?min=.
    """
    min_transaksi = request.args.get("min", "1")
    try:
        min_transaksi = int(min_transaksi)
    except ValueError:
        min_transaksi = 1

    data = query("""
        SELECT p.id_pelanggan, p.nama_pelanggan, p.no_hp,
               COUNT(t.id_transaksi) AS jumlah_transaksi,
               COALESCE(SUM(t.total_bayar), 0) AS total_belanja,
               MAX(t.tanggal_transaksi) AS transaksi_terakhir
        FROM pelanggan p
        JOIN transaksi t ON p.id_pelanggan = t.id_pelanggan
        GROUP BY p.id_pelanggan, p.nama_pelanggan, p.no_hp
        HAVING COUNT(t.id_transaksi) >= %s
        ORDER BY jumlah_transaksi DESC, total_belanja DESC
    """, (min_transaksi,))

    return render_template("laporan.html", data=data, min_transaksi=min_transaksi)


@app.route("/laporan/pelanggan/<int:id_pelanggan>")
@login_required
def laporan_detail(id_pelanggan):
    """Riwayat lengkap transaksi milik satu pelanggan tertentu."""
    pelanggan = query("SELECT * FROM pelanggan WHERE id_pelanggan=%s", (id_pelanggan,))
    if not pelanggan:
        flash("Data pelanggan tidak ditemukan.", "error")
        return redirect(url_for("laporan_list"))

    riwayat = query("""
        SELECT t.id_transaksi, s.jenis_sepatu, s.warna_sepatu, l.nama_layanan,
               pt.nama_petugas, t.tanggal_transaksi, t.status, t.total_bayar
        FROM transaksi t
        JOIN sepatu s ON t.id_sepatu = s.id_sepatu
        JOIN layanan l ON t.id_layanan = l.id_layanan
        JOIN petugas pt ON t.id_petugas = pt.id_petugas
        WHERE t.id_pelanggan = %s
        ORDER BY t.tanggal_transaksi DESC, t.id_transaksi DESC
    """, (id_pelanggan,))

    total_belanja = sum(float(r["total_bayar"]) for r in riwayat)

    return render_template(
        "laporan_detail.html",
        pelanggan=pelanggan[0],
        riwayat=riwayat,
        total_belanja=total_belanja
    )


if __name__ == "__main__":
    app.run(debug=True)
