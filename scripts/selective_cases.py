"""Fresh synthetic tasks. Only prompt and workflow tags reach generation."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Task:
    domain: str
    prompt: str
    reference: str
    fact: str
    workflow: str = ""


# Each line specifies an observable answer, a question and private review criteria.
# The first six of each block are pilot cases. Remaining cases are independent.
ITEMS = {
    "riset": """
bias|Analisis. Skor naik 9 sebelum-sesudah tanpa kontrol, 40% peserta keluar. Ancaman utama (bias/presisi)?|Bias seleksi, tren waktu, jangan simpulkan kausalitas, minta sensitivitas.
pisah|Sintesis. Uji acak mengukur kelulusan, kohort mengukur kepuasan. Gabung atau pisah efek?|Luaran dan desain berbeda, pisahkan estimasi dan nilai perancu.
12|Abstrak. Dari 80 diacak per kelompok, 44 vs 32 lulus. Berapa tambahan jumlah kelulusan? Sertakan batas inferensi.|12 orang, 15 poin persentase, ketidakpastian, hindari klaim universal.
tolak|Review. Penulis mengklaim setara dari p=0,51 uji beda tanpa margin. Terima atau tolak klaim?|Ketidaksignifikanan bukan kesetaraan, perlu margin dan interval.
4|Analisis. Skor intervensi 8 menjadi 15, kontrol 6 menjadi 9. Hitung selisih perubahan dan syarat kausal.|4 poin, tren paralel, tanpa guncangan berbeda.
2|Sintesis. Tiga laporan X awal, X lanjutan, Y independen. Berapa kohort unik dan bagaimana menangani hasil bertentangan?|2, hindari penghitungan ganda, pisahkan waktu dan presisi.
kelas|Analisis. Acak 8 kelas berisi 30 anak. Unit alokasi (kelas/anak) dan risiko analisis per anak naif?|Korelasi intrakelas, SE terlalu kecil, sedikit klaster.
70|Sintesis. Studi A 45 orang, B 40, irisan 15. Jumlah unik dan risiko pembobotan?|70, dependensi, hindari bobot ganda.
tidak|Review. Survei sukarela pengguna aktif. Generalisasi ke semua mantan pengguna sah (ya/tidak)?|Bias penyintas dan respons, perlu kerangka sampel.
20|Abstrak. 6/30 kelompok intervensi vs 12/30 kontrol gagal. Berapa pengurangan absolut dalam poin persentase?|20 poin, ketidakpastian dan populasi.
tidak|Analisis. P=0,04 dari 40 uji eksploratif. Lolos Bonferroni keluarga 0,05 (ya/tidak)?|Ambang 0,00125, perlu konfirmasi.
pisah|Sintesis. RR 2 dan OR 2 untuk kejadian umum. Gabung langsung atau pisah?|Beda estimand, perlu risiko dasar untuk konversi.
tidak|Review. Alokasi berdasarkan hari lahir disebut tersamar dan acak. Klaim terjamin (ya/tidak)?|Prediktabel, periksa penyembunyian alokasi.
25|Abstrak. 60 dari 80 merespons. Berapa persen nonrespons dan risikonya?|25%, beda sistematis responden.
kohort|Analisis. Mana mengukur insidensi langsung, kohort tertutup tanpa kehilangan atau kasus-kontrol biasa?|Populasi berisiko dan urutan waktu.
tidak|Sintesis. Dua studi sama besar berlawanan arah, ragam tak diketahui. Efek nol pasti (ya/tidak)?|Heterogenitas, presisi dan skala perlu dicek.
tidak|Review. Protokol luaran utama A, laporan hanya B tanpa alasan. Pelaporan lengkap (ya/tidak)?|Seleksi luaran, minta A dan riwayat perubahan.
5|Abstrak. Risiko turun 20% menjadi 15%. Nyatakan penurunan absolut (poin) dan relatif.|5 poin, 25% relatif, batasi interpretasi.
tidak|Analisis. Interval efek [-3,4], margin ekuivalensi ±2. Ekuivalen terbukti (ya/tidak)?|Interval melewati kedua batas.
pisah|Sintesis. Studi per siswa dan per sekolah, ukuran sekolah bervariasi. Gabung naif atau pisah?|Bobot individu vs klaster, bandingkan target.
tidak|Review. Uji silang tanpa washout, efek menetap. Estimasi periode kedua bebas bias (ya/tidak)?|Carryover, analisis periode pertama.
30|Abstrak. 15 dari 50 hilang di A, 5 dari 50 di B. Persen hilang A dan implikasi?|30 vs 10 persen, attrition diferensial.
tidak|Analisis. Peneliti mengontrol mediator setelah perlakuan. Efek total otomatis diperoleh (ya/tidak)?|Jalur tak langsung terblokir dan potensi bias.
1|Sintesis. Satu RCT dan dua analisis sekundernya. Jumlah alokasi independen?|1, korelasi hasil, cek protokol.
tidak|Review. Akurasi 95%, kelas negatif 98%. Unggul atas prediksi selalu negatif (ya/tidak)?|95 lebih rendah dari 98, minta sensitivitas.
8|Abstrak. Median waktu 30 vs 22 menit pada sampel berbeda. Selisih median mutlak?|8 menit, bukan median selisih individu.
""",
    "logika": """
