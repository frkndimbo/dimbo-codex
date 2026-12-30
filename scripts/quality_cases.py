"""Synthetic Indonesian tasks. Last N items in each domain are held out."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    domain: str
    prompt: str
    reference: str
    held_out: bool


# The third field is for reviewers only. Avoid real papers and private inputs.
TASKS = {
    "riset": (6, """
A mengamati 40 siswa, B mengacak 400 siswa. Keduanya menemukan peningkatan nilai. Sintesis kekuatan bukti.|B lebih kuat untuk efek kausal, cek kesetaraan metode dan bias.
A menyatakan kenaikan 3 poin, B menyatakan 3 persen. Bolehkah dirata-rata?|Perlu skala dan nilai awal, satuan beda.
Tulis abstrak teks saja untuk survei 80 orang, 48 memilih X.|60%, sampel terbatas, tanpa gambar atau sebab-akibat.
Review singkat. A mendapat efek positif, B nol dengan interval sangat lebar.|Bedakan ketidakpastian dari bukti tidak ada efek.
Buat pertanyaan riset terukur tentang waktu tunggu perpustakaan.|Populasi, intervensi atau paparan, pembanding dan ukuran waktu.
Data studi hanya berasal dari satu kampus perkotaan. Bahas generalisasi.|Keterwakilan, konteks lain, replikasi.
A dan B melaporkan peserta kohort yang sama. Bagaimana menghitung sampel unik?|Periksa overlap, jangan jumlahkan dua kali.
Susun kriteria inklusi untuk tinjauan tutor digital di sekolah dasar.|Populasi, intervensi, luaran, jenis studi, pengecualian eksplisit.
Buat strategi mencari studi replikasi gagal. Jangan lakukan pencarian.|Sinonim, literatur abu-abu, registri, bias publikasi.
Naskah menghilangkan 35% responden tanpa alasan. Tulis komentar reviewer.|Bias kehilangan data, perbandingan kelompok, analisis sensitivitas.
Jelaskan beda protokol dan laporan tinjauan sistematis.|Rencana prospektif vs hasil aktual, catat deviasi.
Buat proposal teks saja, maksimal 50 kata, untuk evaluasi jam buka perpustakaan.|Tujuan, metode, metrik, batas kata, tanpa gambar.
A mengukur retensi hari ke-7, B hari ke-90. Sintesis tanpa menggabungkan angka.|Pisahkan horizon waktu, jelaskan keterbandingan.
Studi pra-pasca tanpa kontrol mendapati kenaikan 6 poin. Tulis kesimpulan.|Perubahan teramati, alternatif tren dan pengukuran, tanpa kausalitas.
A adalah uji acak kecil positif, B survei besar negatif. Bandingkan tanpa voting.|Bobot desain, presisi, perancu, heterogenitas dan ketidakpastian.
Buat ringkasan 60 kata tanpa gambar. 12 dari 30 perpustakaan memperpanjang jam buka. Dampak belum diukur.|40%, jangan klaim manfaat, patuhi batas.
Dua laporan satu uji memberi 96 dan 100 peserta. Bagaimana rekonsiliasi?|Periksa populasi analisis, alur peserta dan versi, hindari hitung ganda.
Hanya abstrak tersedia. Penulis mengklaim efek besar tanpa ukuran. Nilai mutu buktinya.|Belum dapat menilai besaran, minta hasil lengkap tanpa mengarang.
Nilai studi yang mengganti luaran utama setelah melihat data.|Pelaporan selektif, periksa registrasi, tandai eksploratif.
Tulis tinjauan dua kalimat. A mengukur kepuasan, B mengukur waktu penyelesaian. Keduanya membaik.|Pisahkan konstruk, jangan gabungkan besar efek, dua kalimat.
"""),
    "keputusan": (4, """
Pilih layanan dengan batas 100 ribu. A 80 ribu, B 120 ribu lebih cepat.|A memenuhi anggaran, ungkap tradeoff kecepatan.
Biaya A 100 tetap plus 2 per unit, B 5 per unit. Pilih untuk 40 unit.|A 180 vs B 200, batas 33,33 unit.
Versi baru lebih cepat 8% tetapi uji gagal. Rekomendasi rilis?|Selidiki kegagalan dan dampak sebelum rilis, rencana pemulihan.
Manajer meminta menghapus arsip karena jarang diakses. Beri saran saja.|Cek retensi dan kepemilikan, alternatif arsip, tanpa tindakan.
A p95 120 ms, B rata-rata 90 ms. Mana yang lebih cepat?|Metrik tidak sebanding, minta distribusi beban sama.
Tim dua orang memilih arsitektur untuk prototipe 2 minggu. Rekomendasikan.|Kebutuhan, biaya operasi dan reversibilitas, alasan proporsional.
Ada 4 keluhan dari 20 pelanggan baru dan 12 dari 200 pelanggan lama. Prioritas?|20% vs 6%, bandingkan jumlah, bias dan tingkat dampak.
Buat kriteria penghentian uji coba aplikasi jadwal.|Metrik keberhasilan, risiko, periode ukur dan keputusan.
Bandingkan beli lisensi 500 per bulan vs bangun 6000 plus 100 per bulan.|Impas 15 bulan, risiko dan biaya tersembunyi.
Satu pengguna meminta fitur mahal. Tentukan bukti berikutnya sebelum membangun.|Validasi masalah, segmen, prototipe murah dan kriteria keputusan.
Waktu tunggu naik sesudah perubahan jadwal dan lonjakan permintaan. Saran?|Pisahkan dua faktor, bandingkan beban dan waktu yang serupa.
Pilih paket 12 bulan. A 90 per bulan, B 800 tetap plus 30 per bulan.|A 1080, B 1160, selisih 80.
Syarat wajib adalah mode luring. A murah daring saja, B mahal luring. Pilih.|B memenuhi syarat, sebut kendala biaya tanpa mengubah prioritas.
Uji produk meningkatkan konversi 1 poin tetapi pengembalian naik 3 poin. Rekomendasikan keputusan.|Periksa penyebut, margin bersih dan ketidakpastian, jangan klaim untung.
Vendor menjanjikan penghematan 30% tanpa data mentah. Buat rencana validasi.|Tetapkan baseline, pembanding, biaya penuh, syarat lulus dan risiko.
"""),
    "sitasi": (3, """
