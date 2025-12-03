import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
from faker import Faker
import random
import csv
import matplotlib
matplotlib.use("TkAgg")  # pastikan backend TkAgg untuk embedding
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from wordcloud import WordCloud
from textblob import TextBlob
import io

fake = Faker("id_ID")

# Global
df = None
dark_mode = False
current_fig = None

# ---------- Utility ----------
def safe_sentiment(text):
    try:
        return float(TextBlob(str(text)).sentiment.polarity)
    except Exception:
        return 0.0

def apply_theme(widget, bg, fg, btn_bg):
    try:
        widget.configure(background=bg, foreground=fg)
    except Exception:
        pass

# ---------- Headline Generator ----------
def generate_headline():
    templates = [
        "Pemerintah {} mengumumkan kebijakan baru terkait {}",
        "{} meluncurkan inovasi baru di bidang {}",
        "Peneliti menemukan bahwa {} berdampak pada sektor {}",
        "Laporan terbaru menunjukkan peningkatan pada {} di {}",
        "{} menjadi perhatian publik setelah isu mengenai {}",
        "Perusahaan di {} mulai beralih ke teknologi {}",
        "{} memberikan peringatan mengenai {}"
    ]
    kata1 = fake.word().capitalize()
    kata2 = fake.word()
    return random.choice(templates).format(kata1, kata2)

def generate_dataset():
    try:
        jumlah = int(entry_jumlah.get())
        if jumlah <= 0:
            raise ValueError
    except:
        messagebox.showerror("Kesalahan", "Masukkan angka bulat positif untuk jumlah.")
        return

    data = [generate_headline() for _ in range(jumlah)]
    filename = filedialog.asksaveasfilename(defaultextension=".csv",
                                            filetypes=[("CSV Files","*.csv")],
                                            title="Simpan Dataset")
    if filename:
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Headline"])
            for h in data:
                writer.writerow([h])
        status_var.set(f"Dataset tersimpan: {filename}")
        messagebox.showinfo("Sukses", f"Dataset berhasil disimpan:\n{filename}")

# ---------- Load CSV ----------
def load_csv():
    global df
    filepath = filedialog.askopenfilename(filetypes=[("CSV Files","*.csv")], title="Pilih Dataset")
    if not filepath:
        return
    try:
        df = pd.read_csv(filepath)
        if "Headline" not in df.columns:
            messagebox.showerror("Format CSV Salah", "Kolom CSV harus bernama 'Headline'.")
            df = None
            return
        status_var.set(f"Dataset dimuat: {filepath} (records: {len(df)})")
        refresh_preview()
    except Exception as e:
        messagebox.showerror("Gagal memuat CSV", str(e))

# ---------- Preview ----------
def refresh_preview():
    if df is None:
        txt_preview.config(state='normal')
        txt_preview.delete("1.0", tk.END)
        txt_preview.insert(tk.END, "Belum ada dataset.")
        txt_preview.config(state='disabled')
        return
    txt_preview.config(state='normal')
    txt_preview.delete("1.0", tk.END)
    for i, row in df.head(10).iterrows():
        txt_preview.insert(tk.END, f"{i+1}. {row['Headline']}\n\n")
    txt_preview.config(state='disabled')

# ---------- WordCloud (tampil & simpan) ----------
def show_wordcloud():
    if df is None:
        messagebox.showerror("Error", "Dataset belum dimuat!")
        return
    text = " ".join(df["Headline"].astype(str))
    wc = WordCloud(width=800, height=400, background_color="white").generate(text)

    # tampilkan di jendela baru
    win = tk.Toplevel(root)
    win.title("WordCloud")
    fig = Figure(figsize=(8,4.5))
    ax = fig.add_subplot(111)
    ax.imshow(wc, interpolation="bilinear")
    ax.axis("off")
    canvas = FigureCanvasTkAgg(fig, master=win)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=1)

    def save_wc():
        path = filedialog.asksaveasfilename(defaultextension=".png",
                                            filetypes=[("PNG Image","*.png")],
                                            title="Simpan WordCloud")
        if path:
            wc.to_file(path)
            messagebox.showinfo("Simpan", f"WordCloud disimpan di:\n{path}")

    ttk.Button(win, text="Simpan WordCloud", command=save_wc).pack(pady=6)

