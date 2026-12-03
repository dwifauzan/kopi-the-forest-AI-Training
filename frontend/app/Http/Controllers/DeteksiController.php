<?php

namespace App\Http\Controllers;

use Illuminate\Http\Client\ConnectionException;
use Illuminate\Http\Client\PendingRequest;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Http;
use Illuminate\View\View;

/**
 * Halaman cek foto daun. Browser mengirim foto ke Laravel, lalu Laravel meneruskannya
 * ke API Python (folder model/). Token API tidak pernah sampai ke browser.
 */
class DeteksiController extends Controller
{
    public function index(): View
    {
        return view('home', ['penyakit' => config('penyakit')]);
    }

    public function about(): View
    {
        return view('tentang-model');
    }

    public function status(): JsonResponse
    {
        try {
            $response = $this->api()->timeout(3)->get('/kesehatan');
        } catch (ConnectionException) {
            return response()->json(['siap' => false]);
        }

        return response()->json([
            'siap' => $response->successful() && $response->json('model_dimuat') === true,
        ]);
    }

    public function analyze(Request $request): JsonResponse
    {
        $request->validate(
            ['gambar' => ['required', 'file', 'mimes:jpg,jpeg,png', 'max:5120']],
            [
                'gambar.required' => 'Pilih foto daun dulu.',
                'gambar.uploaded' => 'Foto gagal diunggah. Coba foto yang ukurannya lebih kecil.',
                'gambar.file' => 'Foto gagal diunggah.',
                'gambar.mimes' => 'Gunakan foto JPG atau PNG.',
                'gambar.max' => 'Ukuran foto maksimal 5 MB.',
            ],
        );

        $file = $request->file('gambar');

        try {
            $response = $this->api()
                ->timeout(30)
                ->attach('gambar', file_get_contents($file->getRealPath()), 'daun.'.$file->guessExtension())
                ->post('/prediksi');
        } catch (ConnectionException) {
            return response()->json([
                'pesan' => 'Model belum berjalan. Jalankan "python main.py api-citra" di folder model, lalu coba lagi.',
            ], 503);
        }

        if ($response->status() === 401) {
            return response()->json([
                'pesan' => 'KLASIFIKASI_TOKEN di .env tidak sama dengan token API model.',
            ], 502);
        }

        if ($response->failed() || ! is_array($response->json('peringkat'))) {
            $status = in_array($response->status(), [400, 413, 503], true) ? $response->status() : 502;

            return response()->json(['pesan' => $response->json('pesan', 'Foto gagal diproses.')], $status);
        }

        return response()->json($response->json());
    }

    private function api(): PendingRequest
    {
        $request = Http::baseUrl(config('services.klasifikasi.url'))->acceptJson();
        $token = config('services.klasifikasi.token');

        return $token ? $request->withHeaders(['X-API-Key' => $token]) : $request;
    }
}
