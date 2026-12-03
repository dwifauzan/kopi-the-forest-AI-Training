// Alur cek foto: pilih foto -> atur kotak potong -> kirim ke Laravel -> tampilkan hasil model.
(() => {
    const $ = (id) => document.getElementById(id);
    const akar = $('deteksi');
    const penyakit = JSON.parse($('data-penyakit').textContent);

    // PHP bawaan hanya menerima unggahan 2 MB, jadi foto besar diperkecil dulu di sini.
    const MAKS_UNGGAH = 1.9 * 1024 * 1024;

    const foto = $('foto');
    const kotak = $('kotak');
    const panggung = $('panggung');
    const intip = $('intip');
    const geser = $('ukuran');

    let berkas = null;          // File asli
    let potong = { x: 0, y: 0, s: 0 }; // dalam piksel foto asli
    let mode = 'potong';
    let urlFoto = null;
    let nomor = 0;              // menandai permintaan terbaru, supaya balasan lama diabaikan
    let sibuk = false;

    // ---------- memilih foto ----------

    $('buka-file').onclick = () => $('input-file').click();
    $('buka-kamera').onclick = () => $('input-kamera').click();
    $('ganti').onclick = () => $('input-file').click();

    for (const input of [$('input-file'), $('input-kamera')]) {
        input.onchange = () => {
            if (input.files[0]) muat(input.files[0]);
            input.value = '';
        };
    }

    for (const jenis of ['dragenter', 'dragover']) {
        panggung.addEventListener(jenis, (e) => { e.preventDefault(); panggung.classList.add('menerima'); });
    }
    panggung.addEventListener('dragleave', (e) => {
        if (!panggung.contains(e.relatedTarget)) panggung.classList.remove('menerima');
    });
    panggung.addEventListener('drop', (e) => {
        e.preventDefault();
        panggung.classList.remove('menerima');
        if (e.dataTransfer.files[0]) muat(e.dataTransfer.files[0]);
    });
    document.addEventListener('paste', (e) => {
        const file = [...(e.clipboardData?.files || [])][0];
        if (file) muat(file);
    });

    function galat(pesan) {
        $('galat').textContent = pesan || '';
        $('galat').hidden = !pesan;
    }

    function muat(file) {
        if (!['image/jpeg', 'image/png'].includes(file.type)) {
            return galat('Format ini belum didukung. Gunakan foto JPG atau PNG.');
        }
        const url = URL.createObjectURL(file);
        const uji = new Image();
        uji.onerror = () => { URL.revokeObjectURL(url); galat('File ini tidak bisa dibuka sebagai foto.'); };
        uji.onload = () => {
            if (urlFoto) URL.revokeObjectURL(urlFoto);
            urlFoto = url;
            berkas = file;
            foto.onload = siapkanKotak;
            foto.src = url;
        };
        uji.src = url;
    }

    function siapkanKotak() {
        const W = foto.naturalWidth;
        const H = foto.naturalHeight;
        // Foto kecil biasanya sudah berupa potongan bercak, jadi dipakai utuh.
        mode = Math.max(W, H) <= 256 ? 'penuh' : 'potong';
        document.querySelector(`input[name=mode][value=${mode}]`).checked = true;
        const s = Math.min(W, H) * 0.6;
        potong = { x: (W - s) / 2, y: (H - s) / 2, s };

        $('bingkai').style.setProperty('--rasio', W / H);
        $('kosong').hidden = true;
        $('bingkai').hidden = false;
        $('kontrol').hidden = false;
        panggung.classList.add('terisi');
        galat('');
        nomor++;
        selesaiMemuat();
        tampilkan('kosong');
        gambarUlang();
    }

    // ---------- kotak potong ----------

    const batas = (n, min, maks) => Math.min(Math.max(n, min), maks);
    const sisiMaks = () => Math.min(foto.naturalWidth, foto.naturalHeight);
    const sisiMin = () => Math.min(32, sisiMaks());

    function aturPotong(x, y, s) {
        s = batas(s, sisiMin(), sisiMaks());
        potong = {
            s,
            x: batas(x, 0, foto.naturalWidth - s),
            y: batas(y, 0, foto.naturalHeight - s),
        };
        berubah();
    }

    function ubahUkuran(s) {
        s = batas(s, sisiMin(), sisiMaks());
        const tengahX = potong.x + potong.s / 2;
        const tengahY = potong.y + potong.s / 2;
        aturPotong(tengahX - s / 2, tengahY - s / 2, s);
    }

    function berubah() {
        if (!$('hasil-isi').hidden) $('basi').hidden = false;
        gambarUlang();
    }

    function wilayah() {
        return mode === 'penuh'
            ? { x: 0, y: 0, w: foto.naturalWidth, h: foto.naturalHeight }
            : { x: potong.x, y: potong.y, w: potong.s, h: potong.s };
    }

    function gambarUlang() {
        const W = foto.naturalWidth;
        const H = foto.naturalHeight;
        kotak.hidden = mode === 'penuh';
        $('geser-wrap').hidden = mode === 'penuh';
        Object.assign(kotak.style, {
            left: (potong.x / W) * 100 + '%',
            top: (potong.y / H) * 100 + '%',
            width: (potong.s / W) * 100 + '%',
            height: (potong.s / H) * 100 + '%',
        });
        geser.value = Math.round((potong.s / sisiMaks()) * 100);

        const r = wilayah();
        const k = intip.getContext('2d');
        k.imageSmoothingQuality = 'high';
        k.clearRect(0, 0, 128, 128);
        k.drawImage(foto, r.x, r.y, r.w, r.h, 0, 0, 128, 128);
    }

    for (const radio of document.querySelectorAll('input[name=mode]')) {
        radio.onchange = () => { mode = radio.value; berubah(); };
    }
    geser.oninput = () => ubahUkuran((geser.value / 100) * sisiMaks());

    // Geser kotak, atau tarik sudutnya untuk mengubah ukuran.
    let tarik = null;
    kotak.addEventListener('pointerdown', (e) => {
        e.preventDefault();
        kotak.setPointerCapture(e.pointerId);
        kotak.focus({ preventScroll: true });
        tarik = { px: e.clientX, py: e.clientY, awal: { ...potong }, sudut: e.target.dataset.sudut };
    });
    kotak.addEventListener('pointermove', (e) => {
        if (!tarik) return;
        const skala = foto.naturalWidth / foto.getBoundingClientRect().width;
        const dx = (e.clientX - tarik.px) * skala;
        const dy = (e.clientY - tarik.py) * skala;
        const { x, y, s } = tarik.awal;
        if (!tarik.sudut) return aturPotong(x + dx, y + dy, s);

        const kiri = tarik.sudut.includes('w');
        const atas = tarik.sudut.includes('n');
        // Sudut seberang tetap di tempat.
        const jx = kiri ? x + s : x;
        const jy = atas ? y + s : y;
        const maks = Math.min(kiri ? jx : foto.naturalWidth - jx, atas ? jy : foto.naturalHeight - jy);
        const tambah = ((kiri ? -dx : dx) + (atas ? -dy : dy)) / 2;
        const baru = batas(s + tambah, sisiMin(), maks);
        aturPotong(kiri ? jx - baru : jx, atas ? jy - baru : jy, baru);
    });
    for (const jenis of ['pointerup', 'pointercancel']) kotak.addEventListener(jenis, () => { tarik = null; });

    kotak.addEventListener('keydown', (e) => {
        const langkah = sisiMaks() * 0.02;
        const arah = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
        if (arah) aturPotong(potong.x + arah[0] * langkah, potong.y + arah[1] * langkah, potong.s);
        else if (e.key === '+' || e.key === '=') ubahUkuran(potong.s + langkah * 2);
        else if (e.key === '-') ubahUkuran(potong.s - langkah * 2);
        else return;
        e.preventDefault();
    });

    // Ketuk bagian lain pada foto untuk memindahkan kotak ke sana.
    foto.addEventListener('click', (e) => {
        if (mode !== 'potong') return;
        const r = foto.getBoundingClientRect();
        const skala = foto.naturalWidth / r.width;
        aturPotong((e.clientX - r.left) * skala - potong.s / 2, (e.clientY - r.top) * skala - potong.s / 2, potong.s);
    });

    // ---------- kirim ke model ----------

    const keBlob = (canvas, jenis, mutu) => new Promise((ok) => canvas.toBlob(ok, jenis, mutu));

    async function siapkanUnggahan() {
        // Seluruh foto yang cukup kecil dikirim apa adanya, tanpa diolah browser.
        if (mode === 'penuh' && berkas.size <= MAKS_UNGGAH) return berkas;

        const r = wilayah();
        let skala = Math.min(1, (mode === 'penuh' ? 1600 : 1024) / Math.max(r.w, r.h));
        const canvas = document.createElement('canvas');
        for (;;) {
            canvas.width = Math.max(1, Math.round(r.w * skala));
            canvas.height = Math.max(1, Math.round(r.h * skala));
            const k = canvas.getContext('2d');
            k.imageSmoothingQuality = 'high';
            k.drawImage(foto, r.x, r.y, r.w, r.h, 0, 0, canvas.width, canvas.height);

            let blob = await keBlob(canvas, 'image/png');
            if (blob && blob.size > MAKS_UNGGAH) blob = await keBlob(canvas, 'image/jpeg', 0.95);
            if (!blob) throw new Error('Browser gagal memotong foto ini.');
            if (blob.size <= MAKS_UNGGAH) return blob;
            skala *= 0.75;
        }
    }

    function tampilkan(keadaan) {
        for (const nama of ['kosong', 'memuat', 'isi']) $('hasil-' + nama).hidden = nama !== keadaan;
        $('basi').hidden = true;
    }

    function selesaiMemuat() {
        sibuk = false;
        $('periksa').disabled = false;
        $('periksa').textContent = 'Periksa daun ini';
    }

    function keLembar() {
        if (window.matchMedia('(max-width: 900px)').matches) {
            const halus = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
            $('lembar').scrollIntoView({ behavior: halus ? 'smooth' : 'auto', block: 'start' });
        }
    }

    $('periksa').onclick = async () => {
        if (sibuk) return;
        sibuk = true;
        const ini = ++nomor;
        $('periksa').disabled = true;
        $('periksa').textContent = 'Memeriksa…';
        galat('');
        tampilkan('memuat');
        const kecil = buatGambarKecil();

        try {
            const isi = new FormData();
            const blob = await siapkanUnggahan();
            isi.append('gambar', blob, blob.type === 'image/png' ? 'daun.png' : 'daun.jpg');

            let respons;
            try {
                respons = await fetch(akar.dataset.urlAnalisis, {
                    method: 'POST',
                    body: isi,
                    headers: {
                        Accept: 'application/json',
                        'X-CSRF-TOKEN': document.querySelector('meta[name=csrf-token]').content,
                    },
                });
            } catch {
                throw new Error('Server web tidak terjangkau. Pastikan "php artisan serve" masih berjalan.');
            }

            const data = await respons.json().catch(() => null);
            if (ini !== nomor) return; // foto sudah diganti
            if (respons.status === 419) throw new Error('Halaman sudah kedaluwarsa. Muat ulang halaman ini.');
            if (!respons.ok || !data) throw new Error(data?.pesan || data?.message || 'Foto gagal diproses.');

            tampilkanHasil(data);
            Simpanan.tambah({
                id: Date.now(),
                waktu: new Date().toISOString(),
                gambar: kecil,
                yakin: data.yakin,
                peringkat: data.peringkat,
            });
            keLembar();
        } catch (e) {
            if (ini !== nomor) return;
            tampilkan('kosong');
            galat(e.message);
        } finally {
            if (ini === nomor) selesaiMemuat();
        }
    };

    function buatGambarKecil() {
        const c = document.createElement('canvas');
        c.width = c.height = 96;
        c.getContext('2d').drawImage(intip, 0, 0, 96, 96);
        return c.toDataURL('image/jpeg', 0.8);
    }

    // ---------- hasil ----------

    function elemen(tag, kelas, teks) {
        const el = document.createElement(tag);
        if (kelas) el.className = kelas;
        if (teks !== undefined) el.textContent = teks;
        return el;
    }

    function tampilkanHasil(data) {
        const atas = data.prediksi;
        const info = penyakit[atas.kode];
        const ambang = Simpanan.persen(data.ambang_yakin);

        $('hasil-isi').dataset.jenis = !data.yakin ? 'ragu' : atas.kode === 'Healthy' ? 'sehat' : 'sakit';
        $('vonis-nama').textContent = atas.nama;
        $('vonis-persen').textContent = Simpanan.persen(atas.probabilitas);
        $('keyakinan').textContent = data.yakin
            ? `✓ Model cukup yakin (di atas batas ${ambang}).`
            : `! Model belum yakin (di bawah ${ambang}). Coba potong lebih dekat ke bercak, dan periksakan ke ahli.`;
        $('catatan-sehat').hidden = atas.kode !== 'Healthy';

        $('batang').replaceChildren(...data.peringkat.map((h, i) => {
            const li = elemen('li', i === 0 ? 'utama' : '');
            li.title = `${h.nama}: ${Simpanan.persen(h.probabilitas)}`;
            const jalur = elemen('span', 'jalur');
            const isi = elemen('span', 'isi');
            isi.style.width = h.probabilitas * 100 + '%';
            const garis = elemen('span', 'ambang');
            garis.style.left = data.ambang_yakin * 100 + '%';
            jalur.append(isi, garis);
            li.append(elemen('span', 'nama', h.nama), elemen('span', 'nilai', Simpanan.persen(h.probabilitas)), jalur);
            return li;
        }));
        $('ket-ambang').textContent = `Garis putus-putus adalah batas yakin ${ambang}.`;

        document.querySelector('.rincian').hidden = !info;
        if (info) {
            $('rincian-judul').textContent = data.yakin ? `Tentang ${info.nama}` : `Kalau memang ${info.nama}`;
            $('rincian-ilmiah').textContent = info.ilmiah || '';
            $('rincian-ciri').textContent = info.ciri;
            $('rincian-langkah').replaceChildren(...info.langkah.map((l) => elemen('li', '', l)));
        }
        tampilkan('isi');
    }
})();
