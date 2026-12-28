# FACTurk Claim Classification

Türkçe bir iddianın metninden, doğrulama kuruluşlarının verdiği etiketi tahmin eden Python projesi. [FACTurk](https://huggingface.co/datasets/ealtuncu/FACTurk) veri kümesindeki `claim` alanını kullanarak `normalised_rating` etiketini (False veya True) tahmin eder.

**Kapsam:** Model yalnızca iddia metnini görür. Tahmin, iddianın doğruluğunu kanıtlamaz. Veri kümesi doğrulama kuruluşlarının incelemeyi seçtiği iddialarla sınırlıdır.

**İlk kez Colab’da tam deney yapacaksanız** önce [FACTurk_v2_1.ipynb](FACTurk_v2_1.ipynb) ile BERTurk’u eğitin, ardından [FACTurk_V4.ipynb](FACTurk_V4.ipynb) ile modelleri karşılaştırın. [Adım adım Colab rehberine geçin](#colab-rehberi).

## Yerel kurulum

Python 3.10 veya üzeriyle temel modeli eğitmek ve etkileşimli tahmin yapmak için aşağıdaki komutları sırayla çalıştırın. Naif Bayes için ek paket gerekmez.

```sh
git clone https://github.com/semihsabur/FACTurk-Claim-Classification.git
cd FACTurk-Claim-Classification
python haber.py
python haber.py --dene
```

İlk çalıştırmada veri kümesi indirilir. İndirme başarısız olursa Hugging Face üzerinden ana CSV dosyasını indirip `haber.py` ile aynı dizine `facturk.csv` adıyla kaydedin. Windows’ta eğitim için `Egit.cmd`, tahmin için `Dene.cmd` kullanılabilir.

Eğitim, kelime ağırlıklarını `model.json` dosyasına, doğruluk, makro F1 ve karışıklık matrislerini `sonuclar.json` dosyasına yazar. Bilinmeyen kelimeler yok sayılır. Testte eşit puanlar False sınıfına gider.

## Proje rehberi

| Amaç | Dosya |
| --- | --- |
| Veri temizleme ve gruplara göre bölme | [veri.py](veri.py) |
| Naif Bayes ve TF-IDF + doğrusal SVM | [model.py](model.py) |
| BERTurk eğitimi ve kayıtları | [FACTurk_v2_1.ipynb](FACTurk_v2_1.ipynb) |
| Ortak test kümesinde karşılaştırma ve kanıt değerlendirmesi | [FACTurk_V4.ipynb](FACTurk_V4.ipynb) |
| Yerel kanıt uygulaması | [Kanit/README.md](Kanit/README.md) |
| Proje raporu | [Rapor.pdf](Rapor.pdf) |

Kanıt uygulamasını `python Kanit/uygulama.py` ile başlatabilirsiniz. Canlı aramayı açarsanız iddia metni Türkçe Vikipedi’ye gönderilir.

## Python modülleri

`veri.py` içindeki `FACTurkDataset` veriyi indirir veya yerel CSV dosyasından okur. Aynı iddia grubunu tek bölümde tutar. `model.py` içindeki sınıfları Jupyter olmadan kullanabilirsin.

```python
from veri import FACTurkDataset
from model import NaiveBayes

train, validation, test = FACTurkDataset(".").load()
model = NaiveBayes.fit(train)
model.save("model.json")
print(NaiveBayes.load("model.json").predict("Örnek iddia"))
```

Tahmin 0 (yanlış), 1 (doğru) veya bilinen kelime yoksa None olur. Bunlar metinden tahmin edilen veri kümesi etiketleridir.

V4’teki TF-IDF ve doğrusal SVM karşılaştırmasını CPU üzerinde çalıştırmak için aşağıdaki komutları kullan.

```sh
python -m pip install -r requirements-svm.txt
python haber.py --svm
```

`TfidfSVM` doğrulama kümesindeki makro F1 ile C seçer. Sonuçlar `sonuclar.json` dosyasına yazılır. `--dene` kaydedilmiş Naif Bayes modelini kullanır. Testler için `python test_haber.py` ve `python Kanit/testler.py` çalıştır.

## Colab rehberi

| Hedefiniz | İlk açılacak defter | Sonraki adım |
| --- | --- | --- |
| BERTurk dahil ilk tam deney | `FACTurk_v2_1.ipynb` | Eğitim bitince aynı Drive hesabıyla V4’ü açın. |
| Drive’da mevcut BERTurk kaydıyla karşılaştırma | `FACTurk_V4.ipynb` | `drive_kullan=True` seçin. |
| Yalnızca temel modelleri deneme | `FACTurk_V4.ipynb` | `drive_kullan=False` seçin. BERTurk atlanır. |

İki defter de gerekli Python kodunu içerir. Eski sürümleri, `.py` dosyalarını veya proje klasörünü yüklemeniz gerekmez. V4’teki kanıt incelemesi için ayrıca V3 defterini çalıştırmanız gerekmez.

### 1. Colab’a yükleme

1. Tam deney için [V2.1’i Colab’da açın](https://colab.research.google.com/github/semihsabur/FACTurk-Claim-Classification/blob/main/FACTurk_v2_1.ipynb). Doğrudan V4 kullanacaksanız 3. bölümdeki bağlantıyı açın.
2. Bağlantı açılmazsa GitHub’da ilgili `.ipynb` dosyasını seçip **Download raw file** ile indirin. [Colab](https://colab.research.google.com/) içinde **Dosya → Not defteri yükle → Yükle** yoluyla o dosyayı seçin.
3. **Çalışma zamanı → Çalışma zamanı türünü değiştir** menüsünden varsa **T4 GPU** seçip kaydedin. V2.1 eğitimi CUDA destekli GPU gerektirir. V4’te temel modeller CPU ile de çalışır.
4. Her kod hücresinin solundaki ▶ düğmesine basın. İşlem bitince çıktıyı kontrol edip sonraki hücreye geçin. Aşağıdaki numaralar yalnızca kod hücrelerini sayar.

### 2. V2.1 ile BERTurk eğitimi

Drive’da yaklaşık 4 GB boş alan ayırın. Hazır kaydınız varsa veya BERTurk’u atlayacaksanız 3. bölüme geçin.

| Kod hücresi | Yapılacak işlem ve beklenen çıktı |
| --- | --- |
| 1 · Bağlantı | Google hesabınızı seçip Drive erişimine izin verin. Kayıt yolunu ve GPU adını kontrol edin. İlk çalıştırmada `Tamamlanan turlar []` normaldir. |
| 2 · Veri | CSV indirilir ve veri bölünür. `Veri kimliği` çıktısını kontrol edin. İndirme başarısız olursa [ana CSV’yi indirin](https://huggingface.co/datasets/ealtuncu/FACTurk/tree/main), Drive’da `MyDrive/FACTurk_v2/facturk.csv` olarak kaydedin ve bu hücreyi tekrarlayın. |
| 3 · SVM | `SVM test` çıktısını ve Drive’daki `svm.joblib` dosyasını kontrol edin. |
| 4 · BERTurk | Eğitimi başlatıp `En iyi tur` çıktısını bekleyin. Her turda `Drive kaydı tamamlandı` görünür. Eğitim en fazla 5 tur sürer. Doğrulama puanı iki tur iyileşmezse erken bitebilir. |
| 5 · Test | En iyi model test edilir. Drive’daki `FACTurk_v2` klasöründe `rapor.json` ve `grafikler.png` oluşur. |
| 6 · Tek iddia (isteğe bağlı) | `iddia` değişkeninin tırnakları arasına bir cümle yazıp çalıştırın. Yeni bir cümle için yalnızca bu hücreyi tekrarlayın. |

**V4’e geçmeden önce** Drive’da `FACTurk_v2/tur_01/tamam.json` ve aynı klasörde model dosyaları bulunduğunu kontrol edin. Eğitim sırasında bağlantı kesilirse V2.1’i aynı hesapla ilk hücreden başlatın. Tamamlanan turlar yüklenir, yarım kalan tur tekrarlanır.

### 3. V4 ile model karşılaştırması

[FACTurk_V4.ipynb’yi Colab’da açın](https://colab.research.google.com/github/semihsabur/FACTurk-Claim-Classification/blob/main/FACTurk_V4.ipynb). Yeni defterde GPU seçimini kontrol edin. V2.1’den dosya indirip V4’e yüklemeniz gerekmez.

İlk hücrede tam deney için `drive_kullan=True`, `canli_arama=False` ve `n=100` ayarlarını kullanın. `n` kanıt incelemesi için hedeflenen aday sayısıdır ve en az 100 olmalıdır.

| Kod hücresi | Yapılacak işlem ve beklenen çıktı |
| --- | --- |
| 1 · Ayarlar | Drive açıksa eğitimdeki Google hesabını seçin. Çıktıda `cuda` veya `cpu` ve `/content/V4_...` klasörünü göreceksiniz. |
| 2 · Veri | Veri kimliğini kontrol edin. V4 önce Drive’daki `FACTurk_v2/facturk.csv` dosyasını arar. Bulamazsa `/content/facturk.csv` dosyasını kullanır veya indirir. İndirme başarısız olursa sol dosya panelinden CSV’yi `/content/facturk.csv` konumuna yükleyip bu hücreyi tekrarlayın. |
| 3 · Temel modeller | Çoğunluk tahmini, Naif Bayes ve SVM aynı test kümesinde karşılaştırılır. Arşiv yolu `_temel.zip` ile biter. |
| 4 · BERTurk | V4 veri kimliği eşleşen tur kayıtlarından doğrulama makro F1 puanı en yüksek olanı yükler. `Tamamlandı` mesajını kontrol edin. Metin sonuçları `_metin.zip` arşivine yazılır. |
| 5 · Aday seçimi | Seçilen grup sayısını kontrol edin. Elle inceleme yapacaksanız `_adaylar.zip` içindeki `inceleme.csv` dosyasını alın ve aşağıdaki 4. bölümdeki adımları uygulayın. |
| 6 · Kanıt değerlendirmesi | Doldurulmuş şablon yoksa ve canlı arama kapalıysa `V3 puanı hesaplanmadı` mesajı beklenir. Metin sonuçlarını almak için devam edin. |
| 7 · İndirme | BERTurk durumunu ve tamamlanan V3 değerlendirmelerini kontrol edin. `_sonuclar.zip` otomatik indirilmezse hücrenin yazdırdığı yolu sol dosya panelinde açıp arşivi indirin. |

**BERTurk beklenmedik şekilde atlandıysa** Drive hesabını, `drive_kullan=True` ayarını ve `MyDrive/FACTurk_v2/tur_*/tamam.json` kayıtlarını kontrol edin. İki defterin ikinci hücresindeki veri kimlikleri eşleşmelidir. Eğitimde kullanılan CSV’yi ve tur klasörlerini birlikte koruyun. Ayarları düzelttikten sonra V4’ü ilk hücreden yeniden çalıştırın.

### 4. İsteğe bağlı kanıt incelemesi

Varsayılan ayarlarda V4, farklı iddia gruplarından 100 aday seçmeyi hedefler ve `inceleme.csv` şablonunu üretir. Doldurulmuş bir dosya yoksa ve canlı arama kapalıysa V3 kanıt puanı hesaplanmaz.

- **Elle inceleme** için arşivdeki `inceleme.csv` dosyasında `id` ve `iddia` değerlerini koruyun. İncelediğiniz satırlara `kanit`, `url`, `tarih` (YYYY-MM-DD) ve `etiket` (0 veya 1) girin. Dosyayı aynı oturumda `/content/inceleme.csv` konumuna yükleyip son iki kod hücresini yeniden çalıştırın.
- **Canlı arama** için ilk kod hücresinde `canli_arama=True` seçin. Bu seçenek iddia metinlerini Türkçe Vikipedi’ye gönderir. Yalnızca paylaşılabilir metinlerle kullanın ve sonuçları bağımsız kaynaklardan kontrol edin.

### 5. Sonuç arşivini kontrol edin

Oturumu kapatmadan son arşivi bilgisayarınıza kaydedin. `metrikler.csv` model puanlarını, `tahminler.csv` her iddianın tahminlerini, `hatalar.csv` en az bir metin modelinin yanlış sınıflandırdığı örnekleri içerir. BERTurk’u çalıştırdıysanız metrik tablosunda ilgili satırın bulunduğunu doğrulayın.

## Sonuçları yorumlama

Tekrarlanan metinler birleştirilir, çelişkili etiket taşıyan aynı metinler çıkarılır. Bağlantılı iddialar aynı bölümde tutulur. Yaklaşık %70 eğitim, %15 doğrulama ve %15 test oranları grup sayısına göre hesaplanır. Karışıklık matrislerinde satırlar gerçek, sütunlar tahmin edilen etiketleri gösterir. Sınıf sırası False, True şeklindedir.

V2 deneyinde aynı test kümesinin sonuçları daha önce görüldüğü için V4 karşılaştırması keşif amaçlıdır. `test_haber.py` yapay verilerle kodu sınar. Bu testten elde edilen puanlar model performansını göstermez.

## Kaynaklar
- E. Altuncu (2026), FACTurk: Insights into the Turkish Fact-Checking Ecosystem via a New Dataset, SİU 2026. https://huggingface.co/datasets/ealtuncu/FACTurk
- https://huggingface.co/dbmdz/bert-base-turkish-cased
