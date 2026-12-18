# Model Korosi Eksternal, Reliability, dan Risiko Toksik pada Pipeline Ammonia Cair Bertekanan

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ymtogar0531/ammonia-pipeline-hybrid-reliability-model/blob/main/Ammonia_Pipeline_Hybrid_Reliability_Model.ipynb)

Tugas Analisis Data Keselamatan Proses 2026: Pemodelan Berbasis Python di Google Collab.
Domain: **process safety**, integritas pipeline, dan risk-based inspection (RBI).
Jenis model: **first-principle** dengan propagasi ketidakpastian Monte Carlo (tanpa machine learning).

## Ringkasan

Repositori ini berisi model sederhana untuk menjawab satu pertanyaan: *kapan sebuah titik coating defect pada pipeline ammonia cair bertekanan perlu diinspeksi, jika dilihat dari kombinasi peluang gagal akibat korosi dan dampak toksik ketika bocor?*

Perhitungannya berjalan sebagai satu rantai:

1. **Laju korosi.** Resistansi polarisasi (Rp) diubah menjadi densitas arus korosi dengan persamaan Stern–Geary, lalu menjadi laju penipisan dinding dengan hukum Faraday (ASTM G102).
2. **Ketebalan kritis.** Tebal desain akibat tekanan dihitung dengan ASME B31.4, lalu dibandingkan dengan tebal minimum struktural.
3. **PoF.** Limit state `g(t) = t0 − CR·t − t_crit` dievaluasi dengan Monte Carlo (1 juta sampel) untuk mendapatkan PoF kumulatif dan PoF tahunan.
4. **Weibull sebagai pembanding.** Parameter β dan η tidak lagi ditetapkan, melainkan diestimasi (MLE) dari waktu gagal hasil Monte Carlo.
5. **Konsekuensi.** Laju bocor NH₃ cair dihitung dengan persamaan orifice, fraksi yang terbawa ke udara dengan flash fraction, lalu jarak sampai ERPG-2 (150 ppm) dengan dispersi Gaussian (Briggs rural).
6. **Risiko.** PoF dan CoF digabung dalam matriks 5×5 untuk mendapatkan tahun trigger inspeksi.

## Kaitan dengan proposal tesis

Model ini adalah berkonsep dari sebagian kecil perhitungan pada tesis *Pengembangan Model Penjadwalan Inspeksi Berbasis Risiko Dinamis pada Pipeline Ammonia Cair Bertekanan di Indonesia* (koridor konseptual Pupuk Kujang–PLTU Banten 2 Labuan). Geometri dan kondisi operasi diambil dari basis kasus provisional tesis: NPS 4 Sch 40, tekanan operasi 18 barg, tekanan desain 25 barg, temperatur 25 °C, kelas bukaan 5 mm dan 25 mm, dan inventori terisolasi skenario ESD B.

| Lapisan tesis | Status di tugas ini |
|---|---|
| 1. Koridor GIS dan hidraulika | Tidak dimodelkan |
| 2. Degradasi dan PoF (limit state, Weibull sebagai benchmark) | Dimodelkan |
| 3. Pembaruan PoF dengan Dynamic Bayesian Network | Tidak dimodelkan |
| 4. QRA konsekuensi toksik | Disederhanakan (orifice, flash, Gaussian netral) |
| 5. Static vs Dynamic RBI | Disederhanakan (matriks risiko dan tahun trigger) |

## Hasil utama

| Skenario | Rp (Ω·cm²) | CR (mm/th) | PoF kumulatif th 20 (Monte Carlo) | PoF th 20 (Weibull fit) |
|---|---:|---:|---:|---:|
| Low | 6000 | 0,047 | 2,2 × 10⁻⁵ | 1,0 × 10⁻² |
| Base | 3000 | 0,094 | 2,3 × 10⁻² | 8,0 × 10⁻² |
| High | 1500 | 0,189 | 0,54 | 0,49 |

| Bukaan | Laju cair (kg/s) | Jarak ERPG-2, D5 (m) | Jarak ERPG-2, F1,5 (m) |
|---|---:|---:|---:|
| 5 mm | 0,56 | 179 | 980 |
| 25 mm | 13,9 | 1.102 | 10.010 |