# ---------- Sentiment (embedded plot) ----------
def plot_sentiment():
    global current_fig
    if df is None:
        messagebox.showerror("Error", "Dataset belum dimuat!")
        return
    df["Sentimen"] = df["Headline"].apply(safe_sentiment)
    # clean numeric
    df["Sentimen"] = pd.to_numeric(df["Sentimen"], errors='coerce').fillna(0.0)

    # buat figure
    fig = Figure(figsize=(6.8,3.2), dpi=100)
    ax = fig.add_subplot(111)
    ax.plot(df.index, df["Sentimen"], marker='o', linewidth=1)
    ax.set_title("Grafik Sentimen per Headline")
    ax.set_xlabel("Index")
    ax.set_ylabel("Skor Sentimen")
    ax.grid(True)

    # clear previous canvas
    for widget in frame_plot.winfo_children():
        widget.destroy()

    canvas = FigureCanvasTkAgg(fig, master=frame_plot)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=1)
    toolbar = NavigationToolbar2Tk(canvas, frame_plot)
    toolbar.update()
    canvas._tkcanvas.pack(fill=tk.BOTH, expand=1)
    current_fig = fig
    status_var.set("Grafik Sentimen diperbarui.")

# ---------- Frequency plot (embedded) ----------
def plot_freq():
    global current_fig
    if df is None:
        messagebox.showerror("Error", "Dataset belum dimuat!")
        return
    words = " ".join(df["Headline"].astype(str)).lower().split()
    freq = pd.Series(words).value_counts().head(15)
    fig = Figure(figsize=(6.8,3.2), dpi=100)
    ax = fig.add_subplot(111)
    freq.plot(kind="bar", ax=ax)
    ax.set_title("15 Kata Teratas")
    ax.set_xlabel("Kata")
    ax.set_ylabel("Frekuensi")
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")

    for widget in frame_plot.winfo_children():
        widget.destroy()

    canvas = FigureCanvasTkAgg(fig, master=frame_plot)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=1)
    toolbar = NavigationToolbar2Tk(canvas, frame_plot)
    toolbar.update()
    canvas._tkcanvas.pack(fill=tk.BOTH, expand=1)
    current_fig = fig
    status_var.set("Frekuensi kata diperbarui.")

# ---------- Best / Worst sentiment ----------
def show_best_worst():
    if df is None:
        messagebox.showerror("Error", "Dataset belum dimuat!")
        return
    df["Sentimen"] = df["Headline"].apply(safe_sentiment)
    df["Sentimen"] = pd.to_numeric(df["Sentimen"], errors='coerce').fillna(0.0)
    best = df.loc[df["Sentimen"].idxmax()]
    worst = df.loc[df["Sentimen"].idxmin()]
    txt = (f"📈 Paling Positif:\n{best['Headline']}\nSkor: {best['Sentimen']:.3f}\n\n"
           f"📉 Paling Negatif:\n{worst['Headline']}\nSkor: {worst['Sentimen']:.3f}")
    # tampil di window scrollable
    win = tk.Toplevel(root)
    win.title("Sentimen Terbaik & Terburuk")
    txtw = tk.Text(win, wrap='word', width=80, height=10)
    txtw.pack(fill=tk.BOTH, expand=1, padx=8, pady=8)
    txtw.insert(tk.END, txt)
    txtw.config(state='disabled')

# ---------- Filter by keyword (scrollable results) ----------
def filter_keyword():
    if df is None:
        messagebox.showerror("Error", "Dataset belum dimuat!")
        return
    keyword = entry_keyword.get().strip().lower()
    if not keyword:
        messagebox.showerror("Error", "Masukkan keyword untuk filter.")
        return
    hasil = df[df["Headline"].str.lower().str.contains(keyword, na=False)]
    win = tk.Toplevel(root)
    win.title(f"Hasil filter: {keyword}")
    txtw = tk.Text(win, wrap='word', width=80, height=20)
    txtw.pack(fill=tk.BOTH, expand=1, padx=8, pady=8)
    if hasil.empty:
        txtw.insert(tk.END, "Tidak ada headline yang cocok.")
    else:
        for i, row in hasil.iterrows():
            txtw.insert(tk.END, f"{i+1}. {row['Headline']}\n\n")
    txtw.config(state='disabled')

