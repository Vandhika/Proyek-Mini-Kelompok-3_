"""
Program Rekap Presensi Mahasiswa
Mata Kuliah: Dasar Pemrograman (Semester Ganjil 2026/2027)
Struktur data utama: list of dict
"""

BATAS_KEHADIRAN = 75.0


# Prompt AI: "Buatkan fungsi validasi input angka bulat dengan batas minimal dan maksimal di Python agar tidak error saat diinput huruf atau angka di luar rentang."
def minta_bilangan_bulat(pesan, minimal=None, maksimal=None):
    """
    Meminta dan memvalidasi input bilangan bulat dari pengguna.

    Kontrak:
    - Parameter:
        pesan (str): teks prompt yang ditampilkan ke pengguna.
        minimal (int | None): batas bawah nilai yang diperbolehkan (inklusif).
        maksimal (int | None): batas atas nilai yang diperbolehkan (inklusif).
    - Return:
        int: nilai bilangan bulat valid yang memenuhi batas.
    - Prasyarat:
        `minimal` dan `maksimal` (jika diisi) bertipe int dan minimal <= maksimal.
    - Kasus batas:
        Input huruf/simbol/kosong ditangani try-except ValueError; nilai < minimal atau
        > maksimal ditolak dan diminta ulang.
    """
    while True:
        teks = input(pesan).strip()
        try:
            angka = int(teks)
        except ValueError:
            print("Input harus berupa bilangan bulat. Silakan coba lagi.")
            continue

        if minimal is not None and angka < minimal:
            print(f"Nilai tidak boleh kurang dari {minimal}.")
            continue

        if maksimal is not None and angka > maksimal:
            print(f"Nilai tidak boleh lebih dari {maksimal}.")
            continue

        return angka


# Prompt AI: "Buatkan fungsi baca dan tulis data presensi mahasiswa ke file teks format CSV sederhana (nim|nama|hadir|total) menggunakan list of dict dan tangani jika file belum ada atau kosong."
def kelola_berkas_presensi(mode, nama_berkas, data_presensi=None):
    """
    Membaca data presensi dari berkas teks atau menyimpan rekap ke berkas teks.

    Kontrak:
    - Parameter:
        mode (str): "baca" untuk memuat data awal, "tulis" untuk menyimpan laporan rekap.
        nama_berkas (str): path/nama berkas teks (.txt).
        data_presensi (list[dict] | None): daftar data presensi saat mode="tulis".
    - Return:
        list[dict] jika mode="baca" (bisa kosong jika berkas belum ada/kosong);
        bool jika mode="tulis" (True jika berhasil disimpan, False jika gagal).
    - Prasyarat:
        `mode` bernilai "baca" atau "tulis"; `nama_berkas` string non-kosong.
    - Kasus batas:
        Berkas tidak ditemukan saat mode="baca" mengembalikan [] tanpa crash;
        baris kosong/rusak dilewati; data_presensi kosong tetap bisa ditulis laporannya.
    """
    if mode == "baca":
        hasil = []
        try:
            with open(nama_berkas, "r", encoding="utf-8") as berkas:
                for baris in berkas:
                    bersih = baris.strip()
                    if not bersih:
                        continue
                    bagian = bersih.split("|")
                    if len(bagian) != 4:
                        print(f"Lewati baris tidak sesuai format: {bersih}")
                        continue

                    nim, nama, hadir_str, total_str = [b.strip() for b in bagian]
                    if not nim or not nama:
                        print(f"Lewati baris dengan NIM atau nama kosong: {bersih}")
                        continue

                    try:
                        hadir = int(hadir_str)
                        total = int(total_str)
                    except ValueError:
                        print(f"Lewati baris dengan angka tidak valid: {bersih}")
                        continue

                    if total <= 0 or hadir < 0 or hadir > total:
                        print(f"Lewati baris di luar rentang presensi: {bersih}")
                        continue

                    hasil.append({
                        "nim": nim,
                        "nama": nama,
                        "hadir": hadir,
                        "total_pertemuan": total,
                    })
        except FileNotFoundError:
            print(f"Berkas '{nama_berkas}' belum ditemukan. Mulai dengan data kosong.")
        except OSError as err:
            print(f"Gagal membaca berkas '{nama_berkas}': {err}")
        return hasil

    if mode == "tulis":
        daftar = data_presensi if data_presensi is not None else []
        rekap = hitung_rekap_presensi(daftar)
        bermasalah = saring_presensi_rendah(rekap, BATAS_KEHADIRAN)
        try:
            with open(nama_berkas, "w", encoding="utf-8") as berkas:
                berkas.write("=== LAPORAN REKAP PRESENSI MAHASISWA ===\n")
                berkas.write(f"Ambang batas kehadiran: {BATAS_KEHADIRAN:.1f}%\n\n")
                if not rekap:
                    berkas.write("Data presensi masih kosong.\n")
                else:
                    berkas.write("Daftar Seluruh Mahasiswa:\n")
                    for mhs in rekap:
                        berkas.write(
                            f"- {mhs['nim']} | {mhs['nama']} | "
                            f"{mhs['hadir']}/{mhs['total_pertemuan']} | "
                            f"{mhs['persentase']:.1f}% | {mhs['status']}\n"
                        )
                    berkas.write("\nMahasiswa Kehadiran di Bawah 75%:\n")
                    if not bermasalah:
                        berkas.write("- Tidak ada\n")
                    else:
                        for mhs in bermasalah:
                            berkas.write(
                                f"- {mhs['nim']} | {mhs['nama']} ({mhs['persentase']:.1f}%)\n"
                            )
            return True
        except OSError as err:
            print(f"Gagal menyimpan laporan ke '{nama_berkas}': {err}")
            return False

    print("Mode berkas tidak dikenali.")
    return False


