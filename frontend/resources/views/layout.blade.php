<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <meta name="csrf-token" content="{{ csrf_token() }}">
    <meta name="theme-color" content="#123d2c">
    <title>@yield('title', 'Kopi The Forest')</title>
    <link rel="stylesheet" href="{{ asset('css/kopi.css') }}?v={{ filemtime(public_path('css/kopi.css')) }}">
</head>
<body data-url-status="{{ route('deteksi.status') }}">
@php
    $menu = [
        ['route' => 'home', 'aktif' => 'home', 'label' => 'Cek foto',
         'ikon' => '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>'],
        ['route' => 'history', 'aktif' => 'history', 'label' => 'Riwayat',
         'ikon' => '<circle cx="12" cy="12" r="8.5"/><path d="M12 7v5l3.5 2"/>'],
        ['route' => 'about', 'aktif' => 'about', 'label' => 'Tentang model',
         'ikon' => '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v6M12 7.5v.5"/>'],
        ['route' => 'diagnosis.form', 'aktif' => 'diagnosis.*', 'label' => 'Cek gejala',
         'ikon' => '<path d="M9 6h11M9 12h11M9 18h11M4 6h.5M4 12h.5M4 18h.5"/>'],
    ];
@endphp

<a class="lewati" href="#isi">Langsung ke isi</a>

<header class="atas">
    <div class="atas-isi">
        <a href="{{ route('home') }}" class="merek">
            <svg viewBox="0 0 32 32" aria-hidden="true"><path d="M27 5C14 5 6 11 6 20c0 3 1 5 2 7 1-7 6-12 12-15-5 4-9 9-10 16 11 2 18-7 17-23z"/></svg>
            Kopi The Forest
        </a>
        <nav class="menu" aria-label="Menu utama">
            @foreach($menu as $item)
                <a href="{{ route($item['route']) }}" @if(request()->routeIs($item['aktif'])) aria-current="page" @endif>{{ $item['label'] }}</a>
            @endforeach
        </nav>
        <span class="status" id="status-model" role="status">Mengecek model</span>
    </div>
</header>

<main id="isi">
    @yield('content')
</main>

<footer class="bawah">
    © {{ date('Y') }} Kopi The Forest. Hasil di sini adalah dugaan awal, bukan pengganti pemeriksaan ahli tanaman.
</footer>

<nav class="tab" aria-label="Menu utama">
    @foreach($menu as $item)
        <a href="{{ route($item['route']) }}" @if(request()->routeIs($item['aktif'])) aria-current="page" @endif>
            <svg viewBox="0 0 24 24" aria-hidden="true">{!! $item['ikon'] !!}</svg>
            <span>{{ $item['label'] }}</span>
        </a>
    @endforeach
</nav>

<script src="{{ asset('js/status.js') }}?v={{ filemtime(public_path('js/status.js')) }}"></script>
@stack('scripts')
</body>
</html>
