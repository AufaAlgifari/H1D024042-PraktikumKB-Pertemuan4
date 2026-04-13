import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import time

# ============================================================
# KNOWLEDGE BASE
# ============================================================

KNOWLEDGE_BASE = {
    "RAM Rusak": {
        "icon": "💾",
        "warna": "#3B82F6",
        "gejala": [
            "komputer sering restart sendiri",
            "layar biru (bsod) muncul",
            "komputer sangat lambat",
            "suara beep berulang saat booting",
            "program sering crash atau not responding",
            "ram tidak terdeteksi di bios",
            "tidak ada tampilan di monitor",
        ],
        "solusi": [
            "Cabut dan bersihkan pin RAM dengan penghapus karet, lalu pasang kembali.",
            "Coba pasang RAM di slot yang berbeda.",
            "Uji RAM satu per satu jika terpasang lebih dari satu keping.",
            "Jalankan MemTest86 untuk mendeteksi kesalahan memori.",
            "Jika tetap bermasalah, ganti RAM dengan yang baru.",
        ],
        "deskripsi": "Modul memori (RAM) mengalami kerusakan fisik atau logis.",
    },
    "Overheat (Prosesor)": {
        "icon": "🌡️",
        "warna": "#EF4444",
        "gejala": [
            "kipas berputar sangat kencang",
            "komputer panas berlebihan",
            "komputer tiba-tiba mati sendiri",
            "komputer sering restart sendiri",
            "komputer sangat lambat",
            "program sering crash atau not responding",
        ],
        "solusi": [
            "Bersihkan kipas dan heatsink dari debu menggunakan udara bertekanan.",
            "Ganti thermal paste pada prosesor (idealnya setiap 2-3 tahun).",
            "Pastikan sirkulasi udara di dalam casing tidak terhalang.",
            "Cek apakah kipas prosesor berputar normal saat komputer menyala.",
            "Pertimbangkan penambahan kipas casing atau pendingin aftermarket.",
        ],
        "deskripsi": "Suhu prosesor melampaui batas aman sehingga mengganggu kinerja.",
    },
    "Hardisk Corrupt / Rusak": {
        "icon": "💿",
        "warna": "#F59E0B",
        "gejala": [
            "hard disk tidak terdeteksi",
            "ada suara klik-klik dari dalam",
            "data sering hilang atau korup",
            "tidak bisa booting ke windows",
            "komputer sangat lambat",
            "layar biru (bsod) muncul",
        ],
        "solusi": [
            "Jalankan perintah 'chkdsk /f /r' dari Command Prompt untuk memperbaiki bad sector.",
            "Gunakan CrystalDiskInfo untuk mengecek kesehatan hard disk (nilai S.M.A.R.T).",
            "Segera backup data penting sebelum hard disk benar-benar mati.",
            "Coba ganti kabel SATA atau gunakan port SATA yang berbeda.",
            "Jika nilai Reallocated Sector Count tinggi, segera ganti hard disk.",
        ],
        "deskripsi": "Hard disk mengalami bad sector, kerusakan fisik, atau file sistem korup.",
    },
    "VGA / Kartu Grafis Bermasalah": {
        "icon": "🖥️",
        "warna": "#10B981",
        "gejala": [
            "grafis atau game patah-patah (artifak)",
            "monitor bergaris atau flicker",
            "tidak ada tampilan di monitor",
            "komputer sangat lambat",
            "komputer tiba-tiba mati sendiri",
            "suara beep berulang saat booting",
        ],
        "solusi": [
            "Cabut dan pasang kembali kartu VGA, pastikan terpasang pas di slot PCIe.",
            "Bersihkan pin kartu VGA dengan penghapus karet.",
            "Update atau rollback driver VGA ke versi yang lebih stabil.",
            "Pastikan konektor daya PCIe (6-pin/8-pin) terhubung dengan baik.",
            "Uji dengan monitor atau kabel yang berbeda untuk memastikan bukan masalah monitor.",
        ],
        "deskripsi": "Kartu grafis mengalami kerusakan hardware atau masalah driver.",
    },
    "Power Supply (PSU) Lemah / Rusak": {
        "icon": "⚡",
        "warna": "#8B5CF6",
        "gejala": [
            "tidak bisa menyala sama sekali",
            "komputer tiba-tiba mati sendiri",
            "komputer sering restart sendiri",
            "usb atau perangkat tidak terbaca",
            "tidak ada tampilan di monitor",
            "hard disk tidak terdeteksi",
        ],
        "solusi": [
            "Gunakan PSU Tester atau multimeter untuk mengukur tegangan keluaran PSU.",
            "Periksa semua konektor daya dari PSU, pastikan tidak ada yang longgar.",
            "Lepas komponen yang tidak diperlukan untuk mengurangi beban PSU.",
            "Coba gunakan PSU lain yang diketahui berfungsi normal untuk tes.",
            "PSU berusia >5 tahun sebaiknya diganti untuk mencegah kerusakan komponen lain.",
        ],
        "deskripsi": "Power Supply Unit tidak mampu memberikan daya yang cukup atau stabil.",
    },
}

