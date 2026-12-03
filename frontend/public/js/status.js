// Penanda apakah API model Python sudah menyala. Diperiksa ulang selama belum siap.
(() => {
    const penanda = document.getElementById('status-model');
    const url = document.body.dataset.urlStatus;

    async function cek() {
        let siap = false;
        try {
            const r = await fetch(url, { headers: { Accept: 'application/json' } });
            siap = r.ok && (await r.json()).siap === true;
        } catch { /* server tidak terjangkau: dianggap belum siap */ }

        penanda.textContent = siap ? 'Model siap' : 'Model mati';
        penanda.dataset.siap = siap;
        const info = document.getElementById('info-model');
        if (info) info.hidden = siap;
        if (!siap) setTimeout(cek, 10000);
    }

    cek();
})();
