# Model Hibrida Korosi dan Reliability untuk Pipa Ammonia

**Project:** First-Principles-Based Corrosion Degradation and Weibull Reliability Modelling for a Hypothetical Ammonia Process Pipeline

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ymtogar0531/ammonia-pipeline-hybrid-reliability-model/blob/main/Ammonia_Pipeline_Hybrid_Reliability_Model.ipynb)

## 1. Ringkasan proyek

Proyek ini mengembangkan model komputasi Python untuk mengevaluasi degradasi korosi dan reliability pada segmen perpipaan proses ammonia hipotetik di dalam fasilitas. Model mengintegrasikan konversi laju korosi elektrokimia berdasarkan Hukum Faraday, perhitungan pressure design thickness menggunakan persamaan ASME B31.3, model deterministik penipisan dinding, dan analisis reliability berbasis distribusi Weibull.

**Klasifikasi:** First-Principles-Based Hybrid Model. Komponen degradasi menggunakan hubungan fisik elektrokimia dan mekanika perpipaan, sedangkan komponen Weibull menambahkan analisis probabilistik. Model ini tidak menggunakan Machine Learning.

## 2. Ruang lingkup dan batasan

Model mengasumsikan **korosi eksternal seragam** pada permukaan pipa baja karbon yang terpapar elektrolit basah, misalnya pada area coating defect. Model tidak mengasumsikan bahwa ammonia di dalam pipa menyebabkan korosi eksternal tersebut.

Model tidak menghitung internal corrosion, ammonia-induced stress corrosion cracking (SCC), pitting corrosion, microbiologically influenced corrosion, erosion, fatigue, laju kebocoran, source term, toxic dispersion, maupun quantitative risk assessment (QRA).

Seluruh parameter mewakili studi kasus hipotetik, bukan data aset aktual. Karena itu, hasil simulasi berfungsi sebagai demonstrasi metodologi dan tidak mewakili prediksi kegagalan aktual.

## 3. Struktur repository

Seluruh berkas saat ini berada langsung di root repository:

```text
ammonia-pipeline-hybrid-reliability-model/
├── Ammonia_Pipeline_Hybrid_Reliability_Model.ipynb
├── README.md
├── requirements.txt
├── references.md
├── model_functions.py
├── scenario_summary.csv
├── time_series.csv
├── figure_1_wall_thickness.png
├── figure_2_reliability.png
└── figure_3_probability_of_failure.png
```

Notebook bersifat mandiri (*self-contained*) dan mendefinisikan fungsi perhitungan di dalam notebook. Berkas `model_functions.py` menyediakan fungsi pendukung untuk penggunaan Python terpisah; notebook saat ini tidak mengimpor berkas tersebut. Berkas CSV dan PNG di root merupakan hasil simulasi yang disertakan sebagai referensi. Ketika notebook dijalankan kembali, notebook menyimpan keluaran baru ke direktori `outputs/` pada lingkungan eksekusi.

## 4. Dasar matematis model

### 4.1 Konversi corrosion current density menjadi corrosion rate

Model menggunakan bentuk konversi Hukum Faraday sebagaimana dijelaskan ASTM G102-23:

$$
CR_{\mathrm{mm/year}} =
3.27 \times 10^{-3}
\frac{i_{\mathrm{corr}} EW}{\rho}
$$

dengan:
- $i_{\mathrm{corr}}$: corrosion current density dalam $\mu A/cm^2$;
- $EW$: equivalent weight numerik untuk reaksi pelarutan logam;
- $\rho$: densitas material dalam $g/cm^3$.

Model mengasumsikan besi larut sebagai $Fe^{2+}$, sehingga $EW=55.845/2=27.9225$. Model membagi hasil mm/year dengan 12 untuk memperoleh mm/month.

**Catatan penting:** tiga nilai corrosion current density pada notebook merupakan nilai asumsi yang dihitung balik untuk mempertahankan skenario corrosion rate dari workbook awal, yaitu 0,01; 0,02; dan 0,03 mm/month. Nilai tersebut bukan hasil pengukuran LPR atau data lapangan. Dengan demikian, model menjalankan konversi berbasis Hukum Faraday untuk studi skenario, bukan memprediksi corrosion current density dari kondisi elektrokimia lingkungan.

### 4.2 Pressure design thickness

Model menggunakan bentuk persamaan ASME B31.3-2024 Paragraph 304.1.2 Equation (3a):

$$
t_p = \frac{PD}{2(SEW+PY)}
$$

dengan $P$ dalam MPa, $D$ dalam mm, dan $S$ dalam MPa. Model memeriksa batas penerapan persamaan, yaitu $t_p < D/6$ dan $P/(SE) \leq 0.385$.

