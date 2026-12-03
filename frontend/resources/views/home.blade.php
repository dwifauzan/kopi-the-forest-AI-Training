@extends('layout')

@section('title', 'Cek Penyakit Daun Kopi | Kopi The Forest')

@section('content')
<div class="wadah" id="deteksi" data-url-analisis="{{ route('deteksi.analyze') }}">

    <div class="kepala">
        <h1>Cek penyakit daun kopi dari foto</h1>
        <p>Pilih foto, arahkan kotak ke bercaknya, lalu model menebak satu dari 5 kondisi.</p>
    </div>

    <div class="pemberitahuan" id="info-model" hidden>
        <strong>Model belum berjalan.</strong>
        Buka terminal di folder <code>model</code>, jalankan <code>python main.py api-citra</code>,
        lalu tunggu sebentar. Halaman ini akan tersambung sendiri.
    </div>

    <noscript><div class="pemberitahuan">Halaman ini membutuhkan JavaScript.</div></noscript>

    <div class="meja">
        <section aria-label="Foto daun">
            <div class="panggung" id="panggung">
                <div class="kosong" id="kosong">
                    <svg viewBox="0 0 64 64" aria-hidden="true"><path d="M8 20V8h12M44 8h12v12M56 44v12H44M20 56H8V44"/><path d="M45 19c-15 0-24 7-24 17 0 4 1 6 3 9 1-9 7-15 15-19-6 5-11 11-12 20 13 2 21-9 18-27z"/></svg>
                    <h2>Masukkan foto daun</h2>
                    <p class="hanya-mouse">Tarik file ke sini, tempel dengan Ctrl+V, atau pilih file.</p>
                    <div class="aksi aksi-tengah">
                        <button type="button" class="btn hanya-sentuh" id="buka-kamera">Ambil foto</button>
                        <button type="button" class="btn" id="buka-file">Pilih foto</button>
                    </div>
                    <p class="kecil">JPG atau PNG</p>
                </div>

                <div class="bingkai" id="bingkai" hidden>
                    <img id="foto" alt="Foto daun yang dipilih" draggable="false">
                    <div class="kotak" id="kotak" tabindex="0" role="group"
                         aria-label="Kotak potong. Geser dengan tombol panah, ubah ukuran dengan tombol plus dan minus.">
                        <span data-sudut="nw"></span><span data-sudut="ne"></span>
                        <span data-sudut="sw"></span><span data-sudut="se"></span>
                    </div>
                </div>
            </div>

            <input type="file" id="input-file" accept="image/jpeg,image/png" hidden>
            <input type="file" id="input-kamera" accept="image/jpeg,image/png" capture="environment" hidden>

            <p class="galat" id="galat" role="alert" hidden></p>

            <div class="kontrol" id="kontrol" hidden>
                <fieldset class="segmen">
                    <legend class="sr">Bagian foto yang diperiksa</legend>
                    <label><input type="radio" name="mode" value="potong" checked><span>Potong bercak</span></label>
                    <label><input type="radio" name="mode" value="penuh"><span>Seluruh foto</span></label>
                </fieldset>

                <label class="geser" id="geser-wrap">
                    <span>Ukuran kotak</span>
                    <input type="range" id="ukuran" min="5" max="100" step="1">
                </label>

                <div class="intip">
                    <canvas id="intip" width="128" height="128" aria-label="Pratinjau bagian yang dikirim ke model"></canvas>
                    <p><strong>Yang dibaca model</strong><br>Gambar diperkecil jadi 128 × 128 piksel. Pastikan bercaknya masih terlihat jelas di sini.</p>
                </div>

                <div class="aksi">
                    <button type="button" class="btn btn-utama" id="periksa">Periksa daun ini</button>
                    <button type="button" class="btn btn-garis" id="ganti">Ganti foto</button>
                </div>
            </div>
        </section>

        <section class="lembar" id="lembar" aria-live="polite" aria-label="Hasil pemeriksaan">
            <div id="hasil-kosong">
                <h2>Supaya tebakannya lebih bisa dipercaya</h2>
                <ul class="tips">
                    <li><strong>Dekatkan ke bercak.</strong> Model dilatih dengan potongan bercak, bukan foto daun utuh.</li>
                    <li><strong>Foto tajam dan cukup terang.</strong> Hindari bayangan tangan atau kilatan lampu.</li>
                    <li><strong>Satu daun saja.</strong> Latar yang ramai bisa membuat model salah baca.</li>
                    <li><strong>Pakai daun kopi.</strong> Foto benda lain pun tetap akan ditebak sebagai salah satu dari 5 kondisi.</li>
                </ul>
            </div>

            <div id="hasil-memuat" class="memuat" hidden>
                <span class="putar" aria-hidden="true"></span>
                <p>Model sedang membaca foto</p>
            </div>

            <div id="hasil-isi" hidden>
                <p class="basi" id="basi" hidden>Bagian foto sudah berubah. Tekan "Periksa daun ini" untuk hasil baru.</p>

                <p class="redup">Dugaan model</p>
                <div class="vonis">
                    <h2 id="vonis-nama"></h2>
                    <span class="angka" id="vonis-persen"></span>
                </div>
                <p class="keyakinan" id="keyakinan"></p>
                <p class="catatan" id="catatan-sehat" hidden>Hasil "Sehat" paling lemah, karena model hanya belajar dari sekitar 8 foto asli daun sehat.</p>

                <h3>Peluang tiap kondisi</h3>
                <ul class="batang" id="batang"></ul>
                <p class="kecil" id="ket-ambang"></p>

                <div class="rincian">
                    <h3 id="rincian-judul"></h3>
                    <p class="redup" id="rincian-ilmiah"></p>
                    <p id="rincian-ciri"></p>
                    <h4>Yang bisa dilakukan</h4>
                    <ul id="rincian-langkah"></ul>
                </div>
            </div>
        </section>
    </div>

    <section class="kondisi">
        <h2>Lima kondisi yang dikenali</h2>
        @foreach($penyakit as $kode => $p)
            <details>
                <summary>{{ $p['nama'] }}@if($p['ilmiah'])<small>{{ $p['ilmiah'] }}</small>@endif</summary>
                <p>{{ $p['ciri'] }}</p>
                <ul>
                    @foreach($p['langkah'] as $langkah)
                        <li>{{ $langkah }}</li>
                    @endforeach
                </ul>
            </details>
        @endforeach
    </section>
</div>

<script type="application/json" id="data-penyakit">@json($penyakit)</script>
@endsection

@push('scripts')
    <script src="{{ asset('js/simpanan.js') }}?v={{ filemtime(public_path('js/simpanan.js')) }}"></script>
    <script src="{{ asset('js/deteksi.js') }}?v={{ filemtime(public_path('js/deteksi.js')) }}"></script>
@endpush
