# Model Hibrida Korosi dan Reliability untuk Pipa Ammonia

## Judul proyek

**First-Principles-Based Corrosion Degradation and Weibull Reliability
Modelling for a Hypothetical Ammonia Process Pipeline**

## Ringkasan proyek

Proyek ini mengembangkan model Python untuk mengevaluasi degradasi
korosi dan reliability pada segmen perpipaan proses ammonia hipotetik di
dalam fasilitas. Model mengintegrasikan konversi laju korosi
elektrokimia berdasarkan Hukum Faraday, perhitungan pressure design
thickness menggunakan persamaan ASME B31.3, model deterministik
penipisan dinding, dan analisis reliability berbasis distribusi Weibull.

**Klasifikasi model:** First Principle-Based Hybrid Model. Komponen
fisik menggunakan prinsip elektrokimia dan mekanika perpipaan, sedangkan
komponen Weibull menambahkan analisis probabilistik time-to-failure.
Model tidak menggunakan Machine Learning.

## Ruang lingkup

Model mengasumsikan korosi eksternal seragam pada permukaan pipa baja
karbon yang terpapar elektrolit basah, misalnya pada area coating
defect. Model tidak mengasumsikan bahwa ammonia di dalam pipa
menyebabkan korosi eksternal tersebut.

Model tidak menghitung internal corrosion, ammonia-induced stress
corrosion cracking (SCC), pitting corrosion, microbiologically
influenced corrosion, erosion, fatigue, laju kebocoran, source term,
toxic dispersion, maupun quantitative risk assessment (QRA).

## Struktur repositori

``` text
ammonia_pipeline_hybrid_model/
├── Ammonia_Pipeline_Hybrid_Reliability_Model.ipynb
├── README.md
├── requirements.txt
├── data/
│   ├── model_inputs.csv
│   └── corrosion_scenarios.csv
├── src/
│   └── model_functions.py
├── outputs/
│   ├── scenario_summary.csv
│   ├── time_series.csv
│   ├── figure_1_wall_thickness.png
│   ├── figure_2_reliability.png
│   └── figure_3_probability_of_failure.png
└── references.md
```

## Persamaan model

### 1. Konversi corrosion current density menjadi corrosion rate

ASTM G102-23 menjelaskan konversi berdasarkan Hukum Faraday untuk
menghitung laju penetrasi korosi seragam:

``` python
CR_mm_per_year = 3.27e-3 * i_corr * equivalent_weight / density
CR_mm_per_month = CR_mm_per_year / 12
```

Model menggunakan `i_corr` dalam µA/cm², equivalent weight dalam
g/equivalent, dan density dalam g/cm³. Model mengasumsikan besi
mengalami pelarutan sebagai Fe2+, sehingga equivalent weight besi
bernilai 55,845/2 atau 27,9225 g/equivalent.

Model menggunakan tiga nilai corrosion current density ilustratif yang
dihitung balik agar menghasilkan skenario corrosion rate dari workbook
awal, yaitu 0,01; 0,02; dan 0,03 mm/month. Nilai tersebut bukan hasil
pengukuran LPR maupun data lapangan.

### 2. Pressure design thickness

Model menggunakan bentuk persamaan ASME B31.3-2024 Paragraph 304.1.2
Equation (3a):

``` python
t_pressure = P * D / (2 * (S * E * W + P * Y))
```

Model menggunakan tekanan `P` dalam MPa, outside diameter `D` dalam mm,
dan allowable stress `S` dalam MPa. Model memeriksa batas penerapan
persamaan, yaitu `t_pressure < D/6` dan `P/(S*E) <= 0.385`.

Perhitungan menghasilkan pressure-only design thickness sekitar **5,822
mm**. Nilai tersebut belum mencakup tambahan mechanical, corrosion, atau
erosion allowance serta manufacturing tolerance. ASME B31.3
mendefinisikan minimum required thickness sebagai `t_m = t + c`. Oleh
karena itu, proyek ini menggunakan `t_pressure` hanya sebagai screening
threshold akademis dan tidak mengklaim kepatuhan desain terhadap seluruh
persyaratan kode.

### 3. Remaining wall thickness

``` python
remaining_wall_thickness = max(0, initial_wall_thickness - corrosion_rate * time)
```

Model mengasumsikan corrosion rate konstan pada setiap skenario. Fungsi
maksimum nol mencegah model menghasilkan ketebalan negatif. Ketika
proyeksi ketebalan turun di bawah pressure-only threshold, model
menandai bahwa skenario telah melewati batas screening.

### 4. Weibull reliability dan probability of failure

``` python
reliability = exp(-((time / eta) ** beta))
probability_of_failure = 1 - reliability
eta = (initial_wall_thickness - pressure_design_thickness) / corrosion_rate
```