Dengan input hipotetik yang digunakan, model menghasilkan pressure-only design thickness sekitar **5,8223 mm**.

Nilai tersebut belum memasukkan mechanical allowance, corrosion allowance, erosion allowance, maupun manufacturing tolerance. Karena itu, model menggunakan $t_p$ hanya sebagai *pressure-only screening threshold*, bukan sebagai minimum required thickness final yang telah memenuhi seluruh persyaratan kode.

### 4.3 Remaining wall thickness

$$
t_w(t)=\max(0,t_0-CR \times t)
$$

Model mengasumsikan corrosion rate konstan pada setiap skenario. Fungsi maksimum nol mencegah model menghasilkan ketebalan negatif. Proyeksi ketebalan di bawah pressure-only screening threshold menunjukkan bahwa skenario telah melewati batas screening model dan tidak boleh ditafsirkan sebagai kondisi operasi yang dapat diterima.

### 4.4 Weibull reliability dan probability of failure

$$
R(t)=\exp\left[-\left(\frac{t}{\eta}\right)^\beta\right]
$$

$$
PoF(t)=1-R(t)
$$

Model menetapkan shape parameter $\beta=2.5$ dan menghitung scale parameter sebagai:

$$
\eta=\frac{t_0-t_p}{CR}
$$

Nilai $\eta$ berfungsi sebagai *characteristic-life proxy* yang diturunkan dari waktu nominal untuk mencapai pressure-only screening threshold. Model tidak melakukan statistical fitting terhadap failure-time dataset. Pada $t=\eta$, distribusi Weibull menghasilkan PoF sebesar 63,21%; oleh karena itu, $\eta$ bukan waktu kegagalan deterministik.

Model menggunakan PoF threshold 10% hanya untuk demonstrasi matematis. Nilai tersebut bukan risk acceptance criterion, interval inspeksi RBI, maupun rekomendasi operasi.

## 5. Parameter input

| Parameter | Nilai | Satuan | Klasifikasi |
|---|---:|---|---|
| Initial measured wall thickness | 10.0 | mm | Hipotetik |
| Internal design pressure | 4.0 | MPa | Hipotetik |
| Pipe outside diameter | 406.4 | mm | Hipotetik |
| Allowable stress, S | 138.0 | MPa | Asumsi engineering |
| Quality factor, E | 1.0 | - | Asumsi |
| Weld factor, W | 1.0 | - | Asumsi |
| Coefficient, Y | 0.4 | - | Asumsi baja feritik |
| Weibull shape, beta | 2.5 | - | Fixed |
| Simulation horizon | 400 | bulan | Fixed |
| PoF threshold | 10% | - | Ilustratif |

Nilai allowable stress, quality factor, weld factor, coefficient, design temperature, dan material grade harus diverifikasi terhadap spesifikasi material serta edisi kode yang berlaku sebelum penggunaan engineering.

## 6. Hasil simulasi

| Skenario | Corrosion rate (mm/month) | Time to pressure-only thickness (bulan) | PoF 10% trigger (bulan) |
|---|---:|---:|---:|
| Low | 0.010 | 417.8 | 169.8 |
| Base | 0.020 | 208.9 | 84.9 |
| High | 0.030 | 139.3 | 56.6 |

| Skenario | RWT pada bulan 120 (mm) | PoF pada bulan 120 | RWT pada bulan 400 (mm) | PoF pada bulan 400 |
|---|---:|---:|---:|---:|
| Low | 8.80 | 4.33% | 6.00 | 59.22% |
| Base | 7.60 | 22.13% | 2.00 | 99.37% |
| High | 6.40 | 49.81% | 0.00 | 99.9999% |

Skenario Low belum melewati pressure-only screening threshold pada akhir horizon 400 bulan. Skenario Base dan High telah melewati threshold tersebut sebelum akhir horizon. Hasil setelah titik pelampauan hanya menunjukkan ekstrapolasi matematis.

## 7. Cara menjalankan di Google Colab

1. Buka notebook melalui badge **Open in Colab** di bagian atas README atau melalui tautan notebook pada repository.
2. Di Google Colab, pilih **Runtime > Run all**.
3. Pastikan seluruh cell berjalan tanpa error.
4. Periksa tabel hasil, tiga grafik, dan bagian mathematical validation.
5. Notebook membuat direktori `outputs/` pada lingkungan eksekusi dan menyimpan `scenario_summary.csv`, `time_series.csv`, serta tiga file PNG di direktori tersebut.

Notebook memuat parameter dan fungsi perhitungan secara mandiri. Notebook tidak memerlukan file Excel lokal, path komputer pribadi, atau dataset eksternal untuk menjalankan simulasi.

Untuk menjalankan model pada lingkungan Python lokal, instal dependensi dengan:

```bash
pip install -r requirements.txt
```

## 8. Validasi komputasi

Notebook menjalankan 30 pemeriksaan matematis yang mencakup:
- urutan corrosion rate dari skenario Low hingga High;
- kondisi awal remaining wall thickness, reliability, dan PoF;
- tren monotonic wall-thickness degradation;
- tren monotonic reliability dan PoF;
- identitas $R(t)+PoF(t)=1$;
- konsistensi waktu nominal mencapai pressure-only screening threshold;
- konsistensi perhitungan PoF threshold;
- batas penerapan persamaan pressure thickness.

Pengujian notebook di Google Colab melalui **Runtime > Run all** menghasilkan **30 dari 30 pemeriksaan matematis lulus (100%)** tanpa error yang dilaporkan. Notebook juga berhasil menghasilkan tiga grafik PNG dan dua file CSV pada direktori `outputs/`. Hasil ini menunjukkan konsistensi matematis dan keberhasilan eksekusi model pada skenario yang diuji. Pemeriksaan ini bukan validasi empiris terhadap data kegagalan atau hasil inspeksi pipa ammonia aktual.

## 9. Batasan engineering

1. Seluruh input merepresentasikan studi kasus hipotetik, bukan data aktual pipa ammonia.
2. ASTM G102 mengasumsikan korosi seragam. Korosi lokal dapat menyebabkan metode ini meremehkan kehilangan material.
3. Corrosion current density merupakan nilai asumsi yang dihitung balik dari skenario corrosion rate sebelumnya, bukan hasil pengukuran elektrokimia.
4. Model mengasumsikan corrosion current density dan corrosion rate konstan pada setiap skenario.
5. Perhitungan pressure thickness menggunakan bentuk persamaan ASME B31.3 untuk in-plant process piping. Pengguna harus memverifikasi material allowable stress, quality factor, weld factor, coefficient, design temperature, allowance, dan manufacturing tolerance.
6. Nilai 5,8223 mm hanya merupakan pressure-only screening threshold, bukan minimum required thickness final yang memenuhi seluruh persyaratan kode.
7. Jalur transportasi liquid anhydrous ammonia dapat masuk lingkup ASME B31.4. Pengguna harus memastikan governing code berdasarkan batas sistem dan karakteristik layanan.
8. Weibull shape parameter ditetapkan sebesar 2,5. Scale parameter dihitung sebagai characteristic-life proxy, bukan melalui statistical fitting.
9. Nilai PoF dan trigger 10% merupakan output ilustratif. Nilai tersebut tidak merepresentasikan probabilitas kegagalan yang telah dikalibrasi atau interval inspeksi yang telah disetujui.
10. Model tidak menghitung laju pelepasan ammonia, toxic dispersion, individual risk, societal risk, maupun QRA.

## 10. Referensi

1. ASTM International. (2023). *ASTM G102-23: Standard Practice for Calculation of Corrosion Rates and Related Information from Electrochemical Measurements*. https://doi.org/10.1520/G0102-23
2. ASME. (2024). *ASME B31.3-2024: Process Piping*. Paragraph 304.1.2. https://www.asme.org/codes-standards/find-codes-standards/b31-3-process-piping
3. Yanagimoto, F., Shiotani, K., Sakakibara, Y., Watanabe, Y., & Tada, E. (2025). Stress corrosion cracking of steels in liquid ammonia: A comprehensive literature review. *International Journal of Hydrogen Energy, 120*, 89–100. https://doi.org/10.1016/j.ijhydene.2025.03.280
4. Zelmati, D., Bouledroua, O., Ghelloudj, O., Amirat, A., & Djukic, M. B. (2022). A probabilistic approach to estimate the remaining life and reliability of corroded pipelines. *Journal of Natural Gas Science and Engineering*, Article 104387. https://doi.org/10.1016/j.jngse.2021.104387
5. Li, C., Yang, F., Jia, W., Liu, C., Zeng, J., Song, S., & Zhang, Y. (2023). Pipelines reliability assessment considering corrosion-related failure modes and probability distributions characteristic using subset simulation. *Process Safety and Environmental Protection, 178*, 226–239. https://doi.org/10.1016/j.psep.2023.08.013
6. Xiao, R., Zayed, T., Meguid, M. A., & Sushama, L. (2025). Reliability analysis of gas pipelines considering spatial and temporal corrosion variability. *Journal of Pipeline Science and Engineering, 5*(3), Article 100256. https://doi.org/10.1016/j.jpse.2025.100256
7. ASME. (2025). *ASME B31.4-2025: Pipeline Transportation Systems for Liquids and Slurries*. https://www.asme.org/codes-standards/find-codes-standards/b31-4-pipeline-transportation-systems-liquids-slurries