# Prompt AI: "Buatkan fungsi menghitung persentase kehadiran dari list dictionary mahasiswa dan memberi status lulus atau kurang berdasarkan ambang batas persentase."
def hitung_rekap_presensi(data_presensi, batas=BATAS_KEHADIRAN):
    """
    Menghitung persentase kehadiran dan status tiap mahasiswa.

    Kontrak:
    - Parameter:
        data_presensi (list[dict]): list berisi dict dengan kunci 'nim', 'nama',
            'hadir', dan 'total_pertemuan'.
        batas (float): batas minimal persentase kehadiran (default 75.0).
    - Return:
        list[dict]: salinan data mahasiswa yang sudah dilengkapi 'persentase' dan 'status'.
    - Prasyarat:
        Tiap item memiliki 'hadir' >= 0 dan 'total_pertemuan' > 0.
    - Kasus batas:
        `data_presensi` kosong mengembalikan []; `total_pertemuan` <= 0 diberi
        persentase 0.0 agar tidak ZeroDivisionError; nilai tepat sama dengan `batas`
        (misalnya 75.0%) dianggap memenuhi syarat.
    """
    hasil_rekap = []
    for item in data_presensi:
        hadir = item.get("hadir", 0)
        total = item.get("total_pertemuan", 0)

        if total <= 0:
            persentase = 0.0
        else:
            persentase = (hadir / total) * 100.0

        status = "Memenuhi (>=75%)" if persentase >= batas else "Kurang (<75%)"

        salinan = dict(item)
        salinan["persentase"] = persentase
        salinan["status"] = status
        hasil_rekap.append(salinan)

    return hasil_rekap


def saring_presensi_rendah(data_rekap, batas=BATAS_KEHADIRAN):
    """
    Menyaring mahasiswa yang persentase kehadirannya berada di bawah batas.

    Kontrak:
    - Parameter:
        data_rekap (list[dict]): list hasil rekap yang memiliki kunci 'persentase'.
        batas (float): ambang batas persentase (default 75.0).
    - Return:
        list[dict]: daftar mahasiswa dengan persentase < batas.
    - Prasyarat:
        Setiap elemen memiliki kunci 'persentase' bertipe int atau float.
    - Kasus batas:
        List kosong mengembalikan []; persentase tepat di angka `batas` (75.0%)
        TIDAK ikut masuk karena syaratnya strictly di bawah `batas`.
    """
    return [mhs for mhs in data_rekap if mhs.get("persentase", 0.0) < batas]


def minta_teks_wajib(pesan):
    """Meminta input teks non-kosong agar NIM atau nama tidak kosong."""
    while True:
        nilai = input(pesan).strip()
        if nilai:
            return nilai
        print("Input tidak boleh kosong. Silakan isi kembali.")


def tambah_mahasiswa(data_presensi):
    """Menambahkan satu data mahasiswa baru setelah divalidasi."""
    nim = minta_teks_wajib("Masukkan NIM: ")
    nama = minta_teks_wajib("Masukkan Nama Mahasiswa: ")
    total = minta_bilangan_bulat("Masukkan Total Pertemuan (> 0): ", minimal=1)
    hadir = minta_bilangan_bulat(
        f"Masukkan Jumlah Hadir (0 - {total}): ", minimal=0, maksimal=total
    )

    data_presensi.append({
        "nim": nim,
        "nama": nama,
        "hadir": hadir,
        "total_pertemuan": total,
    })
    print("Data presensi mahasiswa berhasil ditambahkan.")


def tampilkan_daftar(judul, daftar_rekap):
    """Menampilkan tabel ringkas rekap presensi di terminal."""
    print(f"\n--- {judul} ---")
    if not daftar_rekap:
        print("Belum ada data untuk ditampilkan.")
        return

    for idx, mhs in enumerate(daftar_rekap, start=1):
        print(
            f"{idx}. [{mhs['nim']}] {mhs['nama']} - "
            f"Hadir: {mhs['hadir']}/{mhs['total_pertemuan']} "
            f"({mhs['persentase']:.1f}%) -> {mhs['status']}"
        )


def jalankan_program():
    """Menjalankan menu utama program pengolah data rekap presensi."""
    berkas_input = "data_presensi.txt"
    berkas_output = "laporan_presensi.txt"
    data_presensi = kelola_berkas_presensi("baca", berkas_input)

    while True:
        print("\n=== PROGRAM REKAP PRESENSI MAHASISWA ===")
        print("1. Tambah data presensi mahasiswa")
        print("2. Lihat rekap presensi lengkap")
        print("3. Lihat daftar kehadiran di bawah 75%")
        print("4. Simpan laporan ke berkas teks")
        print("5. Keluar")

        pilihan = input("Pilih menu (1-5): ").strip()

        if pilihan == "1":
            tambah_mahasiswa(data_presensi)
        elif pilihan == "2":
            rekap = hitung_rekap_presensi(data_presensi, BATAS_KEHADIRAN)
            tampilkan_daftar("Rekap Presensi Lengkap", rekap)
        elif pilihan == "3":
            rekap = hitung_rekap_presensi(data_presensi, BATAS_KEHADIRAN)
            rendah = saring_presensi_rendah(rekap, BATAS_KEHADIRAN)
            tampilkan_daftar("Mahasiswa Kehadiran < 75%", rendah)
        elif pilihan == "4":
            if kelola_berkas_presensi("tulis", berkas_output, data_presensi):
                print(f"Laporan berhasil disimpan ke '{berkas_output}'.")
        elif pilihan == "5":
            print("Program selesai. Terima kasih.")
            break
        else:
            print("Pilihan menu tidak valid. Masukkan angka 1 sampai 5.")


if __name__ == "__main__":
    jalankan_program()
