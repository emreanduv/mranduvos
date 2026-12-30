# Bilig ince ayarı (Faz 4)

Amaç modele yeni bilgi öğretmek değil. Bilgi her soruda yönergeden gelir (`bilgi.json` + Uygulama Merkezi kataloğu),
bu yüzden bilgi bankası değişince yeniden eğitim gerekmez. İnce ayar modele yönergedeki bilgiyi **kısa, Türkçe,
kaynaklı ve uydurmadan** kullanmayı, bilgi bankasında olmayan güncel ya da kişisel soruda da "bilemem" demeyi öğretir.

| Dosya | İş |
|---|---|
| `sorular.json` | Elle yazılmış sorular: her bilgi bankası konusuna Türkçe ve İngilizce eğitim soruları + bir ayrılmış sınav sorusu (`olmali`: cevapta geçmesi gerekenler) ve "bilmiyorum" örnekleri |
| `veri.py` | `egitim.jsonl` (ürünün gerçek sistem yönergesiyle sohbet biçimi) ve `sinav.jsonl` üretir; bilgi bankasında sorusu olmayan konu ya da eğitime sızan sınav sorusu varsa durur |
| `bulma.py` | Bilgi bankası bulma ölçümü: her soru doğru konuyu buluyor mu (Denetim'de, eşik ilk 3'te %93, ilk sırada %80) |
| `sinav.py` | Ayrılmış sınavı gerçek motor ve modelle ürünün yolundan sorar (Bilig iş akışında taban ölçümü) |
| `egit.py` | LoRA (r=16, 2 tur, yalnız cevap kayba girer), birleştirme, GGUF'a dönüştürme |

## Eğitim (ekran kartı ister)

GitHub koşucularında ekran kartı yok. Kaggle (ücretsiz T4/P100), Colab ya da NVIDIA kartlı bir bilgisayarda:

```bash
pip install torch transformers datasets peft trl accelerate
git clone --depth 1 --branch b13816 https://github.com/ggml-org/llama.cpp
python3 bilig/egitim/veri.py veri/
python3 bilig/egitim/egit.py --veri veri/egitim.jsonl --cikti cikti/ --revizyon <bilig.json'daki guclu.surum>
llama.cpp/build/bin/llama-quantize cikti/bilig-ince.f16.gguf cikti/bilig-ince-Q4_K_M.gguf Q4_K_M
python3 bilig/egitim/sinav.py <motor> cikti/bilig-ince-Q4_K_M.gguf veri/sinav.jsonl --json yeni.json
```

## Yayına alma kuralı

İnce ayarlı model ancak sınavda eski modelden iyi ya da eşitse ve `duman.py` geçiyorsa "bilig" Release'ine girer.
Ağırlık depoya konmaz; yayın yine `bilig.yml` ile imzalı olur, `bilgi.json`'a eğitimin kaynağı (temel model ve
commit'i, veri commit'i) yazılır. Temel modelin lisansı (cisimcik-4b, Apache 2.0) türetilmiş modelde de geçerlidir.

## Yeni bilgi bankası konusu

`bilgi.json`'a bir konu eklenince `sorular.json`'a da soruları yazılır; yoksa `veri.py` ve Denetim kırmızı olur.
Bulma ölçümü düşerse önce anahtar kelimeler zenginleştirilir (çok kelimeli anahtar, sorudaki kelimelerin hepsi
geçince eşleşir: "eski haline").
