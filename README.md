# Queue Policy Lab

[Türkçe](README.md) · [English](README.en.md)

Bu proje, CPU iş zamanlama politikalarını karşılaştırmak için tekrarlanabilir bir simülasyon sunar. FIFO, en yakın son teslim zamanına öncelik veren EDF ve tablosal Q-öğrenme politikası aynı iş yükleri üzerinde değerlendirilir.

## Yerelde çalıştırma

Python 3.10 veya üzeri gerekir. Proje yalnızca Python standart kütüphanesini kullanır.

```sh
python -m unittest -v
python queue_lab.py
```

Varsayılan karşılaştırmada Q-öğrenme politikası 180 simüle edilmiş iş yüküyle eğitilir. Eğitim tamamlandıktan sonra politika sabitlenir ve her senaryoda eğitimden ayrı tutulan 20 rastgelelik tohumu ile değerlendirilir. İşler iki sınıfa ayrılır. Simülasyondaki tek işleyici, başladığı işi kesintiye uğratmadan tamamlar. Tüm politikalar bir sonraki işi sınıf kuyruklarının başındaki işler arasından seçer. EDF, mutlak son teslim zamanlarını kullanır. Q-öğrenme ajanı, üst sınır uygulanmış kuyruk uzunluklarını ve aralıklara ayrılmış zaman payını gözlemler. Gecikme ve kaçırılan son teslim süreleri ödül fonksiyonunda cezalandırılır.

Her iki senaryoda da 640 simülasyon adımı boyunca beklenen iş gelişi sayısı aynıdır. Kümeli geliş senaryosunda işler, 80 adımlık her döngünün başında yoğunlaşır. Her tohum için bütün politikalar üretilen aynı işleri alır ve yeni iş gelişi sona erdiğinde kuyrukta kalan işleri tamamlar.

## Referans sonuçlar

| İş gelişi | Politika | Son teslim süresini kaçırma oranı | Tamamlanma süresi p95 (adım) |
| --- | --- | ---: | ---: |
| Düzenli | FIFO | %53,63 | 43 |
| Düzenli | EDF | %42,54 | 43 |
| Düzenli | Q-öğrenme | %28,54 | 60 |
| Kümeli | FIFO | %69,15 | 54 |
| Kümeli | EDF | %59,69 | 54 |
| Kümeli | Q-öğrenme | %45,35 | 77 |

Tamamlanma süresi, işin gelişinden tamamlanmasına kadar geçen süreyi ifade eder. Sonuçlar, eğitimden ayrı tutulan iş yükleri birleştirilerek hesaplanmıştır. Sınıf bazındaki kaçırma oranları dahil tüm sonuçlar [benchmark.json](benchmark.json) dosyasında yer alır.

Q-öğrenme her iki senaryoda da son teslim süresini kaçırma oranını düşürürken p95 tamamlanma süresini artırdı. Karşılaştırma sentetik işler, iki iş geliş örüntüsü ve Q-öğrenme için tek bir eğitim tohumu kullanır. Ölçüm birimi simülasyon adımıdır. Bulgular, deneydeki iş yüklerini ve ödül fonksiyonunu yansıtır.
