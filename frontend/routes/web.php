<?php

use App\Http\Controllers\DeteksiController;
use App\Http\Controllers\DiagnosisController;
use Illuminate\Support\Facades\Route;

// Cek foto daun (model Random Forest, folder model/)
Route::get('/', [DeteksiController::class, 'index'])->name('home');
Route::post('/deteksi', [DeteksiController::class, 'analyze'])->name('deteksi.analyze');
Route::get('/deteksi/status', [DeteksiController::class, 'status'])->name('deteksi.status');
Route::get('/tentang-model', [DeteksiController::class, 'about'])->name('about');

// Cek gejala (sistem pakar, layanan terpisah di port 5001)
Route::get('/diagnosis', [DiagnosisController::class, 'form'])->name('diagnosis.form');
Route::post('/diagnosis', [DiagnosisController::class, 'diagnose'])->name('diagnosis.process');

Route::get('/riwayat', [DiagnosisController::class, 'history'])->name('history');
