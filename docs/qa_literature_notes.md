# Sunum Soru-Cevap ve Literatür Karşılaştırma Notları

Bu dosya, sunum sırasında hocadan gelebilecek *"Referans videolar neden daha kaliteli?"* ve *"Literatürdeki diğer klasik yöntemlere göre nerede duruyorsunuz?"* sorularına doğrudan ve bilimsel yanıt verebilmek için hazırlanmıştır.

---

## 1. `data/references/` Altındaki StabFR Referans Videoları Neden Çok Daha Kaliteli?

**Kaynak:** Lei Zhang, Qing-Zhuo Zheng, Hong-Kang Liu, Hua Huang (2018). *"Full-Reference Stability Assessment of Digital Video Stabilization Based on Riemannian Metric"*, IEEE Transactions on Image Processing, 27(12), 6051–6063.

- `data/references/` içindeki `walking1_reference.mp4`, `driving1_reference.mp4` ve `largeParallax1_reference.mp4` videoları **yazılımsal bir stabilizasyon algoritmasıyla üretilmemiştir**.
- Veri seti yazarları bu videoları **özel bir çift kamera düzeneğiyle aynı anda fiziksel olarak** kaydetmiştir:
  - **`shaky.mp4`:** Sabitleyicisiz bir **GoPro** kamerasıyla kaydedilen ham titreşimli video.
  - **`groundtruth.mp4` (`*_reference.mp4`):** Yanına monte edilmiş **DJI Osmo (3 eksenli mekanik gimbal)** ile fiziksel olarak stabilize edilerek kaydedilen referans video.

### Neden Yazılımsal Yöntemlerden Üstün Görünürler?
1. **Kırpma (Cropping) ve Yeniden Örnekleme Kaybı Yoktur:** Kamera pozlama anında mekanik olarak sabitlendiği için sonradan piksel bükme (`cv2.warpAffine`) ve kenar kırpma gerekmez; görüş alanı (FOV) ve keskinlik %100 korunur.
2. **Hareket Bulanıklığı (Motion Blur) Oluşmaz:** Sarsıntı ışık sensöre düşmeden engellendiği için yazılımsal yöntemlerin gideremediği motion blur hiç oluşmaz.
3. **3D Paralaks Dalgalanması (Wobble) Yoktur:** Gerçek 3 boyutlu fiziksel dengeleme yapıldığı için 2D global matrislerin yakın/uzak derinlik planlarında yaşadığı paralaks bozulması görülmez.

> **Sunum Notu:** Bu videolar yazılımsal bir rakip değil, **donanımsal üst sınır (hardware ground truth)** niteliğindedir.

---

## 2. Literatürde Bizim Yöntemimizden Daha Zayıf Olan Klasik Yöntemler

Kullandığımız boru hattı (**Shi-Tomasi + 3-seviyeli Pyramidal Lucas-Kanade + Forward-Backward Kontrolü + RANSAC 4-DOF Merkezden Ayrıştırılmış Benzerlik + Simetrik Gaussian Yumuşatma**), literatürdeki erken dönem ve daha basit klasik yöntemlerin temel zayıflıklarını doğrudan çözer:

### A. Bit-Plane Matching (BPM) ve Integral Projection Matching (IPM)
- **Referans:** Ko, S.-J., Lee, S.-H., Jeon, S.-W., & Kang, E.-S. (1999). *"Fast Digital Image Stabilizer Based on Gray-Coded Bit-Plane Matching"*, IEEE Trans. Consumer Electronics; Ertürk, S. (2002).
- **Zayıflıkları:**
  - Yalnızca **2-DOF yatay/dikey öteleme `(dx, dy)`** kestirir; kamera dönmesini (**rotasyon `Δθ`**) hiç modellemez.
  - **RANSAC / aykırı değer reddi yoktur**; sahneden geçen büyük bir araç veya yaya kestirimi bozar.
  - Alt-piksel (sub-pixel) hassasiyeti düşüktür (bizim sentetik deneydeki `0.03 px` RMSE doğruluğuna ulaşamaz).