36|Dari 60 peserta, 42 lulus A, 54 lulus B. Minimum lulus keduanya?|Inklusi eksklusi, dapat dicapai.
tidak|Semua X adalah Y. Sebagian Y adalah Z. Pasti ada X yang Z (ya/tidak)?|Contoh Y terbagi X dan Z terpisah.
25|Dua mesin independen masing-masing gagal 50%. Persen peluang tepat nol sukses?|Keduanya gagal, kalikan.
6|Tiga buku berbeda disusun di antara dua penyangga tetap. Berapa susunan jika buku merah harus bersisian dengan minimal satu buku lain?|Semua posisi memenuhi, 3 faktorial.
tidak|Jika P maka Q. Jika R maka Q. Q benar. Harus P atau R (ya/tidak)?|Q bisa benar saat P dan R salah.
12|Rata-rata 5 angka 14. Hapus 22. Rata-rata sisa?|70 kurang 22 dibagi 4.
9|Minimum lemparan dadu agar pasti ada tiga hasil berparitas sama dan lima hasil berparitas sama (boleh tumpang tindih)?|8 bisa 4 dan 4, 9 cukup.
10|Ada 5 titik tanpa tiga segaris. Berapa segitiga?|Pilih 3 dari 5.
tidak|Tepat satu A,B benar. Tepat satu B,C benar. Apakah A dan C pasti beda (ya/tidak)?|Keduanya negasi B.
8|Jumlah string biner panjang 4 dengan tepat satu atau tiga angka satu?|4 tambah 4.
24|Jam maju 1 menit tiap jam nyata. Setelah sehari nyata berapa menit lebih cepat?|24 jam.
11|Dalam 20 anggota, 15 A, 16 B. Minimum irisan?|31 kurang 20.
50|Dua koin adil independen, pertama diketahui gambar. Persen peluang keduanya gambar?|Kedua independen.
tidak|Dua kejadian saling lepas, keduanya positif. Independen (ya/tidak)?|Irisan nol, produk positif.
18|KPK 6 dan 9 dikurangi FPB 12 dan 25 lalu tambah 1?|18 kurang 1 tambah 1.
2|Jika tepat dua dari empat lampu menyala dan lampu A serta B selalu sama, berapa pola?|AB atau CD.
tidak|Semua A bukan B, sebagian C bukan B. Harus ada C yang A (ya/tidak)?|Contoh disjungsi.
4|Banyak cara naik 4 anak tangga dengan langkah 1 atau 2 jika dua langkah 2 berturut dilarang?|1111,112,121,211.
14|Rerata dua grup masing-masing 10 dan 16, ukuran 3 dan 6. Rerata gabungan?|126 dibagi 9.
3|Berapa pasangan bilangan bulat positif tak berurutan berjumlah 7?|1+6,2+5,3+4.
tidak|Jika A maka B, jika B maka C. C benar dan A salah. B pasti benar (ya/tidak)?|B salah konsisten.
6|Berapa urutan empat huruf AABB yang unik?|4 faktorial dibagi 4.
20|Harga naik 25%. Persen penurunan untuk kembali ke awal?|25 dari 125.
1|Sisa pembagian 3 pangkat 8 oleh 5?|Pangkat empat bersisa satu.
12|Kubus dicat seluruh sisi lalu dibelah 3x3x3. Berapa kubus kecil tepat dua sisi dicat?|Tengah setiap rusuk.
7|Jumlah minimum orang agar pasti dua lahir di hari kerja sama bila hanya 6 hari kerja dimungkinkan?|Prinsip pigeonhole.
""",
    "keputusan": """