| Skenario korosi | Tahun trigger, bukaan 5 mm | Tahun trigger, bukaan 25 mm |
|---|---:|---:|
| Low | tidak dalam 20 tahun | 20 |
| Base | 15 | 11 |
| High | 8 | 5 |

Ada dua temuan yang relevan untuk tesis:

- β hasil fitting sekitar 3,0, lebih tinggi dari nilai provisional 2,0 di tesis. Selain itu, Weibull hasil fitting memberi PoF awal yang jauh lebih besar daripada limit state (pada skenario Low sekitar 460 kali di tahun ke-20). Ini mendukung keputusan tesis untuk menjadikan limit state sebagai basis PoF dan Weibull sebagai pembanding.
- Untuk laju korosi yang sama, bukaan 25 mm memicu inspeksi 3 sampai 4 tahun lebih awal dibanding bukaan 5 mm, karena konsekuensinya sudah berada di kategori tertinggi.

Seluruh angka merupakan hasil skenario dan bukan prediksi untuk aset nyata.

## Struktur repositori

```text
ammonia-pipeline-hybrid-reliability-model/
├── Ammonia_Pipeline_Hybrid_Reliability_Model.ipynb   # notebook utama
├── data/
│   ├── input_parameters.csv     # semua parameter, satuan, status, dan sumber
│   ├── corrosion_scenarios.csv  # Rp untuk skenario Low, Base, High
│   ├── release_scenarios.csv    # kelas bukaan 5 mm dan 25 mm
│   └── weather_classes.csv      # kelas stabilitas D5 dan F1,5
├── results/                     # salinan keluaran dari satu kali Run All
├── references.md
├── requirements.txt
└── README.md
```

## Cara menjalankan

**Google Colab.** Klik tombol *Open in Colab* di atas, lalu pilih **Runtime > Run all**. Notebook membaca file di `data/` langsung dari GitHub, jadi tidak ada file yang perlu diunggah atau path yang perlu diubah. Seluruh proses selesai dalam kurang dari satu menit, dan keluaran (CSV dan PNG) tersimpan di folder `outputs/` pada sesi Colab.

**Lokal.**

```bash
git clone https://github.com/ymtogar0531/ammonia-pipeline-hybrid-reliability-model.git
cd ammonia-pipeline-hybrid-reliability-model
pip install -r requirements.txt
jupyter notebook Ammonia_Pipeline_Hybrid_Reliability_Model.ipynb
```

Untuk mencoba skenario lain, cukup ubah nilai di folder `data/` (misalnya Rp, tekanan operasi, atau ukuran bukaan) lalu jalankan ulang notebook.

## Verifikasi

Notebook menjalankan 34 pemeriksaan otomatis, antara lain: laju korosi naik ketika Rp turun, PoF kumulatif tidak pernah turun, PoF tahunan konsisten dengan PoF kumulatif, median waktu gagal Monte Carlo dekat dengan nilai deterministik, massa release tidak melebihi inventori terisolasi, dan jarak bahaya naik dengan ukuran bukaan serta pada cuaca stabil. Run terakhir: **34 dari 34 lulus**. Pemeriksaan ini adalah verifikasi konsistensi model, bukan validasi terhadap data lapangan.

## Asumsi dan keterbatasan

1. Rp, konstanta Tafel, dan tebal minimum struktural (2,3 mm) adalah asumsi. Di tesis nilai-nilai ini perlu diganti dengan data LPR, ILI, atau benchmark yang dapat ditelusuri.
2. Laju korosi dianggap konstan dan seragam. SCC akibat ammonia, pitting, korosi internal, dan third-party damage tidak dihitung.
3. Laju release memakai tekanan operasi tetap. Penurunan tekanan setelah isolasi ESD, perilaku dense gas, dan medan tidak dihitung, sehingga jarak bahaya adalah batas atas untuk screening. Full-bore rupture tidak dihitung.
4. Batas kategori matriks risiko bersifat ilustratif dan belum memasukkan probabilitas ukuran bukaan, frekuensi cuaca, populasi, maupun model probit.
5. Lapisan Dynamic Bayesian Network (pembaruan PoF dari hasil inspeksi) belum dimasukkan.

## Referensi

Daftar lengkap ada di [references.md](references.md).
