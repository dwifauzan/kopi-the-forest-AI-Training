@extends('layout')

@section('title', 'Tentang Model | Kopi The Forest')

@section('content')
{{-- Angka di halaman ini disalin dari model/docs/cara_kerja.md. Perbarui kalau model dilatih ulang. --}}
<div class="container">
    <div class="artikel">
        <div class="page-head">
            <h1>Tentang model</h1>
            <p class="muted">Random Forest berisi 200 pohon keputusan yang membaca 84 angka dari setiap foto, lalu memberi peluang untuk 5 kondisi daun kopi.</p>
        </div>

        <section>
            <h2>Dari foto sampai hasil</h2>
            <ol class="alur">
                <li><strong>Foto diperiksa.</strong> Hanya JPG atau PNG. Foto dari HP diputar sesuai arahnya.</li>
                <li><strong>Diperkecil</strong> menjadi 128 × 128 piksel.</li>
                <li><strong>Warna diseimbangkan</strong> (gray-world) supaya pengaruh lampu dan kamera berkurang.</li>
                <li><strong>84 angka dihitung</strong> dari warna, tekstur, dan bentuk bercak.</li>
                <li><strong>Random Forest memberi peluang</strong> tiap kondisi. Kalau yang tertinggi di bawah 60%, model dianggap belum yakin.</li>
            </ol>
            <div class="tabel">
                <table>
                    <thead><tr><th>Kelompok fitur</th><th class="angka-kolom">Jumlah angka</th><th class="angka-kolom">Pengaruh</th></tr></thead>
                    <tbody>
                        <tr><td>Warna (HSV, Lab)</td><td class="angka-kolom">40</td><td class="angka-kolom">47,7%</td></tr>
                        <tr><td>Tekstur (LBP, GLCM)</td><td class="angka-kolom">38</td><td class="angka-kolom">45,4%</td></tr>
                        <tr><td>Bentuk bercak</td><td class="angka-kolom">6</td><td class="angka-kolom">6,9%</td></tr>
                    </tbody>
                </table>
            </div>
        </section>

        <section>
            <h2>Seberapa akurat</h2>
            <p>Validasi silang 5 bagian per kelompok foto adalah angka yang paling layak dilaporkan.</p>
            <div class="tabel">
                <table>
                    <thead><tr><th>Fitur yang dipakai</th><th class="angka-kolom">Akurasi</th><th class="angka-kolom">F1 makro</th></tr></thead>
                    <tbody>
                        <tr><td>Hanya warna foto mentah (pembanding)</td><td class="angka-kolom">0,857 ± 0,044</td><td class="angka-kolom">0,856 ± 0,036</td></tr>
                        <tr><td>Tekstur dan bentuk</td><td class="angka-kolom">0,846 ± 0,061</td><td class="angka-kolom">0,770 ± 0,124</td></tr>
                        <tr><td><strong>Lengkap, 84 fitur (dipakai)</strong></td><td class="angka-kolom"><strong>0,888 ± 0,028</strong></td><td class="angka-kolom"><strong>0,887 ± 0,031</strong></td></tr>
                    </tbody>
                </table>
            </div>
            <p class="kecil">Pada 113 gambar uji terpisah, model lengkap mencapai akurasi 0,965.</p>
            <p style="margin-top:14px">Pembanding yang hanya melihat warna sudah mencapai 0,857. Artinya sebagian kemampuan model mungkin berasal dari gaya foto tiap kelas, bukan dari ciri penyakitnya.</p>
        </section>

        <section>
            <h2>Data latih</h2>
            <div class="tabel">
                <table>
                    <thead><tr><th>Kondisi</th><th class="angka-kolom">Gambar unik</th><th class="angka-kolom">Kelompok foto</th></tr></thead>
                    <tbody>
                        <tr><td>Penggorok daun</td><td class="angka-kolom">1.639</td><td class="angka-kolom">200</td></tr>
                        <tr><td>Karat daun</td><td class="angka-kolom">1.042</td><td class="angka-kolom">183</td></tr>
                        <tr><td>Phoma</td><td class="angka-kolom">691</td><td class="angka-kolom">128</td></tr>
                        <tr><td>Cercospora</td><td class="angka-kolom">322</td><td class="angka-kolom">50</td></tr>
                        <tr><td>Sehat</td><td class="angka-kolom">62</td><td class="angka-kolom">8</td></tr>
                    </tbody>
                </table>
            </div>
            <p class="kecil">Sumber: JMuBEN dan JMuBEN2 (Jepkoech dkk., 2021, Data in Brief 36:107142), lisensi CC BY 4.0.</p>
        </section>

        <section>
            <h2>Keterbatasan</h2>
            <ul>
                <li>Hasil "Sehat" paling tidak bisa dipercaya karena foto aslinya sangat sedikit.</li>
                <li>Model dilatih dengan potongan bercak. Foto daun utuh bisa salah ditebak.</li>
                <li>Semua data berasal dari satu kebun di Kenya. Foto dari kebun, kamera, atau varietas lain bisa lebih buruk hasilnya.</li>
                <li>Penyakit di luar 5 kondisi tetap akan ditebak sebagai salah satu dari kelimanya.</li>
            </ul>
        </section>
    </div>
</div>
@endsection
