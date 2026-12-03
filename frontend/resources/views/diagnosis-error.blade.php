@extends('layout')

@section('title', 'Cek Gejala Gagal | Kopi The Forest')

@section('content')
<div class="container">
    <div class="page-head">
        <h1>Cek gejala belum bisa diproses</h1>
        <div class="alert">{{ $message }}</div>
        <div class="aksi">
            <a class="btn" href="{{ route('home') }}">Cek foto daun</a>
            <a class="btn btn-outline" href="{{ route('diagnosis.form') }}">Coba cek gejala lagi</a>
        </div>
    </div>
</div>
@endsection
