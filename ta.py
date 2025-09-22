import streamlit as st
import sqlite3
import bcrypt
from datetime import datetime
from streamlit_option_menu import option_menu


# --- Definisi Pertanyaan dan Opsi ---
questions = {
    1: "Pekerjaan saya sesuai dengan kemampuan sehingga saya tetap bekerja di sini",
    2: "Berhenti dari pekerjaan saat ini merupakan pilihan yang tepat bagi saya",
    3: "Saya tetap bertahan dengan pekerjaan saat ini",
    4: "Saya bertanya kepada rekan kerja mengenai lowongan pekerjaan lainnya",
    5: "Saya berusaha untuk tetap bertahan di instansi tempat saya bekerja",
    6: "Saya tidak memiliki alasan yang kuat untuk meninggalkan pekerjaan saat ini",
    7: "Pekerjaan saya tidak sesuai dengan kemampuan sehingga membuat saya berpikir untuk berhenti bekerja",
    8: "Saya ingin terus bekerja di intansi tempat saya bekerja saat ini",
    9: "Saya ingin mencari pekerjaan di tempat lain",
    10: "Saya mengabaikan lowongan pekerjaan yang diberikan oleh rekan kerja saya",
    11: "Saya berniat untuk meninggalkan pekerjaan saat ini",
    12: "Saya memiliki keinginan untuk keluar dari instansi tempat saya bekerja secepatnya",
    13: "Saya tidak memiliki permasalahan dalam bekerja, sehingga saya terus bekerja di sini",
    14: "Saya memiliki rencana lebih baik ketika berhenti dari pekerjaan saat ini",
    15: "Saya tidak memiliki keinginan untuk membuka usaha sendiri",
    16: "Saya berpikir banyak peluang pekerjaan di tempat lain yang lebih baik",
    17: "Saya tidak meninggalkan pekerjaan yang sekarang",
    18: "Saya memilih untuk menolak peluang tawaran pekerjaan dari instansi lain",
    19: "Permasalahan kerja yang saya hadapi membuat saya berpikir untuk berhenti bekerja",
    20: "Saya tidak memiliki rencana yang lain tentang pekerjaan",
    21: "Membuka usaha sendiri merupakan keinginan saya",
    22: "Saya berpikir pekerjaan saat ini lebih baik dari pekerjaan yang lain",
    23: "Demi mengejar keinginan, saya akan meninggalkan pekerjaan yang sekarang",
    24: "Saya memikirkan tawaran kerja dari tempat lain",
    25: "Saya betah bekerja di sini karena tempat kerja yang nyaman",
    26: "Saya merasa berhenti dari pekerjaan ini membuat saya dapat berkembang lebih baik",
    27: "Saya betah bekerja di sini karena pekerjaan yang tidak membosankan",
    28: "Saya sering mencari lowongan pekerjaan baru",
    29: "Saya mencari peluang untuk pekerjaan lain",
    30: "Saya berniat meninggalkan perusahaan dalam waktu dekat",
    31: "Situasi tidak nyaman saat bekerja membuat saya berpikir untuk keluar dari pekerjaan",
    32: "Saya berfikir berulang-kali, apabila meninggalkan pekerjaan saat ini akan membuat saya rugi.",
    33: "Saya mencari informasi dan peluang yang lebih baik dan tidak monoton dari pekerjaan saat ini.",
    34: "Saya tidak tertarik mencari peluang pekerjaan di tempat lain",
    35: "Saya telah melamar pekerjaan baru di instansi lain",
    36: "Saya memilih tetap bekerja di intansi saat ini, meskipun ada tawaran yang lebih baik di tempat lain.",
}

# Mapping tipe pertanyaan
question_type = {
    1: "unfavorabel", 2: "favorabel", 3: "unfavorabel", 4: "favorabel", 5: "unfavorabel", 6: "unfavorabel",
    7: "favorabel", 8: "unfavorabel", 9: "favorabel", 10: "unfavorabel",
    11: "favorabel", 12: "favorabel", 13: "unfavorabel", 14: "favorabel", 15: "unfavorabel", 16: "favorabel",
    17: "unfavorabel", 18: "unfavorabel", 19: "favorabel", 20: "unfavorabel", 21: "favorabel", 22: "unfavorabel",
    23: "favorabel", 24: "favorabel", 25: "unfavorabel", 26: "favorabel", 27: "unfavorabel", 28: "favorabel",
    29: "unfavorabel", 30: "favorabel", 31: "favorabel", 32: "unfavorabel", 33: "favorabel", 34: "unfavorabel",
    35: "favorabel", 36: "unfavorabel",
}