# ---------- Dark Mode ----------
def toggle_darkmode():
    global dark_mode
    dark_mode = not dark_mode
    if dark_mode:
        style.theme_use('clam')
        bg = "#2e2e2e"; fg = "#ffffff"; btn_bg = "#3a3a3a"
    else:
        style.theme_use('default')
        bg = "#f7f7f7"; fg = "#000000"; btn_bg = None

    root.configure(bg=bg)
    for w in root.winfo_children():
        try:
            w.configure(background=bg)
        except:
            pass
    # style for ttk
    style.configure('TFrame', background=bg)
    style.configure('TLabel', background=bg, foreground=fg)
    style.configure('TButton', background=btn_bg, foreground=fg)
    style.configure('TEntry', fieldbackground="#ffffff" if not dark_mode else "#3a3a3a", foreground=fg)

# ---------- Layout & GUI ----------
root = tk.Tk()
root.title("Aplikasi NLP GUI — Upgrade")
root.geometry("980x700")
style = ttk.Style()

# Top frame (generate / load)
frame_top = ttk.Frame(root, padding=(10,10))
frame_top.pack(fill=tk.X)

ttk.Label(frame_top, text="Jumlah headline:", font=("Segoe UI", 10)).grid(row=0, column=0, sticky=tk.W, padx=4)
entry_jumlah = ttk.Entry(frame_top, width=12)
entry_jumlah.grid(row=0, column=1, padx=4)
btn_generate = ttk.Button(frame_top, text="Generate CSV", command=generate_dataset)
btn_generate.grid(row=0, column=2, padx=6)
btn_load = ttk.Button(frame_top, text="Load CSV", command=load_csv)
btn_load.grid(row=0, column=3, padx=6)

# Keyword filter
ttk.Label(frame_top, text="Filter (keyword):", font=("Segoe UI", 10)).grid(row=1, column=0, sticky=tk.W, pady=8)
entry_keyword = ttk.Entry(frame_top, width=30)
entry_keyword.grid(row=1, column=1, columnspan=2, sticky=tk.W, padx=4)
btn_filter = ttk.Button(frame_top, text="Cari", command=filter_keyword)
btn_filter.grid(row=1, column=3, padx=6)

# Middle frame (preview + controls)
frame_middle = ttk.Frame(root, padding=(10,6))
frame_middle.pack(fill=tk.BOTH, expand=False)

# Preview (left)
frame_left = ttk.LabelFrame(frame_middle, text="Preview (10 headline)", padding=(8,8))
frame_left.grid(row=0, column=0, sticky="nsew", padx=8, pady=4)
txt_preview = tk.Text(frame_left, width=50, height=12, wrap='word')
txt_preview.pack(fill=tk.BOTH, expand=1)

# Controls (right)
frame_right = ttk.LabelFrame(frame_middle, text="Analisis & Kontrol", padding=(8,8))
frame_right.grid(row=0, column=1, sticky="nsew", padx=8, pady=4)
btn_wc = ttk.Button(frame_right, text="WordCloud", command=show_wordcloud)
btn_wc.pack(fill=tk.X, pady=4)
btn_sent = ttk.Button(frame_right, text="Grafik Sentimen", command=plot_sentiment)
btn_sent.pack(fill=tk.X, pady=4)
btn_freq = ttk.Button(frame_right, text="Frekuensi Kata", command=plot_freq)
btn_freq.pack(fill=tk.X, pady=4)
btn_bestworst = ttk.Button(frame_right, text="Sentimen Terbaik & Terburuk", command=show_best_worst)
btn_bestworst.pack(fill=tk.X, pady=8)
btn_toggle = ttk.Button(frame_right, text="Toggle Dark Mode", command=toggle_darkmode)
btn_toggle.pack(fill=tk.X, pady=8)

# Bottom frame (plot area)
frame_plot = ttk.Frame(root, padding=(10,6))
frame_plot.pack(fill=tk.BOTH, expand=1, padx=10, pady=6)

# Status bar
status_var = tk.StringVar(value="Siap")
status_bar = ttk.Label(root, textvariable=status_var, relief=tk.SUNKEN, anchor=tk.W, padding=(8,4))
status_bar.pack(fill=tk.X, side=tk.BOTTOM)

# initial preview
refresh_preview()

root.mainloop()
