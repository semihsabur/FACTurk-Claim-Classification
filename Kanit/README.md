# Kanıt V3

Yerel kullanım için Baslat.cmd dosyasını açın. Tarayıcı açılmazsa terminaldeki adresi kullanın. Pencere kapandığında sunucu durur. Başka bir bilgisayarda Python 3.10+ ile python uygulama.py çalıştırılabilir. Ek paket yoktur.

Colab için Kanit_V3.ipynb yükleyin. T4 seçin. Hücreleri sırayla çalıştırın. Drive izni verirseniz FACTurk_v2/tur_XX/tamam.json dosyalarından en yüksek doğrulama makro F1 puanlı kayıt seçilir. Eğitim yapılmaz. İlk indirme için birkaç GB internet gerekir. Üretim hücresini atlayabilirsiniz. Yeni iddia için yalnız son hücreyi çalıştırın. arama=True Türkçe Vikipedi'ye metni gönderir. Bu seçenek varsayılan olarak kapalıdır. Güncel haber veya hassas iddialar için bağımsız kaynakları ayrıca kontrol edin.

## Yöntem ve sınırlar

Her iki sürümde Türkiye'nin il sayısı, başkenti, dili ve milli marşı için dört elle yazılmış bilgi özeti bulunur. Desteklenen doğrudan kalıplar kurallarla karşılaştırılır. Bu demo örnekleri model başarısı ölçümüne dahil edilmemelidir. Vikipedi aramasında en fazla dört sayfanın girişinden kelime kökü benzerliği yerine sözcüklerin ilk beş karakterine dayalı örtüşmeyle en fazla beş cümle seçilir. Yerel uygulama bu cümleleri inceleme için sunar.

Colab'da mDeBERTa, doğrudan eşleşme bulunmayan iddiaları kanıtlarla karşılaştırır. 0,90 deneysel eşiğini geçen destek veya çelişki sinyalleri arasında uyuşmazlık varsa karar verilmez. Eşik kalibre edilmedi. Skorlar gerçeklik olasılığı değildir. Sayısal iddialarda aynı sayı kanıtta bulunmuyorsa çıkarım atlanır. Vikipedi tek başına güvenilir bir doğrulama otoritesi değildir. Alakasız kanıtlar ve yanlış model kararları mümkündür. Qwen açıklaması kaynak metinleriyle kontrol edilmelidir. BERTurk V2 sadece karşılaştırma amaçlıdır.

Deney için eğitim dışında kalan iddialara bağımsız kanıt ve tarih ekleyin. Doğrulama raporunun sonucunu arama girdisi yapmayın. Kanıt bulma oranını, karar verilen iddialardaki başarımı ve kararsız kalma oranını ayrı raporlayın. V3 için henüz ölçülmüş başarı puanı yoktur.

## Kaynaklar
- https://www.icisleri.gov.tr/valilikler
- https://cdn.tbmm.gov.tr/TbmmWeb/Anayasa/anayasa_2018.pdf (Madde 3)
- https://tr.wikipedia.org/ (çevrimiçi alıntıların sayfalarına çıktıdan ulaşılır, CC BY-SA)
- https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-mnli-xnli
- https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct
- https://huggingface.co/datasets/ealtuncu/FACTurk