options = {
    "Sangat Tidak Setuju (STS)": 1,
    "Tidak Setuju (TS)": 2,
    "Setuju (S)": 3,
    "Sangat Setuju (SS)": 4,
}

# --- Inisialisasi Database ---
def init_db():
    with sqlite3.connect("database.db", timeout=10) as conn:
        c = conn.cursor()
        
        # 1. Buat tabel users
        c.execute('''CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY,
                        username TEXT UNIQUE,
                        password TEXT,
                        role TEXT)''')
        
        # 2. Buat tabel responses tanpa timestamp dulu
        c.execute('''CREATE TABLE IF NOT EXISTS responses (
                        id INTEGER PRIMARY KEY,
                        username TEXT,
                        question_id INTEGER,
                        response INTEGER)''')

        # 3. Tambahkan kolom timestamp jika belum ada
        try:
            c.execute("PRAGMA table_info(responses)")
            columns = [col[1] for col in c.fetchall()]
            if "timestamp" not in columns:
                print("🛠️ Menambahkan kolom 'timestamp' ke tabel 'responses'...")
                c.execute("ALTER TABLE responses ADD COLUMN timestamp TEXT")
            else:
                print("✅ Kolom 'timestamp' sudah ada di tabel 'responses'.")
        except Exception as e:
            print("⚠️ Gagal mengecek atau menambahkan kolom 'timestamp':", e)

        # 4. Daftar admin default
        default_admins = [
            {"username": "admin", "password": "admin123"},
            {"username": "superuser", "password": "super123"},
            {"username": "manager", "password": "manager123"}
        ]

        # 5. Tambahkan atau update admin default
        for admin in default_admins:
            c.execute("SELECT * FROM users WHERE username = ?", (admin["username"],))
            if not c.fetchone():
                hashed_password = bcrypt.hashpw(admin["password"].encode(), bcrypt.gensalt()).decode()
                c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, 'admin')",
                         (admin["username"], hashed_password))
            else:
                pass
init_db()
# --- Fungsi Autentikasi ---
def authenticate(username, password):
    with sqlite3.connect("database.db", timeout=10) as conn:
        c = conn.cursor()
        c.execute("SELECT username, password, role FROM users WHERE username = ?", (username,))
        user = c.fetchone()
    
    if user and bcrypt.checkpw(password.encode("utf-8"), user[1].encode("utf-8")):
        return user
    return None

# --- Registrasi User ---
def register_user(username, password, role="karyawan"):
    try:
        hashed_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        with sqlite3.connect("database.db") as conn:
            c = conn.cursor()
            c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (username, hashed_password, role))
            conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False

# --- Simpan Jawaban Kuesioner ---
  
def save_response(username, responses):
   with sqlite3.connect("database.db", timeout=10) as conn:
        c = conn.cursor()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for qid, response in responses.items():
            c.execute("""
                INSERT OR REPLACE INTO responses (username, question_id, response, timestamp)
                VALUES (?, ?, ?, ?)
            """, (username, qid, response, timestamp))
        conn.commit()

# --- Perhitungan Certainty Factor ---
def calculate_cf(responses, question_type):
    """
    responses: dict {question_id: score} dengan score = 1..4
    question_type: dict {question_id: "favorabel" atau "unfavorabel"}
    """
    
    # CF pakar untuk tiap aspek
    expert_cf = {"ToQ": 0.2, "IS": 0.3, "IQ": 0.4}
    
    # Daftar pertanyaan per aspek
    aspect_questions = {
        "ToQ": [1, 2, 7, 8, 13, 14, 19, 20, 25, 26, 31, 32],
        "IS":  [3, 4, 9, 10, 15, 16, 21, 22, 27, 28, 33, 34],
        "IQ":  [5, 6, 11, 12, 17, 18, 23, 24, 29, 30, 35, 36]
    }
    
    # ROC / bobot optimasi tiap aspek
    weights = {"IQ": 0.611, "ToQ": 0.111, "IS": 0.278}

    # Fungsi hitung CF user untuk satu pertanyaan
    def cf_user(score, qid):
        if question_type.get(qid) == "unfavorabel":
            score = 5 - score  # pembalikan skor
        return (score - 1) / 3

    # Fungsi gabungkan list CF dengan rumus CF Combine
    def combine_cf(cf_list):
        cf_combine = 0
        for cf in cf_list:
            cf_combine = cf_combine + cf * (1 - cf_combine)
        return cf_combine

    cf_results = {}

    for aspect, q_ids in aspect_questions.items():
        # Hitung CF pertanyaan
        cf_list = []
        for q in q_ids:
            score = responses.get(q, 1)  # default score=1 kalau tidak ada
            cf_i = cf_user(score, q) * expert_cf[aspect]
            cf_list.append(cf_i)
        
        # Gabungkan CF pertanyaan dengan rumus CF Combine
        combined_cf = combine_cf(cf_list)
        
        # Kalikan dengan bobot ROC (optimasi)
        cf_results[aspect] = combined_cf * weights[aspect]

    # Jumlahkan semua aspek untuk nilai CF akhir
    final_cf = sum(cf_results.values())

    return final_cf, cf_results