# ============================================================
# MESIN INFERENSI
# ============================================================

def get_all_gejala():
    semua = set()
    for data in KNOWLEDGE_BASE.values():
        for g in data["gejala"]:
            semua.add(g)
    return sorted(list(semua))

def inferensi(gejala_user):
    hasil = []
    gejala_set = set(g.lower() for g in gejala_user)
    for nama, data in KNOWLEDGE_BASE.items():
        gejala_kb = set(data["gejala"])
        gejala_cocok = gejala_set & gejala_kb
        jumlah_cocok = len(gejala_cocok)
        if jumlah_cocok > 0:
            skor = round((jumlah_cocok / len(gejala_kb)) * 100, 1)
            hasil.append({
                "nama": nama,
                "deskripsi": data["deskripsi"],
                "icon": data["icon"],
                "warna": data["warna"],
                "gejala_cocok": list(gejala_cocok),
                "jumlah_cocok": jumlah_cocok,
                "total_gejala": len(gejala_kb),
                "skor": skor,
                "solusi": data["solusi"],
            })
    hasil.sort(key=lambda x: x["skor"], reverse=True)
    return hasil

# ============================================================
# GUI APLIKASI
# ============================================================

class SistemPakarApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistem Pakar - Diagnosis Kerusakan Komputer")
        self.root.geometry("900x680")
        self.root.resizable(True, True)
        self.root.configure(bg="#0F172A")

        # Warna tema
        self.C = {
            "bg":      "#0F172A",
            "panel":   "#1E293B",
            "card":    "#263347",
            "border":  "#334155",
            "accent":  "#38BDF8",
            "text":    "#F1F5F9",
            "muted":   "#94A3B8",
            "success": "#34D399",
            "danger":  "#F87171",
            "warning": "#FBBF24",
        }

        self.gejala_vars = {}
        self.semua_gejala = get_all_gejala()
        self._build_ui()

    # ----------------------------------------------------------
    def _build_ui(self):
        # Header
        header = tk.Frame(self.root, bg="#0D1B2A", pady=14)
        header.pack(fill="x")

        tk.Label(
            header, text="⚙  SISTEM PAKAR DIAGNOSIS KOMPUTER",
            font=("Courier New", 15, "bold"),
            bg="#0D1B2A", fg=self.C["accent"]
        ).pack()
        tk.Label(
            header, text="Kecerdasan Buatan — Forward Chaining Inference Engine",
            font=("Courier New", 9),
            bg="#0D1B2A", fg=self.C["muted"]
        ).pack()

        # Body: dua kolom
        body = tk.Frame(self.root, bg=self.C["bg"])
        body.pack(fill="both", expand=True, padx=12, pady=10)
        body.columnconfigure(0, weight=4)
        body.columnconfigure(1, weight=5)
        body.rowconfigure(0, weight=1)

        self._build_left(body)
        self._build_right(body)

    # ----------------------------------------------------------
    def _build_left(self, parent):
        left = tk.Frame(parent, bg=self.C["panel"], bd=0)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        # Judul panel kiri
        top = tk.Frame(left, bg=self.C["panel"], pady=10, padx=14)
        top.pack(fill="x")
        tk.Label(top, text="PILIH GEJALA", font=("Courier New", 10, "bold"),
                 bg=self.C["panel"], fg=self.C["accent"]).pack(anchor="w")
        tk.Label(top, text="Centang semua gejala yang dialami komputer Anda",
                 font=("Courier New", 8), bg=self.C["panel"], fg=self.C["muted"]).pack(anchor="w")

        # Tombol Pilih Semua / Hapus Semua
        btn_row = tk.Frame(left, bg=self.C["panel"], padx=14)
        btn_row.pack(fill="x", pady=(0, 6))
        tk.Button(btn_row, text="✓ Pilih Semua", font=("Courier New", 8),
                  bg=self.C["card"], fg=self.C["text"], relief="flat", cursor="hand2",
                  activebackground=self.C["border"], activeforeground=self.C["text"],
                  command=self._pilih_semua, padx=8, pady=4).pack(side="left", padx=(0, 6))
        tk.Button(btn_row, text="✕ Hapus Semua", font=("Courier New", 8),
                  bg=self.C["card"], fg=self.C["muted"], relief="flat", cursor="hand2",
                  activebackground=self.C["border"], activeforeground=self.C["text"],
                  command=self._hapus_semua, padx=8, pady=4).pack(side="left")

        # Counter
        self.lbl_counter = tk.Label(btn_row, text="0 dipilih",
                                    font=("Courier New", 8), bg=self.C["panel"], fg=self.C["muted"])
        self.lbl_counter.pack(side="right")

        # Separator
        tk.Frame(left, bg=self.C["border"], height=1).pack(fill="x", padx=14)

        # Scrollable checkbox list
        canvas_frame = tk.Frame(left, bg=self.C["panel"])
        canvas_frame.pack(fill="both", expand=True, padx=6, pady=6)

        canvas = tk.Canvas(canvas_frame, bg=self.C["panel"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
        self.cb_frame = tk.Frame(canvas, bg=self.C["panel"])

        self.cb_frame.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.cb_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))

        # Render checkboxes
        for g in self.semua_gejala:
            var = tk.BooleanVar()
            self.gejala_vars[g] = var

            row = tk.Frame(self.cb_frame, bg=self.C["panel"])
            row.pack(fill="x", padx=8, pady=2)

            cb = tk.Checkbutton(
                row, text=g.title(),
                variable=var,
                font=("Courier New", 9),
                bg=self.C["panel"],
                fg=self.C["text"],
                selectcolor=self.C["card"],
                activebackground=self.C["panel"],
                activeforeground=self.C["accent"],
                cursor="hand2",
                wraplength=220,
                justify="left",
                anchor="w",
                command=self._update_counter
            )
            cb.pack(fill="x")

        # Tombol Diagnosa
        tk.Frame(left, bg=self.C["border"], height=1).pack(fill="x", padx=14, pady=(6, 0))
        btn_area = tk.Frame(left, bg=self.C["panel"], pady=10, padx=14)
        btn_area.pack(fill="x")

        self.btn_diagnosa = tk.Button(
            btn_area, text="▶  DIAGNOSA SEKARANG",
            font=("Courier New", 10, "bold"),
            bg=self.C["accent"], fg="#0F172A",
            relief="flat", cursor="hand2",
            activebackground="#7DD3FC", activeforeground="#0F172A",
            command=self._jalankan_diagnosa,
            pady=8
        )
        self.btn_diagnosa.pack(fill="x")

    # ----------------------------------------------------------
    def _build_right(self, parent):
        right = tk.Frame(parent, bg=self.C["panel"])
        right.grid(row=0, column=1, sticky="nsew")

        top = tk.Frame(right, bg=self.C["panel"], pady=10, padx=14)
        top.pack(fill="x")
        tk.Label(top, text="HASIL DIAGNOSIS", font=("Courier New", 10, "bold"),
                 bg=self.C["panel"], fg=self.C["accent"]).pack(anchor="w")
        self.lbl_status = tk.Label(top, text="Belum ada diagnosis dijalankan.",
                 font=("Courier New", 8), bg=self.C["panel"], fg=self.C["muted"])
        self.lbl_status.pack(anchor="w")

        tk.Frame(right, bg=self.C["border"], height=1).pack(fill="x", padx=14)

        # Scrollable hasil
        result_canvas_frame = tk.Frame(right, bg=self.C["panel"])
        result_canvas_frame.pack(fill="both", expand=True, padx=6, pady=6)

        self.result_canvas = tk.Canvas(result_canvas_frame, bg=self.C["panel"], highlightthickness=0)
        result_scroll = ttk.Scrollbar(result_canvas_frame, orient="vertical", command=self.result_canvas.yview)
        self.result_frame = tk.Frame(self.result_canvas, bg=self.C["panel"])

        self.result_frame.bind("<Configure>",
            lambda e: self.result_canvas.configure(scrollregion=self.result_canvas.bbox("all")))
        self.result_canvas.create_window((0, 0), window=self.result_frame, anchor="nw")
        self.result_canvas.configure(yscrollcommand=result_scroll.set)

        self.result_canvas.pack(side="left", fill="both", expand=True)
        result_scroll.pack(side="right", fill="y")

        # Placeholder awal
        self._tampilkan_placeholder()

    # ----------------------------------------------------------
    def _tampilkan_placeholder(self):
        for w in self.result_frame.winfo_children():
            w.destroy()

        ph = tk.Frame(self.result_frame, bg=self.C["panel"], pady=60)
        ph.pack(fill="both", expand=True)
        tk.Label(ph, text="🔍", font=("Segoe UI Emoji", 36),
                 bg=self.C["panel"], fg=self.C["muted"]).pack()
        tk.Label(ph, text="Pilih gejala di kiri,\nlalu klik DIAGNOSA SEKARANG",
                 font=("Courier New", 10), bg=self.C["panel"], fg=self.C["muted"],
                 justify="center").pack(pady=10)

    # ----------------------------------------------------------
    def _update_counter(self):
        n = sum(1 for v in self.gejala_vars.values() if v.get())
        self.lbl_counter.config(text=f"{n} dipilih")

    def _pilih_semua(self):
        for v in self.gejala_vars.values():
            v.set(True)
        self._update_counter()

    def _hapus_semua(self):
        for v in self.gejala_vars.values():
            v.set(False)
        self._update_counter()

    # ----------------------------------------------------------
    def _jalankan_diagnosa(self):
        gejala_dipilih = [g for g, v in self.gejala_vars.items() if v.get()]

        if not gejala_dipilih:
            messagebox.showwarning("Perhatian", "Silakan pilih minimal 1 gejala terlebih dahulu.")
            return

        self.btn_diagnosa.config(state="disabled", text="⏳  Memproses...")
        self.lbl_status.config(text="Menjalankan mesin inferensi...", fg=self.C["warning"])

        def proses():
            time.sleep(0.4) 
            hasil = inferensi(gejala_dipilih)
            self.root.after(0, lambda: self._tampilkan_hasil(hasil, gejala_dipilih))

        threading.Thread(target=proses, daemon=True).start()

    # ----------------------------------------------------------
    def _tampilkan_hasil(self, hasil, gejala_dipilih):
        self.btn_diagnosa.config(state="normal", text="▶  DIAGNOSA SEKARANG")

        for w in self.result_frame.winfo_children():
            w.destroy()

        if not hasil:
            self.lbl_status.config(text="Tidak ada kecocokan ditemukan.", fg=self.C["danger"])
            no_match = tk.Frame(self.result_frame, bg=self.C["card"], padx=16, pady=20)
            no_match.pack(fill="x", padx=10, pady=10)
            tk.Label(no_match, text="⚠  Tidak Ditemukan Kecocokan",
                     font=("Courier New", 10, "bold"), bg=self.C["card"], fg=self.C["danger"]).pack()
            tk.Label(no_match,
                     text="Gejala yang dipilih tidak cocok dengan kerusakan manapun.\nCoba pilih gejala yang lebih spesifik atau konsultasikan\nke teknisi komputer profesional.",
                     font=("Courier New", 9), bg=self.C["card"], fg=self.C["muted"],
                     justify="center").pack(pady=8)
            return

        self.lbl_status.config(
            text=f"{len(hasil)} kemungkinan kerusakan ditemukan dari {len(gejala_dipilih)} gejala.",
            fg=self.C["success"]
        )

        for rank, h in enumerate(hasil, 1):
            self._render_kartu_hasil(h, rank)

    # ----------------------------------------------------------
    def _render_kartu_hasil(self, h, rank):
        warna = h["warna"]

        # Kartu utama
        kartu = tk.Frame(self.result_frame, bg=self.C["card"],
                         highlightbackground=warna, highlightthickness=1)
        kartu.pack(fill="x", padx=10, pady=6)

        # Header kartu: warna solid
        header = tk.Frame(kartu, bg=warna, padx=12, pady=8)
        header.pack(fill="x")

        left_h = tk.Frame(header, bg=warna)
        left_h.pack(side="left")

        tk.Label(left_h, text=f"#{rank}  {h['nama']}",
                 font=("Courier New", 10, "bold"), bg=warna, fg="white").pack(anchor="w")
        tk.Label(left_h, text=h["deskripsi"],
                 font=("Courier New", 8), bg=warna, fg="#FFFFFF").pack(anchor="w")

        # Badge skor
        badge = tk.Frame(header, bg=warna)
        badge.pack(side="right")
        tk.Label(badge, text=f"{h['skor']}%",
                 font=("Courier New", 14, "bold"), bg=warna, fg="white").pack()
        tk.Label(badge, text="kecocokan",
                 font=("Courier New", 7), bg=warna, fg="#FFFFFF").pack()

        # Body kartu
        body = tk.Frame(kartu, bg=self.C["card"], padx=12, pady=8)
        body.pack(fill="x")

        # Progress bar manual dengan Canvas
        pb_label = tk.Frame(body, bg=self.C["card"])
        pb_label.pack(fill="x")
        tk.Label(pb_label, text=f"Gejala cocok: {h['jumlah_cocok']}/{h['total_gejala']}",
                 font=("Courier New", 8), bg=self.C["card"], fg=self.C["muted"]).pack(side="left")
        tk.Label(pb_label, text=f"{h['skor']}%",
                 font=("Courier New", 8), bg=self.C["card"], fg=warna).pack(side="right")

        pb_bg = tk.Canvas(body, bg=self.C["border"], height=8, highlightthickness=0)
        pb_bg.pack(fill="x", pady=(2, 8))

        def draw_bar(event, canvas=pb_bg, skor=h["skor"], c=warna):
            w = event.width
            fill_w = int(w * skor / 100)
            canvas.delete("all")
            canvas.create_rectangle(0, 0, fill_w, 8, fill=c, outline="")

        pb_bg.bind("<Configure>", draw_bar)

        # Gejala yang cocok
        tk.Label(body, text="Gejala yang terdeteksi:",
                 font=("Courier New", 8, "bold"), bg=self.C["card"], fg=self.C["text"]).pack(anchor="w")
        for g in h["gejala_cocok"]:
            tk.Label(body, text=f"  ✓  {g.title()}",
                     font=("Courier New", 8), bg=self.C["card"], fg=self.C["success"],
                     justify="left").pack(anchor="w")

        # Separator
        tk.Frame(body, bg=self.C["border"], height=1).pack(fill="x", pady=6)

        # Solusi
        tk.Label(body, text="Solusi yang Disarankan:",
                 font=("Courier New", 8, "bold"), bg=self.C["card"], fg=self.C["text"]).pack(anchor="w")
        for i, s in enumerate(h["solusi"], 1):
            tk.Label(body, text=f"  {i}. {s}",
                     font=("Courier New", 8), bg=self.C["card"], fg=self.C["muted"],
                     wraplength=370, justify="left").pack(anchor="w", pady=1)

        tk.Frame(kartu, bg=warna, height=3).pack(fill="x")

# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    root = tk.Tk()

    style = ttk.Style()
    style.theme_use("default")
    style.configure("Vertical.TScrollbar",
                    background="#334155", troughcolor="#1E293B",
                    bordercolor="#1E293B", arrowcolor="#94A3B8")

    app = SistemPakarApp(root)
    root.mainloop()