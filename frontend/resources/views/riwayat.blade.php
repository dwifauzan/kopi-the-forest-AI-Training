@extends('layout')

@section('title', 'Riwayat | Kopi The Forest')

@section('content')
<div class="container">
    <div class="page-head">
        <h1>Riwayat pemeriksaan</h1>
        <p class="muted">Cek foto tersimpan di browser perangkat ini (maksimal 30). Cek gejala tersimpan selama sesi browser.</p>
    </div>

    <section id="riwayat-foto">
        <div class="judul-baris">
            <h2>Cek foto</h2>
            <button type="button" class="tombol-teks" id="hapus-semua" hidden>Hapus semua</button>
        </div>
        <ul class="daftar-riwayat" id="daftar-foto"></ul>
        <div class="panel empty" id="foto-kosong" hidden>
            <p style="margin-inline:auto">Belum ada foto yang diperiksa.</p>
            <a class="btn" href="{{ route('home') }}">Cek foto daun</a>
        </div>
    </section>

    @if(count($riwayat))
        <section>
            <h2 style="margin-top:34px">Cek gejala</h2>
            @foreach($riwayat as $item)
                <div class="result">
                    <h3 style="margin-top:0">{{ $item['metode'] }}</h3>
                    <p class="muted">{{ $item['tanggal'] }}</p>
                    @forelse($item['hasil'] as $penyakit)
                        <p><strong>{{ $penyakit['nama'] ?? $penyakit['kode'] ?? 'Penyakit' }}</strong>: {{ $penyakit['persen'] ?? $penyakit['persentase'] ?? 0 }}%</p>
                    @empty
                        <p class="muted">Tidak ada penyakit yang melewati ambang tampil.</p>
                    @endforelse
                </div>
            @endforeach
        </section>
    @endif
</div>
@endsection

@push('scripts')
    <script src="{{ asset('js/simpanan.js') }}?v={{ filemtime(public_path('js/simpanan.js')) }}"></script>
    <script src="{{ asset('js/riwayat.js') }}?v={{ filemtime(public_path('js/riwayat.js')) }}"></script>
@endpush