def interpret_result(final_cf):
    if final_cf >= 0.90:
        return "Tingkat turnover intention **tinggi**"
    elif final_cf >= 0.65:
        return "Tingkat turnover intention **sedang**"
    else:
        return "Tingkat turnover intention **rendah**"
def detect_inconsistent_pairs(responses, question_type, threshold=0.33):
     paired_questions = [
        (1, 7), (2, 8), (3, 9), (4, 10), (5, 12), (6, 11),
        (13, 19), (14, 20), (15, 21), (16, 22), (17, 23), (18, 24),
        (25, 31), (26, 32), (27, 33), (28, 34), (29, 35), (30, 36)
    ]
     def to_cf(score, is_fav):
        if is_fav == "unfavorabel":
            score = 5 - score
        return round((score - 1) / 3, 2)
     inconsistencies = []
     total_inconsistent = 0
     for fav_qid, unfav_qid in paired_questions:
         cf_fav = to_cf(responses.get(fav_qid, 1), question_type[fav_qid])
         cf_unfav = to_cf(responses.get(unfav_qid, 1), question_type[unfav_qid])
         selisih = abs(cf_fav - cf_unfav)
         status = "✅ Konsisten" if selisih <= threshold else "❌ Tidak Konsisten"
         inconsistencies.append({
              "pair": f"{fav_qid} vs {unfav_qid}",
              "cf_fav": cf_fav,
              "cf_unfav": cf_unfav,
              "selisih": round(selisih, 2),
              "status": status
        })
         if selisih > threshold:
             total_inconsistent += 1
     return inconsistencies, total_inconsistent