Model menetapkan parameter bentuk Weibull `beta = 2.5` dan menghitung
parameter skala sebagai characteristic-life proxy. Model tidak melakukan
statistical fitting terhadap dataset waktu kegagalan. Pada `time = eta`,
cumulative probability of failure distribusi Weibull mencapai 63,21%,
sehingga `eta` bukan waktu kegagalan deterministik.

Model menggunakan PoF threshold 10% hanya untuk demonstrasi matematis.
Nilai tersebut bukan risk acceptance criterion, interval inspeksi API
580/581, maupun rekomendasi operasi.

## Parameter utama

  Parameter                           Nilai Satuan   Klasifikasi
  --------------------------------- ------- -------- ---------------------
  Initial measured wall thickness      10,0 mm       Hipotetik
  Design pressure                       4,0 MPa      Hipotetik
  Pipe outside diameter               406,4 mm       Hipotetik
  Allowable stress                    138,0 MPa      Engineering input
  Quality factor E                      1,0 \-       Asumsi
  Weld factor W                         1,0 \-       Asumsi
  Coefficient Y                         0,4 \-       Asumsi baja feritik
  Weibull shape beta                    2,5 \-       Fixed
  Simulation horizon                    400 bulan    Fixed
  PoF trigger                           10% \-       Ilustratif

## Ringkasan hasil skenario

  -----------------------------------------------------------------------
  Skenario           Corrosion rate            Time to    PoF 10% trigger
                         (mm/month)      pressure-only            (bulan)
                                     thickness (bulan) 
  -------------- ------------------ ------------------ ------------------
  Low                         0,010              417,8              169,8

  Base                        0,020              208,9               84,9

  High                        0,030              139,3               56,6
  -----------------------------------------------------------------------

Notebook menghasilkan ringkasan skenario dan time series bulanan di
direktori `outputs/`.

## Cara menjalankan model di Google Colab

1.  Unggah repositori GitHub Public atau buka notebook langsung dari
    repositori.
2.  Pilih **Open in Colab**.
3.  Buka `Ammonia_Pipeline_Hybrid_Reliability_Model.ipynb`.
4.  Pilih **Runtime \> Run all**.
5.  Notebook menghitung seluruh skenario, menampilkan tiga grafik,
    menjalankan validasi matematis, dan menyimpan file CSV serta PNG ke
    direktori `outputs/`.

Notebook memuat seluruh input dan fungsi perhitungan. Notebook tidak
bergantung pada file Excel lokal, path privat, atau dataset eksternal.

Untuk menjalankan model pada lingkungan Python lokal, instal dependensi
berikut:

``` bash
pip install -r requirements.txt
```

## Reproducibility dan validasi

Notebook memeriksa kondisi awal, tren penurunan wall thickness, tren
penurunan reliability, tren kenaikan PoF, identitas
`Reliability + PoF = 1`, batas penerapan persamaan pressure thickness,
konsistensi waktu nominal mencapai pressure-only threshold, serta
ketepatan perhitungan PoF trigger.

## Batasan engineering

1.  Seluruh input merepresentasikan studi kasus hipotetik, bukan data
    aktual pipa ammonia.
2.  Konversi ASTM G102 mengasumsikan korosi seragam. Korosi lokal
    memerlukan metode penilaian yang berbeda.
3.  Nilai corrosion current density merupakan asumsi yang dihitung balik
    dari skenario corrosion rate sebelumnya. Nilai tersebut tidak
    mewakili hasil pengukuran elektrokimia.
4.  Model mengasumsikan corrosion current density dan corrosion rate
    konstan pada setiap skenario.
5.  Perhitungan pressure thickness menggunakan bentuk persamaan ASME
    B31.3 untuk in-plant process piping. Pengguna harus memverifikasi
    allowable stress, quality factor, weld factor, coefficient, design
    temperature, allowance, dan manufacturing tolerance berdasarkan data
    proyek.
6.  Model tidak memasukkan tambahan code allowance dan manufacturing
    tolerance. Nilai 5,822 mm hanya merupakan pressure-only screening
    threshold, bukan minimum required thickness final yang memenuhi
    seluruh persyaratan kode.
7.  Jalur transportasi liquid anhydrous ammonia dapat masuk lingkup ASME
    B31.4-2025. Pengguna harus memastikan kode yang berlaku berdasarkan
    batas sistem dan karakteristik layanan.
8.  Model menetapkan Weibull shape parameter sebesar 2,5. Model
    menghitung scale parameter sebagai characteristic-life proxy dari
    penipisan dinding, bukan melalui statistical fitting.
9.  Nilai PoF dan trigger 10% merupakan output ilustratif. Nilai
    tersebut tidak merepresentasikan probabilitas kegagalan yang telah
    dikalibrasi atau interval inspeksi yang telah disetujui.
10. Model tidak menghitung laju pelepasan ammonia, toxic dispersion,
    individual risk, societal risk, maupun QRA.

## Referensi

Lihat [`references.md`](references.md) untuk daftar referensi teknis dan
tautan DOI.
