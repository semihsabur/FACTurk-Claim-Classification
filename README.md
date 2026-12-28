# FACTurk Claim Classification

Türkçe bir iddianın metninden, doğrulama kuruluşlarının verdiği etiketi tahmin eden Python projesi. [FACTurk](https://huggingface.co/datasets/ealtuncu/FACTurk) veri kümesindeki `claim` alanını kullanarak `normalised_rating` etiketini (False veya True) tahmin eder.

**Kapsam:** Model yalnızca iddia metnini görür. Tahmin, iddianın doğruluğunu kanıtlamaz. Veri kümesi doğrulama kuruluşlarının incelemeyi seçtiği iddialarla sınırlıdır.

## Hızlı başlangıç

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

## Colab ile model karşılaştırması

[Colab](https://colab.research.google.com/) üzerinden FACTurk.ipynb yükle. GPU seçip hücreleri sırayla çalıştır. Otomatik indirme çalışmazsa facturk.csv dosyasını Colab çalışma klasörüne yükleyip ilk hücreyi yeniden çalıştır. GPU erişimi yoksa ilk iki hücre CPU ile çalışır. Sonuçları saklamak için çıktılı defteri indir. en_iyi klasöründeki BERTurk dosyaları geçici çalışma alanında kalır, oturum kapanmadan kopyala.

Tekrarlanan metinler birleştirilir ve çelişkili etiketli aynı metinler çıkarılır. claim_id_lowconf ile bağlı gruplar yaklaşık %70 eğitim, %15 doğrulama ve %15 test olarak ayrılır. Oranlar grup sayısı içindir. Sınıf sayılarını ilk hücreden raporla. Matrislerde satırlar gerçek, sütunlar tahmin edilen etikettir. Sıra False, True şeklindedir. SVM için C, BERTurk için eğitim turu doğrulama makro F1 ile belirlenir. Test sonucuna bakıp ayar değiştirme. SVM dosyasını tekrar kullanırken ilk hücredeki clean fonksiyonunun tanımlı olması gerekir.

test_haber.py yalnızca yapay kayıtlarla kod kontrolü yapar. Çıktısı makalede kullanılamaz.

## Kaynaklar
- E. Altuncu (2026), FACTurk: Insights into the Turkish Fact-Checking Ecosystem via a New Dataset, SİU 2026. https://huggingface.co/datasets/ealtuncu/FACTurk
- https://huggingface.co/dbmdz/bert-base-turkish-cased