# --- Streamlit UI ---
st.set_page_config(
    page_title="Sistem Evaluasi Turnover Intention",
    page_icon="💼",
    layout="wide"
)
updated_color_theme = """
<style>
    .stApp {
        background-color: #f5faff;
        color: #1f3c88;
        font-family: 'Segoe UI', sans-serif;
    }

    .css-18e3th9 {
        padding: 2rem;
        background-color: #ffffff;
        border-radius: 18px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.06);
        transition: all 0.3s ease-in-out;
    }

    h1, h2, h3, h4, label, .css-1d391kg, .css-1v0mbdj, .css-hxt7ib {
        color: #1f3c88;
    }

    input {
        background-color: #ffffff !important;
        color: #1f3c88 !important;
        border: 1px solid #b0bec5 !important;
        border-radius: 8px !important;
        padding: 0.6rem 1rem !important;
    }

    input:focus {
        border-color: #2e8bc0 !important;
        box-shadow: 0 0 8px rgba(46, 139, 192, 0.3) !important;
    }

    .stRadio > div {
        background: #d0eafc;
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 1rem;
        transition: all 0.2s ease;
    }

    .stRadio > div:hover {
        background: #d0eafc;
    }

    .stButton > button {
        background: linear-gradient(135deg, #6ec1e4, #2e8bc0);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
        font-size: 1rem;
        box-shadow: 0 6px 16px rgba(110, 193, 228, 0.3);
        transition: all 0.3s ease;
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, #2e8bc0, #1b4f72);
        transform: scale(1.03);
    }

    section[data-testid="stSidebar"] {
        background-color: #ddeeff;
        border-right: 1px solid #a0c0e0;
        box-shadow: inset -2px 0 8px rgba(0,0,0,0.05);
    }

    header[data-testid="stHeader"] {
        visibility: hidden;
        height: 0;
    }

    .custom-header {
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        z-index: 9999;
        background-color: #e1f0fb;
        padding: 0.8rem 2rem;
        text-align: center;
        color: #1f3c88;
        font-size: 1.6rem;
        font-weight: 700;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
        display: flex;
        align-items: center;
        justify-content: right;
        gap: 0.7rem;
    }

    .stApp {
        padding-top: 90px;
    }

    ::-webkit-scrollbar {
        width: 10px;
    }
    /* Ubah warna semua caption */
    .css-1y0tads, .css-14xtw13 {
    color: #000000 !important;
    font-size: 14px;
    }


    ::-webkit-scrollbar-track {
        background: #f0f7ff;
    }

    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #bbdefb, #64b5f6);
        border-radius: 10px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(180deg, #64b5f6, #2196f3);
    }

    thead tr th {
        background-color: #e3f2fd !important;
        color: #1a237e !important;
        font-weight: bold;
    }

    tbody tr:nth-child(even) {
        background-color: #f4faff !important;
    }

    tbody tr:hover {
        background-color: #e1f5fe !important;
    }
    ::-webkit-scrollbar {
    width: 14px;
   }

    ::-webkit-scrollbar-thumb {
    background: linear-gradient(180deg, #64b5f6, #2196f3);
    border-radius: 10px;
    border: 2px solid #e3f2fd; /* buat lebih kontras */
    }

</style>
"""
def show_login_background():
    st.markdown(
        """
        <style>
        .stApp {
            background: 
                linear-gradient(rgba(230, 242, 255, 0.85), rgba(230, 242, 255, 0.85)),
                url("https://images.unsplash.com/photo-1552664730-d307ca884978") no-repeat center center fixed;
            background-size: cover;
        }

        .css-18e3th9 {
            background-color: white;
            padding: 2rem;
            border-radius: 15px;
            max-width: 500px;
            margin: auto;
            box-shadow: 0 6px 24px rgba(0,0,0,0.12);
        }
        </style>
        """,
        unsafe_allow_html=True
    )

# Terapkan CSS
st.markdown(updated_color_theme, unsafe_allow_html=True)

# Judul aplikasi dengan font dan warna lebih lembut


if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.role = ""

if not st.session_state.logged_in:
    if "auth_mode" not in st.session_state:
        st.session_state.auth_mode = "login"
    params = st.query_params
    if "auth" in params:
        if params["auth"] == "register":
            st.session_state.auth_mode = "register"
        elif params["auth"] == "login":
            st.session_state.auth_mode = "login"
    # Sidebar hanya untuk branding & menu
    from PIL import Image
    with st.sidebar:
        logo = Image.open("E:/H.png")  # Pastikan path benar
        st.image(logo, use_container_width=True)
          
        st.markdown ("-----")
        st.markdown("""
        <p style='
            font-size: 16px;
            color: #444444;
            margin-top: -12px;
            margin-bottom: 10px;
        '>
        Ciptakan lingkungan kerja lebih baik dengan memahami harapan dan keputusan karyawan
        </p>
        """, unsafe_allow_html=True)
        st.divider()

    # Menu login / register di luar sidebar
    
    show_login_background()
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.session_state.auth_mode == "login":
            st.markdown("### 🔐 Form Login")
            st.caption("Masukkan username dan password untuk mengakses sistem.")
            
            with st.form("login_form", clear_on_submit=False):
                username = st.text_input("Username", placeholder="Masukkan username", key="login_user")
                password = st.text_input("Password", type="password", placeholder="Masukkan password", key="login_pass")
                login_submit = st.form_submit_button("Login")

                if login_submit:
                    if not username or not password:
                        st.warning("Mohon isi **username** dan **password** terlebih dahulu.")
                    else:
                        user = authenticate(username, password)
                        if user:
                            st.session_state.logged_in = True
                            st.session_state.username = user[0]
                            st.session_state.role = user[2]
                            st.rerun()
                        else:
                            st.error("Username atau password salah!")
            st.markdown(
               """
               <p style='text-align: center; font-size: 14px;'>
               Don't have an account? <a href='?auth=register' style='color:#1f3c88; font-weight: bold;'>Sign up now</a>
              </p>
              """,
              unsafe_allow_html=True
            )

        elif st.session_state.auth_mode == "register":
             st.markdown("### 📝 Form Registrasi")
             st.caption("Buat akun baru untuk mengakses sistem evaluasi.")
             with st.form("register_form", clear_on_submit=False):
               new_username = st.text_input("Username", key="reg_user")
               new_password = st.text_input("Password", type="password", key="reg_pass")
               register_submit = st.form_submit_button("Register")

               if register_submit:
                if not new_username or not new_password:
                    st.warning("Mohon isi **username** dan **password** terlebih dahulu.")
                else:
                    if register_user(new_username, new_password):
                        st.success("Registrasi berhasil! Silakan login.")
                    else:
                        st.error("Username sudah digunakan. Coba yang lain.")

        st.markdown(
          """
          <p style='text-align: center; font-size: 14px;'>
          Already have an account? <a href='?auth=login' style='color:#1f3c88; font-weight: bold;'>Login here</a>
         </p>
         """,
         unsafe_allow_html=True
        )
    