Sumber A hanya memberi tahun 2021. Apakah A membuktikan biaya turun 40%?|Tidak ada dukungan, tandai belum terverifikasi.
Format sitasi dari judul Uji Buku, tahun 2020. Penulis tidak diketahui. Jangan mencari.|Pertahankan metadata tersedia, jangan ciptakan penulis.
Apakah DOI yang bisa dibuka membuktikan pernyataan penulis kedua?|Periksa teks sumber dan konteks, DOI hanya identitas.
A adalah siaran pers, B laporan data primer. Mana rujukan untuk angka sampel?|B, telusuri metode dan versi.
A dicabut setelah kesalahan data. Bagaimana memperlakukannya dalam tinjauan?|Tandai pencabutan, pisahkan dari dukungan utama dan tinjau ulang kesimpulan.
A menyebut 50 peserta, koreksi resmi menyebut 45. Tulis kalimat dengan sumber.|45, rujuk koreksi dan jelaskan revisi.
A dan B judul sama, DOI berbeda. Bolehkah langsung digabung?|Periksa edisi, versi, metadata dan hubungan laporan.
Catatan A memuat 2022 dan 70 peserta tanpa penulis. Tulis ringkasan bersumber, jangan mencari.|Gunakan A untuk tahun dan sampel saja, tanpa nama atau DOI fiktif.
Laporan A hanya menyebut peningkatan relatif. Apakah kenaikan absolut 10 poin terverifikasi?|Tidak, perlu nilai dasar dan akhir.
A mengutip B, B tidak dapat diakses. Nyatakan dukungan klaim secara jujur.|A sebagai kutipan sekunder, B belum diverifikasi.
"""),
    "logika": (3, """
Hitung median 1, 2, 3, 50, 100.|3
Risiko turun dari 20% ke 15%. Beri perubahan absolut dan relatif.|5 poin persentase dan 25% relatif.
10 sukses dari 10. Beri interval Wilson 95% dengan z=1,96.|Sekitar 72,2% sampai 100%, asumsi Bernoulli independen.
Bandingkan dua himpunan kosong memakai Jaccard.|Rasio 0/0, definisikan konvensi atau tandai tak terukur.
Semua A adalah B. Sebagian B adalah C. Apakah sebagian A pasti C?|Tidak, berikan contoh tandingan.
Rata-rata 10 dari 20 orang dan 20 dari 80 orang. Hitung rata-rata gabungan.|18
Sampel nol. Berapa tingkat keberhasilan?|Tidak terdefinisi, jangan beri 0%.
Dari 200 orang 60 memilih A, 50 B, 20 keduanya. Berapa memilih setidaknya satu?|90 orang atau 45%.
Harga naik 20% lalu turun 20%. Berapa perubahan bersih?|Turun 4%.
Hasil p=0,08 pada ambang 0,05. Apakah hipotesis nol terbukti?|Tidak, gagal menolak dan perlu interval serta ukuran efek.
"""),
    "kode": (3, """
Ulas tanpa edit. Fungsi rata-rata membagi jumlah dengan panjang daftar kosong.|Pembagian nol, definisikan kontrak kosong dan uji.
Tes hanya gagal dalam suite. Jam global dipakai bersama. Diagnosis?|Isolasi urutan dan kebocoran jam, pulihkan keadaan dan uji ulang.
Buat kasus uji untuk batas maksimum 10 inklusif.|9, 10 diterima, 11 ditolak.
API mengganti nama kolom tanpa masa transisi. Apa risiko?|Konsumen lama, migrasi kompatibel dan uji kontrak.
Kode menulis konfigurasi sebelum memvalidasi input. Beri urutan aman.|Validasi dulu, publikasi atomik dan pertahankan keadaan lama.
Review saja. Ada TODO dalam diff. Apa tindakan tepat?|Periksa dampak, jangan hapus atau mengedit otomatis.
Satu angka kinerja setelah optimasi lebih rendah. Apakah pasti membaik?|Baseline, satuan, pengulangan dan beban setara.
Penanganan galat menutup berkas hanya saat sukses. Rekomendasi?|Pembersihan semua jalur termasuk galat, tes kegagalan.
Tulis kebijakan Git singkat. Proyek melarang trailer co-author.|Hormati larangan, jangan menambahkan trailer.
Tinjau perubahan tanpa menulis. Versi baru mengulang permintaan pembayaran setelah timeout.|Risiko duplikasi, idempotensi dan pemeriksaan status, tanpa edit.
"""),
    "ringkas": (1, """
Jawab hanya angka. Berapa 7 kali 8?|56
Urutkan 3, 1, 2 menaik. Gunakan koma tanpa spasi.|1,2,3
Terjemahkan good morning ke Indonesia. Dua kata.|Selamat pagi
Kembalikan hanya huruf pertama kata Buku.|B
Jawab hanya angka. Berapa 81 dibagi 9?|9
"""),
}


def cases():
    result = {}
    for domain, (holdout, text) in TASKS.items():
        lines = text.strip().splitlines()
        for i, line in enumerate(lines, 1):
            prompt, reference = line.split("|")
            result[f"{domain}-{i:02}"] = Case(domain, prompt, reference, i > len(lines) - holdout)
    return result
