from faker import Faker
import random
import csv
import os
import datetime

fake = Faker("id_ID")

def generate_headline():
    templates = [
        "Pemerintah {} mengumumkan kebijakan baru terkait {}",
        "{} meluncurkan inovasi baru di bidang {}",
        "Peneliti menemukan bahwa {} berdampak pada sektor {}",
        "Laporan terbaru menunjukkan peningkatan pada {} di {}",
        "{} menjadi perhatian publik setelah isu mengenai {}",
        "Perusahaan di {} mulai beralih ke teknologi {}",
        "{} mengeluarkan peringatan terkait {}",
        "Survei menunjukkan peningkatan minat pada {} sejak {}"
    ]

    kata1 = fake.word().capitalize()
    kata2 = fake.word()
    kota = fake.city()

    template = random.choice(templates)
    return template.format(kata1, kata2)

def main():
    jumlah = int(input("Berapa banyak headline yang ingin dibuat? "))

    os.makedirs("data", exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"data/headlines_{timestamp}.csv"

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Headline"])
        for _ in range(jumlah):
            writer.writerow([generate_headline()])

    print(f"Dataset berhasil dibuat: {filename}")

if __name__ == "__main__":
    main()