else:
    from PIL import Image
    import streamlit as st
    from io import BytesIO
    import base64

# Buka gambar lokal
    logo_path = "E:/H.png"
    image = Image.open(logo_path)

# Konversi ke base64
    buffered = BytesIO()
    image.save(buffered, format="PNG")
    img_base64 = base64.b64encode(buffered.getvalue()).decode()

# Tampilkan HTML dengan gambar lokal
    st.markdown(f"""
<div class="custom-header" style="display: flex; align-items: center; gap: 10px;">
    <img src='data:image/png;base64,{img_base64}' width='210';max-width: 700px; style='margin-bottom:-3px;'/>
</div>
""", unsafe_allow_html=True)

    
    if st.session_state.role == "admin":
        st.success(f"👤 Login sebagai: **{st.session_state.username}** ({st.session_state.role.capitalize()})")
        with st.sidebar :
          st.markdown("### 🖥️ Menu Admin : ")
        # Setelah login berhasil dan st.session_state.logged_in = True
          admin_menu = option_menu(
             menu_title=None,
             options=[
              "Tambah Akun Karyawan", 
              "Hapus Akun Karyawan", 
              "Lihat Skor Turnover", 
              "Hapus Skor Turnover",
              "Ganti Password Karyawan",
              "Ubah Password Saya"
           ],
            icons=[
               "person-plus", 
               "person-dash", 
               "bar-chart-line", 
               "trash", 
               "tools", 
               "key"
        ],
        default_index=0,
        orientation="vertical",
        styles={
            "container": {"padding": "5px", "background-color": "#ddeeff"},
            "icon": {"color": "#1f3c88", "font-size": "20px"},
            "nav-link": {
                "font-size": "12px",
                "text-align": "left",
                "margin": "2px",
                "--hover-color": "#cce7ff",
            },
            "nav-link-selected": {"background-color": "#a9d6f5", "font-weight": "bold"},
        }
        )
        with st.sidebar:
            if st.button("Logout"):
               st.session_state.logged_in = False
               st.session_state.username = ""
               st.session_state.role = ""
               st.rerun()

        if admin_menu == "Tambah Akun Karyawan":
            st.subheader("Tambah Akun Karyawan")
            new_username = st.text_input("Username Baru")
            new_password = st.text_input("Password Baru", type="password")
            if st.button("Tambah Akun"):
                if register_user(new_username, new_password):
                    st.success(f"Akun karyawan '{new_username}' berhasil ditambahkan.")
                else:
                    st.error(f"Akun dengan username '{new_username}' sudah ada.")
                    
        elif admin_menu == "Ubah Password Saya":
            st.subheader ("🔑 Ubah Password Anda (Admin)")
            
            with st.form("change_own_password"):
                current_pw = st.text_input("Password Saat Ini", type="password")
                new_pw = st.text_input("Password Baru", type="password")
                confirm_pw = st.text_input("Konfirmasi Password Baru", type="password")
                submit = st.form_submit_button("Ubah Password")
            if submit:
                with sqlite3.connect("database.db") as conn:
                    c = conn.cursor()
                    c.execute("SELECT password FROM users WHERE username = ?", (st.session_state.username,))
                    result = c.fetchone ()
                    
                if result is not None:
                   stored_hashed_pw = result[0]
                   if bcrypt.checkpw(current_pw.encode(), stored_hashed_pw.encode()):
                    if not new_pw or not confirm_pw:
                        st.warning("Mohon isi semua kolom password.")
                    elif new_pw != confirm_pw:
                        st.warning("Konfirmasi password tidak cocok.")
                    elif len(new_pw) < 6:
                        st.warning("Password terlalu pendek. Minimal 6 karakter.")
                    else:
                        hashed_pw = bcrypt.hashpw(new_pw.encode(), bcrypt.gensalt()).decode()
                        with sqlite3.connect("database.db") as conn:
                            c = conn.cursor()
                            c.execute("UPDATE users SET password = ? WHERE username = ?", (hashed_pw, st.session_state.username))
                            conn.commit()
                        st.success("✅ Password Anda berhasil diubah.")
                else:
                     st.error("❌ Password saat ini salah.")                      
        elif admin_menu == "Hapus Akun Karyawan":
            st.subheader("Hapus Akun Karyawan")
            with sqlite3.connect("database.db", timeout=10) as conn:
                c = conn.cursor()
                c.execute("SELECT username FROM users WHERE role = 'karyawan'")
                all_karyawan = [row[0] for row in c.fetchall()]
            
            search_karyawan = st.text_input("🔍 Cari Username Karyawan").lower()
            filtered_karyawan = [u for u in all_karyawan if search_karyawan in u.lower()]
            if filtered_karyawan:
                for user in filtered_karyawan:
                    col1, col2 = st.columns([4, 1])
                    with col1:
                        st.markdown(f"**👤 {user}**")
                    with col2:
                        if st.button("Hapus", key=f"hapus_{user}"):
                             with sqlite3.connect("database.db", timeout=10) as conn:
                                 c = conn.cursor()
                                 c.execute("DELETE FROM users WHERE username = ?", (user,))
                                 c.execute("DELETE FROM responses WHERE username = ?", (user,))
                                 conn.commit()
                             st.success(f"Akun karyawan '{user}' berhasil dihapus.")
                             st.rerun()
            else:
                st.info("🔎 Tidak ditemukan karyawan dengan username tersebut.")
                
        elif admin_menu == "Lihat Skor Turnover":
            st.subheader("Lihat Skor Turnover Karyawan")
            with sqlite3.connect("database.db", timeout=10) as conn:
                c = conn.cursor()
                c.execute("SELECT DISTINCT username FROM responses")
                user_list = [row[0] for row in c.fetchall()]
            search_user = st.text_input("🔍 Cari Username").lower()
            filtered_users = [u for u in user_list if search_user in u.lower()]
            
            data = []
            for username in filtered_users:
                with sqlite3.connect("database.db", timeout=10) as conn:
                    c = conn.cursor()
                    c.execute("SELECT question_id, response FROM responses WHERE username = ?", (username,))
                    user_responses = dict(c.fetchall())
                final_cf, aspects = calculate_cf(user_responses, question_type)
                interpretation = interpret_result(final_cf)
                _, total_inconsistent = detect_inconsistent_pairs(user_responses, question_type)
                status_konsistensi = "Diragukan" if total_inconsistent > 5 else "Konsisten"
                
                
                data.append({
                    "Username": username,
                    "ToQ": round(aspects["ToQ"], 2),
                    "IS": round(aspects["IS"], 2),
                    "IQ": round(aspects["IQ"], 2),
                    "Skor": round(final_cf, 2),
                    "Interpretasi": interpretation.replace("**", "").replace("_", ""),
                    "Tidak Konsisten": total_inconsistent,
                    "Status": status_konsistensi
                 })
            if data:
                import pandas as pd
                df = pd.DataFrame(data)
                st.dataframe(df, use_container_width=True)
                 # === Download PDF ===
                from fpdf import FPDF
                def generate_pdf(data_rows):
                    pdf = FPDF()
                    pdf.set_auto_page_break(auto=True, margin=15)
                    pdf.add_page()
                    pdf.set_font("Arial", "B", 12)
                    pdf.cell(0, 10, "Laporan Skor Turnover Karyawan", ln=True, align="C")
                    pdf.ln(10)
                    
                    pdf.set_font("Arial", "B", 10)
                    headers = ["Username", "ToQ", "IS", "IQ", "Skor", "Interpretasi", "Status"]
                    col_widths = [30, 15, 15, 15, 20, 75,20]
                    
                    for i, header in enumerate(headers):
                        pdf.cell(col_widths[i], 8, header, border=1)
                    pdf.ln()
                    pdf.set_font("Arial", "", 10)
                    for row in data_rows:
                        for i, header in enumerate(headers):
                            pdf.cell(col_widths[i], 8, str(row[header]), border=1)
                        pdf.ln()
                    return pdf.output(dest="S").encode("latin1")
                pdf_data = generate_pdf(data)
                st.download_button("📄 Download PDF Seluruh Nilai", pdf_data, file_name="laporan_turnover.pdf", mime="application/pdf")
            else:
                st.info("Tidak ada data yang cocok dengan pencarian.")
        
        elif admin_menu == "Hapus Skor Turnover":
            st.subheader("Hapus Skor Karyawan")
            with sqlite3.connect("database.db", timeout=10) as conn:
                c = conn.cursor()
                c.execute("SELECT DISTINCT username FROM responses")
                all_respon_users = [row[0] for row in c.fetchall()]
            # Input pencarian
            search_respon_user = st.text_input("🔍 Cari Username").lower()
            filtered_users = [u for u in all_respon_users if search_respon_user in u.lower()]
            if filtered_users:
                for user in filtered_users:
                    col1, col2 = st.columns([4, 1])
                    with col1:
                         st.markdown(f"**👤 {user}**")
                    with col2:
                         if st.button("Hapus Skor", key=f"hapus_skor_{user}"):
                            with sqlite3.connect("database.db", timeout=10) as conn:
                                c = conn.cursor()
                                c.execute("DELETE FROM responses WHERE username = ?", (user,))
                                conn.commit()
                            st.success(f"✅ Skor turnover untuk '{user}' berhasil dihapus.")
                            st.rerun() 
        elif admin_menu == "Ganti Password Karyawan":
            st.subheader("🔧 Ganti Password Karyawan")
    # Ambil semua username karyawan
            with sqlite3.connect("database.db", timeout=10) as conn:
               c = conn.cursor()
               c.execute("SELECT username FROM users WHERE role = 'karyawan'")
               all_karyawan = [row[0] for row in c.fetchall()]
           # Input pencarian
            search_user = st.text_input("🔍 Cari Username Karyawan").lower()
            filtered_users = [u for u in all_karyawan if search_user in u.lower()]
            if filtered_users:
                 for user in filtered_users:
                     with st.expander(f"🔐 Ganti Password untuk {user}"):
                         with st.form(f"form_ganti_pw_{user}"):
                              new_pw = st.text_input("Password Baru", type="password", key=f"pw_{user}")
                              confirm_pw = st.text_input("Konfirmasi Password", type="password", key=f"conf_{user}")
                              submit = st.form_submit_button("Ganti Password")
                              
                              if submit:
                                  if not new_pw or not confirm_pw:
                                     st.warning("Mohon isi kedua kolom password.")   
                                  elif new_pw != confirm_pw:
                                      st.warning("Konfirmasi password tidak cocok.")
                                  elif len(new_pw) < 6:
                                      st.warning("Password terlalu pendek. Minimal 6 karakter.")
                                  else:    
                                       hashed_pw = bcrypt.hashpw(new_pw.encode(), bcrypt.gensalt()).decode()
                                       with sqlite3.connect("database.db", timeout=10) as conn:
                                           c = conn.cursor()
                                           c.execute("UPDATE users SET password = ? WHERE username = ?", (hashed_pw, user))
                                           conn.commit()
                                       st.success(f"✅ Password untuk '{user}' berhasil diubah.")
            else:
                st.info("🔎 Tidak ditemukan username karyawan tersebut.")
    else:
        
    # === Sidebar: tampilkan judul dan info isi terakhir ===
        if "menu_karyawan" not in st.session_state:
           st.session_state.menu_karyawan = "kuesioner"
           params = st.query_params
           if "menu" in params:
               menu_selected = params["menu"]
               if isinstance(menu_selected, list):
                   menu_selected = menu_selected[0]
               if menu_selected in ["kuesioner", "password"]:
                   st.session_state.menu_karyawan = menu_selected
        # Tangkap query param dari URL dan set ke menu_karyawan
        
        with st.sidebar:
         st.markdown("### 📋 Kuesioner")
         st.success(f"👤 Login sebagai: **{st.session_state.username}** ({st.session_state.role.capitalize()})")
         st.markdown("-----")
         selected = option_menu(
            menu_title=None,
            options=["Isi Kuesioner", "Ganti Password Saya"],
            icons=["journal-text", "key"],
            default_index=0 if st.session_state.menu_karyawan == "kuesioner" else 1,
            orientation="vertical",
            styles={
                "container": {"padding": "5px", "background-color": "#ddeeff"},
                "icon": {"color": "#1f3c88", "font-size": "20px"},
                "nav-link": {
                  "font-size": "16px",
                  "text-align": "left",
                  "margin": "2px",
                  "--hover-color": "#cce7ff",
                },
                "nav-link-selected": {"background-color": "#a9d6f5", "font-weight": "bold"},
            }
    )
        # Cek waktu terakhir pengisian
         with sqlite3.connect("database.db", timeout=10) as conn:
            c = conn.cursor()
            c.execute("SELECT MAX(timestamp) FROM responses WHERE username = ?", (st.session_state.username,))
            last_filled = c.fetchone()[0]

        # Tampilkan info di sidebar
         if last_filled:
          st.info(f"📅 Terakhir mengisi:\n\n**{last_filled}**")
         else:
          st.info("📅 Belum pernah mengisi.")
         if st.button("Logout"):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.session_state.role = ""
            st.rerun()

    # === Halaman utama: tampilan kuesioner ===
        if selected == "Isi Kuesioner":
           st.subheader("Kuesioner Karyawan")
           responses = {}

    # === Ambil jawaban sebelumnya kalau ada ===
           saved_responses = {}

    # (Lanjut ke looping pertanyaan seperti biasa...)

           for qid, question in questions.items():
            # Default index sesuai jawaban tersimpan
                default_index = None
                saved_answer = saved_responses.get(qid)
                if saved_answer:
                  for idx, (opt_text, opt_val) in enumerate(options.items()):
                      if opt_val == saved_answer:
                          default_index = idx
                          break
            
                responses[qid] = st.radio(
                    f"**{qid}. {question}**",
                    options.keys(),
                    index=default_index,
                    key=f"q{qid}"
                )
                
           if st.button("Simpan Jawaban"):
               if any(response is None for response in responses.values()):
                   st.warning("❗ Jawaban harus diisi semua sebelum menyimpan.")
               else:
                   numeric_responses = {qid: options[resp] for qid, resp in responses.items()}
                   save_response(st.session_state.username, numeric_responses)

                   final_cf, aspect_scores = calculate_cf(numeric_responses, question_type)
                   interpretation = interpret_result(final_cf)
                   inconsistencies, total_inconsistent = detect_inconsistent_pairs(numeric_responses, question_type)
                   st.markdown("### 🔍 Analisis Konsistensi Jawaban")

                   if total_inconsistent > 5:
                       st.error(f"⚠️ Terdeteksi {total_inconsistent} Jawaban Anda terindikasi **tidak konsisten **.")
                   else:
                       st.success(f"✅ Terdeteksi {total_inconsistent} Jawaban Anda dianggap **konsisten**.")


                   st.success("Jawaban Anda Berhasil Disimpan")
                
        elif selected == "Ganti Password Saya":
            st.subheader(" Ganti Password Anda")  
            with st.form("change_karyawan_password"):
                current_pw = st.text_input("Password Saat Ini", type="password")
                new_pw = st.text_input("Password Baru", type="password")
                confirm_pw = st.text_input("Konfirmasi Password Baru", type="password")
                submit = st.form_submit_button("Ganti Password")
            if submit:
                with sqlite3.connect("database.db", timeout=10) as conn:
                    c = conn.cursor()
                    c.execute("SELECT password FROM users WHERE username = ?", (st.session_state.username,))
                    result = c.fetchone()
                if result:    
                    stored_hash = result[0]
                    if bcrypt.checkpw(current_pw.encode(), stored_hash.encode()):
                            if not new_pw or not confirm_pw:
                                st.warning("Mohon isi semua kolom.")    
                            elif new_pw != confirm_pw:
                                st.warning("Konfirmasi password tidak cocok.")
                            elif len(new_pw) < 6:
                                st.warning("Password terlalu pendek. Minimal 6 karakter.")
                            else:
                                  hashed_pw = bcrypt.hashpw(new_pw.encode(), bcrypt.gensalt()).decode()
                                  with sqlite3.connect("database.db", timeout=10) as conn:
                                      c = conn.cursor()
                                      c.execute("UPDATE users SET password = ? WHERE username = ?", (hashed_pw, st.session_state.username))
                                      conn.commit()
                                  st.success("✅ Password berhasil diubah. Silakan login kembali.")
                                  st.session_state.logged_in = False
                                  st.rerun()
                else:
                    st.error("❌ Password saat ini salah.")
            else:
                st.error("Isi Terlebih Dahulu")
# Tombol logout di bagian luar role check
    
        
        