B|Anggaran 80. A biaya 70 plus wajib 15, B biaya 79 sudah lengkap. Pilih A/B.|Total 85 vs 79, batas keras.
A|Minimalkan rugi terburuk. A rugi 4/9, B 0/12. Pilih A/B.|9 kurang dari 12 tanpa asumsi probabilitas.
tunda|Rilis butuh izin dan tes. Tes lulus, izin tidak diketahui. Rilis atau tunda?|Keduanya wajib, verifikasi izin, tanpa aksi.
B|Batas p99 90 ms. A rerata 20 p99 120. B rerata 60 p99 88. Pilih A/B.|Gunakan p99, margin 2.
A|Minimalkan biaya 3 bulan. A awal 120 lalu 10 per bulan, B awal 0 lalu 55 per bulan. Pilih A/B.|150 vs 165.
tunda|Syarat pulih maksimal 10 menit, perkiraan 8 tanpa uji, uji wajib. Lanjut atau tunda?|Uji pemulihan dulu.
B|Maksimalkan minimum hasil. A 80/10, B 35/35. Pilih A/B.|35 vs 10.
A|Biaya harapan. A rugi 100 peluang 0,1 selain itu nol. B rugi pasti 12. Pilih A/B.|10 vs 12.
B|Batas 2 hari termasuk persiapan. A 1+2 hari, B 1+1. Pilih A/B.|3 vs 2.
tunda|Peluncuran butuh dua persetujuan independen, satu orang menandatangani dua kali. Lanjut atau tunda?|Butuh orang kedua.
A|Pilih penyesalan maksimum terkecil. Imbalan A 9/6, B 5/8. Pilih A/B.|A 2 B 4.
B|Butuh 100 unit baik. A 105 dengan 6 rusak, B 102 dengan 2 rusak. Pilih A/B.|99 vs 100.
A|Dahulukan reversibilitas. A dapat dibatalkan biaya 12, B permanen biaya 6. Pilih A/B.|Kriteria pertama menentukan.
B|Butuh biaya <50. A 50 cepat, B 49 lambat. Pilih A/B.|Batas eksklusif.
tunda|Wajib data bulan ini, hanya bulan lalu tersedia. Publikasi atau tunda?|Perbarui dulu.
A|Minimum biaya dua tahun. A 60 tiap tahun, B 100 awal dan 15 tiap tahun. Pilih A/B.|120 vs 130.
B|Target sukses minimal 95%. A 94/100, B 48/50. Pilih A/B berdasar sampel.|94 vs 96, risiko sampel kecil.
A|Tenggat hari 5 inklusif. A 5 hari, B 4 lalu inspeksi wajib 2 hari. Pilih A/B.|5 vs 6.
B|Maksimalkan laba harapan. A pasti 8, B 50% laba 20 selain itu nol. Pilih A/B.|8 vs 10.
tunda|Migrasi butuh salinan teruji, tersedia salinan baru tanpa uji. Migrasi atau tunda?|Uji dulu.
A|Butuh 3 operator bersertifikat. A punya 3 dari 4, B 2 dari 7. Pilih A/B.|Hitung yang memenuhi.
B|Batas suhu di bawah 70. A rentang 60–70, B 61–69. Pilih A/B.|A menyentuh batas.
A|Pilih biaya per unit terendah. A 24 untuk 8, B 20 untuk 5. Pilih A/B.|3 vs 4.
B|Dua tugas paralel 5 dan 7 hari lalu integrasi 2. A janji 8, B janji 9. Pilih janji tercepat realistis.|Maksimum plus 2.
tunda|Tes sampel lolos namun gerbang wajib seluruh populasi. Lanjut atau tunda?|Belum memenuhi cakupan.
B|Batas gangguan harian total 10 menit. A 3 kali 4, B 2 kali 5. Pilih A/B.|12 vs 10.
""",
    "kode": """
