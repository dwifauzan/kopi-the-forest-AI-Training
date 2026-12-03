// Menampilkan riwayat cek foto dari penyimpanan browser.
(() => {
    const $ = (id) => document.getElementById(id);
    const daftar = $('daftar-foto');

    function elemen(tag, teks, kelas) {
        const el = document.createElement(tag);
        if (teks !== undefined) el.textContent = teks;
        if (kelas) el.className = kelas;
        return el;
    }

    function baris(item) {
        const atas = item.peringkat[0];
        const li = elemen('li');

        const img = elemen('img');
        img.src = item.gambar;
        img.alt = 'Foto yang diperiksa';

        const teks = elemen('div');
        const waktu = new Date(item.waktu).toLocaleString('id-ID', { dateStyle: 'medium', timeStyle: 'short' });
        teks.append(
            elemen('h3', atas.nama),
            elemen('p', `${Simpanan.persen(atas.probabilitas)}, ${item.yakin ? 'cukup yakin' : 'belum yakin'}`),
            elemen('p', waktu),
        );

        const hapus = elemen('button', 'Hapus', 'tombol-teks');
        hapus.type = 'button';
        hapus.setAttribute('aria-label', `Hapus hasil ${atas.nama}, ${waktu}`);
        hapus.onclick = () => { Simpanan.hapus(item.id); gambar(); };

        const rinci = elemen('details');
        const ul = elemen('ul');
        for (const h of item.peringkat) {
            const baris = elemen('li');
            baris.append(elemen('span', h.nama), elemen('span', Simpanan.persen(h.probabilitas)));
            ul.append(baris);
        }
        rinci.append(elemen('summary', 'Lihat semua peluang'), ul);

        li.append(img, teks, hapus, rinci);
        return li;
    }

    function gambar() {
        const data = Simpanan.ambil();
        daftar.replaceChildren(...data.map(baris));
        $('foto-kosong').hidden = data.length > 0;
        $('hapus-semua').hidden = data.length === 0;
    }

    $('hapus-semua').onclick = () => {
        if (confirm('Hapus semua riwayat cek foto di perangkat ini?')) {
            Simpanan.kosongkan();
            gambar();
        }
    };

    gambar();
})();
