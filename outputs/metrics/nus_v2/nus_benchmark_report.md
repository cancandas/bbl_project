# NUS Benchmark Sonuçları

Veri seti: NUS (Liu et al., SIGGRAPH 2013), 6 kategori, 143 video. Metrikler DIFRINT protokolüyle hesaplandı (`src/benchmark_metrics.py`). Tüm metriklerde yüksek değer daha iyi.

## Tablo 1: Yayınlanmış yöntemlerle birleşik karşılaştırma (NUS ortalaması)

| Yöntem | Tür | Cropping ↑ | Distortion ↑ | Stability ↑ | Kaynak |
|---|---|---|---|---|---|
| Bundled Camera Paths (Liu et al., 2013) | classical (mesh-based) | 0.84 | 0.93 | 0.89 | FuSta Tablo 2 |
| L1Stabilizer (ref. [18] in FuSta) | classical (L1-optimal paths) | 0.74 | 0.92 | 0.89 | FuSta Tablo 2 |
| Adobe Premiere Pro 2020 Warp Stabilizer | commercial | 0.74 | 0.82 | 0.87 | FuSta Tablo 2 |
| Yu & Ramamoorthi (2020) | deep learning | 0.86 | 0.91 | 0.85 | FuSta Tablo 2 |
| StabNet (Wang et al., 2018) | deep learning (online) | 0.66 | 0.88 | 0.82 | FuSta Tablo 2 |
| DIFRINT (Choi & Kweon, 2020) | deep learning (full-frame) | 1.00 | 0.96 | 0.83 | FuSta Tablo 2 |
| FuSta (Liu et al., 2021) | deep learning (full-frame) | 1.00 | 0.96 | 0.85 | FuSta Tablo 2 |
| **Bizim yöntem** (Shi-Tomasi + PyrLK + RANSAC + Gaussian w=15) | klasik (2D benzerlik) | 0.83 | 0.99 | 0.84 | bu repo, 143 video |
| Stabilize edilmemiş giriş (referans) | - | 1.00 | 1.00 | 0.82 | bu repo, 143 video |

Sıralama (yayınlanmış 7 yöntem + bizim, 2 basamağa yuvarlanmış):

- Cropping: 5. sıra / 8
- Distortion: 1. sıra / 8
- Stability: 6. sıra / 8

## Tablo 2: Bizim yöntemin kategori bazında sonuçları

| Kategori | Video | Cropping ↑ | Distortion ↑ | Stability ↑ | S (öteleme) | S (dönme) | Giriş Stability | ΔS |
|---|---|---|---|---|---|---|---|---|
| Regular | 23 | 0.91 | 1.00 | 0.78 | 0.77 | 0.79 | 0.75 | +0.03 |
| QuickRotation | 29 | 0.80 | 0.96 | 0.92 | 0.93 | 0.90 | 0.89 | +0.02 |
| Zooming | 29 | 0.82 | 0.99 | 0.88 | 0.90 | 0.85 | 0.86 | +0.01 |
| Parallax | 17 | 0.89 | 1.00 | 0.82 | 0.83 | 0.81 | 0.80 | +0.02 |
| Crowd | 23 | 0.86 | 1.00 | 0.81 | 0.85 | 0.77 | 0.77 | +0.04 |
| Running | 22 | 0.71 | 0.99 | 0.82 | 0.86 | 0.77 | 0.77 | +0.05 |
| **Ortalama (videolar)** | 143 | 0.83 | 0.99 | 0.84 | 0.86 | 0.82 | 0.82 | +0.03 |
| **Ortalama (kategoriler)** | - | 0.83 | 0.99 | 0.84 | | | | |

## Notlar

- Yayınlanmış değerler: FuSta, ICCV 2021, Table 2 (arXiv:2102.06205). Bu makale kategori bazında değer vermiyor, o yüzden kıyas yalnızca ortalama üzerinden yapılabiliyor. FuSta'nın ortalamayı videolar üzerinden mi kategoriler üzerinden mi aldığı belirtilmemiş; Tablo 1'de video ortalaması kullanıldı.
- Distortion metriği homografinin anizotropik ölçeklenmesini ölçer. Bizim yöntem yalnızca 2D benzerlik dönüşümü (öteleme + dönme, eşit ölçek) uyguladığı için yapısal olarak ~1.00 çıkar; mesh / homografi tabanlı yöntemlerle bu sütunda kıyas avantajlıdır ama yöntemin paralaks gibi durumları modelleyemediğinin de bir yansımasıdır.
- Cropping: bizim yöntem kırpıp orijinal çözünürlüğe büyütüyor (adaptive crop, kenar başına en fazla %15). DIFRINT / FuSta full-frame yöntemler olduğu için 1.00 alıyor.
- Homografi kestirilemeyen ve atlanan kare çifti sayısı (toplam): 41.
- Elimizdeki NUS kopyasında 143 video var (literatürde genelde 144 olarak geçiyor).
- İşleme hızı bu çalıştırmadan raporlanmadı: test sırasında CPU kullanımı yarıya sınırlandı.
- `QuickRotation/5.mp4` distortion = 0.27 (histogramda x ekseni 0.90'dan başladığı için görünmez). Tek bir bulanık karede (167) ölçülüyor; karede gözle görülür bir esneme yok, homografi kestirimi hatası olduğu değerlendiriliyor. Aynı karede kırpma sınırı aşıldığı için altta siyah bant var.
