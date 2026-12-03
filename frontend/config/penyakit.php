<?php

/*
 | Keterangan untuk 5 kelas model. Kuncinya HARUS sama dengan kode di model
 | (termasuk "Cerscospora" yang memang ditulis begitu).
 | Teks ini ringkasan umum untuk pengguna, bukan keluaran model.
 */

return [

    'Leaf_rust' => [
        'nama' => 'Karat daun',
        'ilmiah' => 'Hemileia vastatrix (jamur)',
        'ciri' => 'Bercak kuning pucat di sisi atas daun, dengan serbuk jingga di sisi bawahnya. Daun yang parah cepat gugur.',
        'langkah' => [
            'Balik daun di pohon sekitar untuk melihat seberapa luas sebarannya.',
            'Pangkas tajuk yang terlalu rimbun supaya daun tidak lama basah.',
            'Jaga pemupukan seimbang agar tanaman cepat pulih.',
            'Kalau sudah meluas, tanyakan fungisida yang diizinkan ke penyuluh pertanian.',
        ],
    ],

    'Miner' => [
        'nama' => 'Penggorok daun',
        'ilmiah' => 'Larva ngengat Leucoptera spp. (hama)',
        'ciri' => 'Bercak cokelat tidak beraturan seperti gosong. Di bawah kulit daun ada rongga tempat larva makan.',
        'langkah' => [
            'Petik dan musnahkan daun berisi larva selagi serangan masih sedikit.',
            'Hindari semprot insektisida sembarangan karena bisa membunuh musuh alaminya.',
            'Pantau lebih sering saat musim kering.',
            'Kalau sudah meluas, minta saran pengendalian ke penyuluh pertanian.',
        ],
    ],

    'Phoma' => [
        'nama' => 'Phoma',
        'ilmiah' => 'Phoma spp. (jamur)',
        'ciri' => 'Bercak cokelat tua sampai hitam, sering mulai dari tepi atau ujung daun muda, terutama saat cuaca dingin dan lembap.',
        'langkah' => [
            'Pangkas dan buang daun serta ranting yang terinfeksi.',
            'Lindungi tanaman dari angin kencang yang melukai daun muda.',
            'Atur jarak tanam dan pangkasan agar kebun tidak terlalu lembap.',
            'Kalau terus menyebar, konsultasikan fungisida ke penyuluh pertanian.',
        ],
    ],

    'Cerscospora' => [
        'nama' => 'Cercospora (bercak daun)',
        'ilmiah' => 'Cercospora coffeicola (jamur)',
        'ciri' => 'Bercak bulat cokelat dengan pusat pucat dan lingkar kuning, mirip mata.',
        'langkah' => [
            'Cukupi pupuk, terutama nitrogen, sesuai anjuran.',
            'Beri naungan yang cukup, terutama di pembibitan.',
            'Buang daun yang sakit parah dan hindari daun basah terlalu lama.',
            'Kalau sudah meluas, konsultasikan fungisida ke penyuluh pertanian.',
        ],
    ],

    'Healthy' => [
        'nama' => 'Sehat',
        'ilmiah' => null,
        'ciri' => 'Daun hijau merata tanpa bercak yang mencurigakan.',
        'langkah' => [
            'Tetap periksa rutin, terutama sisi bawah daun.',
            'Pertahankan pemupukan dan pangkasan yang teratur.',
        ],
    ],

];