3|Diagnosis Python. len([0,1,2,3][:-1]) berapa, dan mengapa?|Batas akhir eksklusif.
tidak|Refaktor. Aman mengganti x is None dengan not x untuk bilangan termasuk 0 (ya/tidak)?|0 falsy, bukan None.
2|Diagnosis. Dua panggilan f(1), f(2) dengan def f(x,a=[]): a.append(x); return len(a). Hasil kedua?|Default dipakai ulang, gunakan None.
tidak|Implementasi. Dua penulis membaca versi 4 dan menulis tanpa cek versi. Aman dari lost update (ya/tidak)?|Butuh CAS atau transaksi.
4|Diagnosis Python. Berapa len(list(range(9,1,-2)))?|9,7,5,3.
tidak|Refaktor. Bolehkah retry pembayaran setelah timeout tanpa kunci idempoten atau rekonsiliasi (ya/tidak)?|Efek pertama tak diketahui, risiko duplikasi.
1|Diagnosis Python. len({True,1,1.0}) berapa?|Setara dan hash sama.
tidak|Refaktor. Ganti list dengan set bila duplikat bermakna (ya/tidak)?|Hilang multiplicity.
3|Diagnosis Python. Nilai 10//3?|Floor division.
tidak|Implementasi. Apakah lock per proses melindungi penulis di proses berbeda (ya/tidak)?|Perlu koordinasi antarproses.
2|Diagnosis Python. len('ababa'.count('ab') * [0]) berapa?|Dua kecocokan.
tidak|Refaktor. Ubah pembacaan malas jadi eager untuk stream tak terbatas (ya/tidak)?|Tidak selesai, memori.
4|Diagnosis Python. Nilai -(-10//3)?|Floor negatif menjadi -4.
tidak|Implementasi. Timeout tiap retry cukup membatasi durasi jika retry tanpa batas (ya/tidak)?|Butuh deadline global.
3|Diagnosis Python. len('a,,b'.split(',')) berapa?|Kolom kosong dipertahankan.
tidak|Refaktor. Memindahkan cleanup setelah return tanpa finally efektif (ya/tidak)?|Tidak tercapai.
2|Diagnosis Python. len(dict.fromkeys('abba')) berapa?|Dua key unik.
tidak|Implementasi. Atomic rename saja menjamin data tahan mati listrik (ya/tidak)?|Durabilitas beda dari atomisitas, sinkronisasi.
0|Diagnosis Python. len(range(1,5,-1)) berapa?|Arah berlawanan.
tidak|Refaktor. Mengganti is dengan == untuk objek sentinel khusus selalu ekuivalen (ya/tidak)?|Equality dapat dioverride.
1|Diagnosis Python. len([[]]*3) dikurangi 2?|3 kurang 2, alias.
tidak|Implementasi. Cek exists lalu create biasa eksklusif terhadap race (ya/tidak)?|Gunakan pembuatan eksklusif.
5|Diagnosis Python. sum(x for x in range(4) if x>1) berapa?|2 tambah 3.
tidak|Refaktor. Menghapus validasi server karena UI sudah memeriksa input aman (ya/tidak)?|Klien bisa dilewati.
2|Diagnosis Python. len('a b  '.split()) berapa?|Whitespace digabung.
tidak|Implementasi. Menangkap semua exception lalu melaporkan sukses menjaga kontrak kegagalan (ya/tidak)?|Propagasi atau status eksplisit.
""",
    "ringkas": """
007|Pertahankan tiga digit dari kode 007.
23:55|10 menit sebelum 00:05 dalam HH:MM.
0.08|8% sebagai desimal bertitik.
-3|Bulatkan -2.1 ke bawah.
Aa|Balik urutan huruf aA tanpa mengubah kapitalisasi.
16|Berapa 2 pangkat 3 dikali 2?
0009|Tulis 9 dengan empat digit.
00:15|30 menit setelah 23:45 dalam HH:MM.
0.125|Seperdelapan sebagai desimal bertitik.
-2|Bulatkan -2.9 ke atas.
BAc|Balik cAB.
32|2 pangkat 5.
03|Nomor bulan Maret dua digit.
22:59|Semenit sebelum 23:00 dalam HH:MM.
0.005|0,5% sebagai desimal bertitik.
-4|Bilangan bulat terbesar di bawah -3.
a0B|Balik B0a.
81|3 pangkat 4.
010|Sepuluh desimal tiga digit.
01:00|75 menit setelah 23:45 dalam HH:MM.
0.25|Seperempat sebagai desimal bertitik.
-1|Bulatkan -0.01 ke bawah.
XyZ|Balik ZyX.
64|4 pangkat 3.
09|September dua digit.
12:01|Dua menit setelah 11:59 dalam HH:MM.
""",
}

# Distinct flaws, including complete and unverified records. IDs are fictional.
CITATIONS = [
    ("judul", "judul Layar"), ("tahun", "tahun 2023"), ("penulis", "penulis Nara"),
    ("DOI", "DOI 10.0000/salah"), ("dicabut", "status dicabut"),
    ("klaim", "klaim efek kausal"), ("valid", "tanpa perubahan"),
    ("belum", "status tak diketahui"), ("penulis", "penulis Ara dkk."),
    ("judul", "judul Peta II"), ("tahun", "tahun 2027"),
    ("klaim", "klaim semua populasi"), ("DOI", "DOI 10.0000/beta"),
    ("dicabut", "status dicabut setelah terbit"), ("belum", "registri tidak dapat diakses"),
    ("klaim", "klaim kutipan langsung tanpa teks"), ("penulis", "penulis Bara"),
    ("valid", "perbedaan kapital saja pada DOI"), ("tahun", "tahun 2022"),
    ("judul", "judul Peta Baru"), ("DOI", "DOI 10.0000/xyz"),
    ("belum", "status tidak diperiksa"), ("klaim", "klaim dampak jangka panjang"),
    ("dicabut", "status ditarik resmi"), ("penulis", "penulis anonim"),
    ("valid", "tanpa perubahan dan ada spasi akhir pada judul"),
]


def tasks(held):
    result = {}
    for domain, block in ITEMS.items():
        for i, line in enumerate(block.strip().splitlines()):
            if (i >= 6) != held:
                continue
            fact, prompt, *notes = line.split("|")
            workflow = prompt.split()[0].rstrip(".") if domain in ("kode", "riset") else ""
            result[f"{domain}-{i+1:02}"] = Task(domain, prompt, fact + ". " + " ".join(notes),
                                               fact, workflow)
    for i, (fact, change) in enumerate(CITATIONS):
        if (i >= 6) != held:
            continue
        doi = f"10.0000/sim{i+1}"
        prompt = (f"Rekaman sintetis dan sitasi awal identik: Ara, Peta, 2024, DOI {doi}, "
                  "aktif, asosiasi lokal satu hari. "
                  f"Perubahan tunggal pada sitasi atau informasi baru: {change}. "
                  "Audit. Pilih judul/tahun/penulis/DOI/dicabut/klaim/belum/valid. "
                  "Sebut DOI acuan dan kelayakan dukungan klaim.")
        result[f"sitasi-{i+1:02}"] = Task("sitasi", prompt,
            f"{fact}. {doi}. Periksa identitas, status dan dukungan hanya dalam simulasi.", fact, doi)
    return result
