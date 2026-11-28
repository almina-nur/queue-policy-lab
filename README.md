# Queue Policy Lab

[English README](README.en.md)

Son teslim süresi olan işler aynı CPU kuyruğunu paylaştığında, daha az süre ihlali için ne kadar gecikme göze alınabilir? Queue Policy Lab, FIFO, en yakın son teslim zamanı (EDF) ve tablosal Q-öğrenme politikalarını tek bir simüle edilmiş işleyicide aynı işlerle karşılaştırır. Referans deneyde Q-öğrenme her iki senaryoda da kaçırma oranını düşürdü ve p95 tamamlanma süresini artırdı.

## Hızlı başlangıç

Python 3.10 veya üzeri ve Git gerekir. Python standart kütüphanesi yeterlidir.

```sh
git clone https://github.com/almina-nur/queue-policy-lab.git
cd queue-policy-lab
python -m unittest -v
python queue_lab.py
```

Simülatör sonuçları JSON olarak yazar. Varsayılan deneyi bir dosyaya kaydetmek için şu komutu kullan. `--episodes` eğitim iş yükü sayısını belirler ve 1 ile 100000 arasında değer kabul eder.

```sh
python queue_lab.py --episodes 180 > benchmark.local.json
```

## Mimari ve veri akışı

```mermaid
flowchart LR
    A["Düzenli sentetik eğitim iş yükleri"] --> B["Simülatör ve Q-öğrenme"] --> C["Sabit Q tablosu"]
    D["Ayrı değerlendirme iş yükleri"] --> E["Tek işleyici, iki sınıf kuyruğu"]
    C --> E
    F["FIFO ve EDF"] --> E
    E --> G["Tamamlanma kayıtları"] --> H["JSON metrikleri"]
```

Her işin geliş zamanı, işlem süresi, son teslim zamanı ve sınıfı vardır. Simülatör iki sınıf için ayrı FIFO kuyrukları tutar. Tek işleyici, başladığı işi tamamladıktan sonra yeni bir seçim yapar. Her politika yalnızca dolu kuyrukların başındaki işleri seçebilir.

| Politika | Seçim |
| --- | --- |
| FIFO | Kuyruk başları arasında en erken gelen işi seçer. |
| EDF | Kuyruk başları arasında mutlak son teslim zamanı en erken olan işi seçer. |
| Q-öğrenme | Her kuyruğun 4 ile sınırlandırılmış uzunluğunu ve baştaki işin 3 adımlık aralıklara ayrılan zaman payını kullanır. Zaman payı, son teslim zamanından mevcut zamanı ve işlem süresini çıkararak hesaplanır. Q değerleri eşitse EDF önceliğini kullanır. |

Ödül `-0.10 × tamamlanma_süresi - 6 × kaçırma_göstergesi` olarak hesaplanır. Gelecekteki ödüllerin iskonto katsayısı `0.97 ** işlem_süresi` olur. Değerlendirmede keşif kapalıdır ve Q tablosu sabit kalır.

## Deney tasarımı

- **Eğitim.** Varsayılan 180 iş yükü düzenli geliş örüntüsüyle ve 0–179 rastgelelik tohumlarıyla üretilir. Ajanın rastgelelik tohumu 7’dir.
- **Değerlendirme.** Her senaryoda eğitimden ayrı 100000–100019 tohumları kullanılır. Bir senaryo ve tohum için üretilen işler üç politikaya da aynen verilir. 640 simülasyon adımından sonra yeni iş gelişi durur ve simülasyon kuyruklar boşalana kadar sürer.
- **Senaryolar.** Düzenli senaryoda her adımda iş gelme olasılığı %35’tir. Kümeli senaryoda her 80 adımın ilk 24’ünde olasılık %68, kalan adımlarda yaklaşık %20,86’dır. İki senaryonun beklenen toplam iş sayısı aynıdır.
- **Metrikler.** Tamamlanma süresi, işin gelişinden bitişine kadar geçen adımdır. Son teslim zamanından sonra biten işler kaçırılmış sayılır. p95 ve oranlar, her senaryodaki 20 iş yükünün tamamlanma kayıtları birleştirilerek hesaplanır.

## Referans sonuçlar

| İş gelişi | Politika | Kaçırma oranı | Ortalama süre (adım) | p95 (adım) | Sınıf 0 kaçırma | Sınıf 1 kaçırma |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Düzenli | FIFO | %53,63 | 18,03 | 43 | %65,17 | %29,21 |
| Düzenli | EDF | %42,54 | 15,67 | 43 | %40,07 | %47,75 |
| Düzenli | Q-öğrenme | %28,54 | 16,97 | 60 | %29,88 | %25,70 |
| Kümeli | FIFO | %69,15 | 24,40 | 54 | %81,30 | %44,15 |
| Kümeli | EDF | %59,69 | 21,14 | 54 | %54,81 | %69,74 |
| Kümeli | Q-öğrenme | %45,35 | 25,94 | 77 | %54,54 | %26,41 |

Her politika düzenli senaryoda 4.436, kümeli senaryoda 4.448 işi tamamladı. Tam sonuçlar [benchmark.json](benchmark.json) dosyasında yer alır.

**Kümeli iş yükünde** Q-öğrenme, EDF’ye göre toplam kaçırma oranını 14,34 yüzde puan düşürdü. Sınıf 0 oranı yaklaşık aynı kalırken sınıf 1 oranı %69,74’ten %26,41’e indi. Aynı karşılaştırmada p95, 54 adımdan 77 adıma çıktı. Politika seçimi, son teslim süresini tutturmaya ve uzun beklemeleri sınırlamaya verilen ağırlığa bağlıdır.

## Depo yapısı ve testler

| Dosya | İçerik |
| --- | --- |
| [queue_lab.py](queue_lab.py) | İş yükü üretimi, simülatör, politikalar, eğitim ve deney komutu |
| [test_queue_lab.py](test_queue_lab.py) | Kesintisiz işleme ve kuyrukların boşalması, FIFO ile EDF’nin farklı kararları ve değerlendirmede Q tablosunun sabit kalması |
| [benchmark.json](benchmark.json) | Varsayılan deneyin referans çıktısı |

## Sınırlamalar ve yol haritası

Deney sentetik işler, tek işleyici, iki iş sınıfı ve tek eğitim tohumu kullanır. Süreler simülasyon adımı cinsindendir. İşletim sistemi zamanlaması ve donanım gecikmesi için ayrı ölçümler gerekir.

- Birden çok eğitim tohumu kullanıp sonuçların koşular arasındaki değişimini raporlamak.
- Gecikme ve kaçırma cezalarını ayrı ayrı değiştirip sınıf bazındaki sonuçları karşılaştırmak.
- Farklı iş geliş örüntüleri ve yük yoğunluklarında değerlendirme yapmak.

## Lisans

Bu proje [MIT Lisansı](LICENSE) ile yayımlanır.
