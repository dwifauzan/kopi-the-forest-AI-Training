// Riwayat cek foto, disimpan di browser perangkat ini saja (localStorage).
window.Simpanan = (() => {
    const KUNCI = 'kopi.riwayat.foto';
    const MAKS = 30;

    function ambil() {
        try {
            const data = JSON.parse(localStorage.getItem(KUNCI));
            return Array.isArray(data) ? data : [];
        } catch {
            return [];
        }
    }

    function tulis(data) {
        try {
            localStorage.setItem(KUNCI, JSON.stringify(data));
            return true;
        } catch {
            return false; // mode privat atau penyimpanan penuh
        }
    }

    const persen = (p) => (p * 100).toLocaleString('id-ID', { maximumFractionDigits: 1 }) + '%';

    return {
        ambil,
        persen,
        tambah: (item) => tulis([item, ...ambil()].slice(0, MAKS)),
        hapus: (id) => tulis(ambil().filter((x) => x.id !== id)),
        kosongkan: () => tulis([]),
    };
})();