### B. FFT Faz Korelasyonu (Phase Correlation)
- **Referans:** Kuglin & Hines (1975); Ertürk (2003).
- **Zayıflıkları:**
  - Frekans uzayında global öteleme hesaplar; ön plan hareketli nesneleri arka plandan ayıramaz.
  - Temel biçiminde rotasyona duyarlıdır; güçlü paralaks ve kenar artefaktlarında korelasyon tepesi bozulur.

### C. Piramitsiz (Tek Seviyeli) Lucas-Kanade ve RANSAC'sız En Küçük Kareler (OLS)
- **Zayıflıkları:**
  - **Tek seviyeli LK:** `1–2 px` üzerindeki ani sarsıntılarda (ör. `walking1` deneyindeki `-20 px` adım sıçramalarında) takibi kaybeder.
  - **RANSAC'sız OLS:** Yalnızca %5–10 oranında hatalı akış veya hareketli nesne eşleşmesi bile tüm global dönüşümü arka plandan saptırır.

### D. Kendi Deneylerimizde Doğrudan Karşılaştırdığımız Daha Zayıf Alternatifler
- **Kutu Filtresi (Moving Average):** Aynı pencere genişliğinde (`W=15, W=30`) frekans uzayındaki `sinc` yan lobları nedeniyle Gaussian filtremize göre **hem daha yüksek ivme RMS (daha az pürüzsüz)** hem de **daha fazla kırpma kaybı** üretir.
- **6-DOF Tam Afin (`estimateAffine2D`):** `largeParallax1` deneyinde ekstra kesme (shear) serbestlik derecesi gürültü altında RANSAC inlier kararlılığını düşürür (`Min Inlier: %72.8` vs. 4-DOF Similarity `%75.0`).
- **Merkezden Ayrıştırılmamış `(0,0)` Orijinli Parametre Yumuşatma:** `cv2.estimateAffinePartial2D` çıktısındaki ham `m02, m12` değerleri doğrudan yumuşatıldığında, rotasyon yumuşatması yapay öteleme kayması (drift) üretir; merkez `(W/2, H/2)` etrafında ayrıştırma bu hatayı önler.

---

## 3. Literatürde Bir Üst Basamak Olan İleri Klasik Yöntemler

Hocanın *"Daha iyisi nasıl yapılır?"* sorusuna verilecek klasik (derin öğrenmesiz) yanıtlar:

1. **L1-Optimal Camera Paths (Grundmann et al., CVPR 2011):** Sabit alçak geçiren filtreler yerine doğrusal programlama ile 1., 2. ve 3. türevleri minimize ederek tripod benzeri sabit ve sabit hızlı pan segmentleri üretir, kırpma sınırını doğrudan kısıt olarak ekler.
2. **Bundled Camera Paths (Liu et al., SIGGRAPH 2013):** Tek bir global 2D matris yerine görüntüyü `4×4` veya `8×8` ağ (mesh) hücrelerine bölerek her hücrede yerel homografi uygular; **3D paralaks** sorununu (Deney 3) çözer.
3. **Nedensel (Causal) Kalman Filtreleme:** Gelecek kare beklemeden sıfır gecikmeli canlı (real-time streaming) stabilizasyon sağlar.

---

## 4. Hoca İçin Hazır Özet Cevap

> *"Literatürdeki erken dönem klasik yöntemler (Bit-Plane Matching, Integral Projection, Faz Korelasyonu veya RANSAC'sız tek seviyeli LK) ya yalnızca 2-DOF öteleme kestirdikleri için rotasyonu kaçırır, ya hareketli ön plan nesnelerini reddedemez ya da büyük adım sarsıntılarında takibi kaybeder. Bizim 4-DOF merkezden ayrıştırılmış RANSAC + 3-seviyeli Pyramidal LK + simetrik Gaussian boru hattımız bu eksikleri CPU'da >200 FPS hızla ve sentetik deneyde 0.03 px RMSE hassasiyetiyle çözer. StabFR referans videoları ise DJI Osmo mekanik gimbal ile çekilmiş donanımsal üst sınırdır; yazılımsal olarak bir sonraki klasik aşama 3D paralaksı çözen mesh tabanlı yöntemler (Bundled Paths) ve L1-Optimal yol planlamadır."*
