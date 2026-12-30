# Karabük’te sanayi kaynaklı ağır taşıt erişimi

**Mevcut yollarda güzergâh ve yakınlık analizi • CBS final projesi • Ön etüt**

[Karabük Lojistik Atlası’nı aç](https://nurdantahsin.github.io/karabuk-lojistik/). Site cihazın açık veya koyu tema ayarını izler. Rehber’in yanındaki yarım daire simgesinden “Açık tema”, “Koyu tema” veya “Cihaz ayarı” seçilebilir. Seçim, izin veriliyorsa tarayıcıda saklanır. İndirilen haritalar ve PDF baskı için açık zeminlidir.

İlk ziyarette beş adımlık rehber otomatik açılır. Rehberin sonunda PDF raporunu isteğe bağlı olarak indirebilirsiniz. Rehberi üst menüden yeniden başlatabilir, sağ ve sol oklarla ilerleyebilir veya Esc ile kapatabilirsiniz. Tarayıcı yerel depolamaya izin veriyorsa ilk ziyaret bilgisi yalnızca o tarayıcıda saklanır.

Karabük’ten Bartın yönüne giden bir ağır taşıtın, okul ve hastane çevrelerinden daha az geçmesi için ne kadar ek yol alması gerekir? Bu çalışma iki sanayi bağlantısında aynı soruyu sınar. Belediyenin ulaşım birimi, KGM ve OSB yönetimi için saha incelemesine değer kesimleri belirlemeyi amaçlar.

**Öne çıkan sonuç** — KARDEMİR çevresinden başlayan senaryoda D030 üzerinde devam eden seçenek 926 m daha uzundur. Eğitim ve sağlık alanlarının 100 m çevresindeki yol 511 m kısalırken konut yakınındaki yol 209 m, akarsu yakınındaki yol 264 m uzar. Öncelik eğitim ve sağlık tesisleriyse D030 kolunun sahada incelenmesi anlamlıdır. Konut ve akarsu ölçütleri aynı tercihi desteklemiyor.

[Harita](sonuclar/karsilastirma.png) · [OSB haritası](sonuclar/genel.png) · [Ölçüm tablosu](sonuclar/olcumler.csv) · [GeoJSON](sonuclar/rotalar.geojson) · [QGIS için GeoPackage](sonuclar/karabuk.gpkg) · [Veri envanteri](data/envanter.csv)

**Uygulama** — Depoyu indirip klasörü açın ve `index.html` dosyasına çift tıklayın. İnternet veya kurulum gerekmez. Başlangıcı seçin, bir rota satırıyla yolu vurgulayın. “Konut” sekmesinde 100 m ile 200 m sonuçlarını karşılaştırın. Harita önceden hesaplanmış sonuçları gösterir. Yeniden güzergâh seçimi Python’da yapılır.

[Analiz raporu (PDF)](sonuclar/rapor.pdf) · [QGIS projesi](sonuclar/karabuk.qgz) · [Trafik verisi](data/kgm.csv) · [Yükseklik profili](sonuclar/profil.csv) · [Yol erişimi](sonuclar/erisim.csv)

Haritada bir yola tıklayarak OSM kaydını ve geçiş bilgilerindeki eksikleri inceleyin. Katmanlar menüsü, tampon ve altlık görünürlüğünü değiştirir. “Trafik” ile yıl seçip kesim etiketlerini açın. Rota analizi bölümünde iki yolu karşılaştırın, 100 ve 200 m aralıklı yüzey profillerine geçin veya akarsu yakınındaki kesimleri vurgulayın. Kesikli kırmızı çizgi alternatif yolu, düz mavi çizgi referansı, koyu gri çizgi ortak kesimi gösterir.

![KARDEMİR bağlantısından D755 kavşağına alternatifler](sonuclar/karsilastirma.png)

## Karşılaştırma

Uzunluklar kilometredir. Son üç sütun ilgili katmanın birleşik 100 m tamponunda kalan rota uzunluğunu gösterir. Yuvarlama hesaplamadan sonra yapıldı.

| Başlangıç | Rota ve ayrılan kol | Toplam | Konut | Eğitim ve sağlık | Akarsu |
|---|---|---:|---:|---:|---:|
| KARDEMİR çevresi | K0 · 78-04 | 10,936 | 1,335 | 0,587 | 2,416 |
| KARDEMİR çevresi | K1 · D030 ve D755 | 11,863 | 1,543 | 0,076 | 2,680 |
| OSB bağlantısı | O0 · 78-04 | 23,018 | 1,335 | 0,587 | 4,207 |
| OSB bağlantısı | O1 · D030 ve D755 | 23,945 | 1,543 | 0,076 | 4,470 |

- **Mesafe.** K1 için artış %8,47, O1 için %4,02. OSB’den gelen daha uzun ortak yol aynı 926 metrelik farkın oranını küçültüyor. Uç çiftleri kendi içinde karşılaştırıldı.
- **Eğitim ve sağlık.** K0, Safranbolu Devlet Hastanesi’nin haritalanmış alanına yaklaşık 34 m yaklaşır. K1, Karabük Üniversitesi alanına yaklaşık 93 m yaklaşır. K1’de yakın uzunluk yaklaşık %87 daha azdır. Bu, ölçülmüş riskte yüzde 87 azalma anlamına gelmez. [Yakın öğeler](sonuclar/yakin_ogeler.csv) tablosunda her satır bir OSM nesnesidir. Aynı akarsu birden çok satırda olabilir.
- **Eşik duyarlılığı.** K0 ve K1’in konut yakınlığı 50 m’de 167 ve 445 m, 100 m’de 1.335 ve 1.543 m, 200 m’de 4.429 ve 4.081 m’dir. İlk iki eşikte kısa rota, 200 m’de diğer rota daha az konut yakınlığındadır. En kısa yolun her eşikte en düşük etkileşimi vereceği varsayımı desteklenmedi.
- **Bağımsızlık.** İki senaryo aynı kuzey kollarını paylaşır. Bulgular iki bağımsız saha gözlemi gibi genellenemez. OSM’de az sayıda konut poligonu çizilmiş bölgeler yapay olarak düşük değer alabilir.

## Gerçek veri ile senaryo arasındaki sınır

Geometri ve etiketler 30.12.2026 tarihli OpenStreetMap kesitinden gelir. Yolculuk ihtiyacı ve yönü birer senaryodur. OSM yol düğümleri ve KGM trafik değerleri kaynaklarından alındı. Trafik etiketleri için yol üzerinde temsili konumlar hesaplandı. Tesis kapısı veya sayım istasyonu koordinatı üretilmedi.

| Kod | OSM düğümü | Seçilme gerekçesi |
|---|---|---|
| K | [13384727150](https://www.openstreetmap.org/node/13384727150) | D755 ve kavşak bağlantısı, [KARDEMİR](https://www.openstreetmap.org/way/169163741) poligon sınırına 27,8 m |
| O | [1991200574](https://www.openstreetmap.org/node/1991200574) | [OSB](https://www.openstreetmap.org/way/188494148) iç yollarının doğudaki bağlantısı, OSM sınırına 147,7 m |
| B | [2399750261](https://www.openstreetmap.org/node/2399750261) | Safranbolu tarafında D755’in Bartın yönü ile 78-04 bağlantısının buluştuğu kavşak |

Her nokta doğrudan bir ağ düğümüdür. Poligon sınırına mesafe kapı konumunun doğruluğunu göstermez. B, Bartın il merkezi değildir. [Koordinatlar](sonuclar/noktalar.csv) WGS 84 boylam ve enlemdir. [Sorgu alanı](sonuclar/alan.geojson) 41,092–41,255° K ve 32,510–32,765° D arasında iki sanayi alanını, Safranbolu bağlantılarını ve çevredeki yolları kapsar. Sorgu sınırını aşan OSM nesnelerinin bütün geometrisi kaynakta korunur. Ağda yalnızca sınır içinde kalan kenarlar kullanılır. Sınırın dışından dolaşan yollar değerlendirilmedi.

[KARORSAN adresi](https://karorsan.org.tr/firmalar/), [OSB plan açıklama raporu](https://webdosya.csb.gov.tr/db/karabuk/duyurular/karabuk-organize--8230-65640-20220823151918.pdf#page=24) ve [KARDEMİR yayını](https://www.kardemir.com/dosyalar/sayfalar/1/04102023/2023100416533921_sayfalar_1_04102023.pdf#page=122) tesis bağlamı için kullanıldı. [KGM’nin 2019 il yolu tablosu, s. 200](https://www.kgm.gov.tr/SiteCollectionDocuments/KGMdocuments/Istatistikler/TrafikveUlasimBilgileri/19IlYollariTrafikUlasimBilgileri.pdf#page=200) 78-04 ile Safranbolu ilişkisini destekler. Güncel yol geometrisi ve yönler OSM’ye dayanır.

## CBS yöntemi

```mermaid
flowchart LR
 A[Overpass JSON] --> B[UTM 36N ve geometri kontrolü]
 B --> C[Yönlü yol ağı]
 B --> D[Tamponların sınıf içinde birleşimi]
 C --> E[Kenar ve tampon kesişimi]
 D --> E
 E --> F[Dijkstra ve benzerlik kontrolü]
 F --> G[GeoPackage ve CSV]
 F --> H[PNG ve etkileşimli harita]
```

1. **Hazırlık.** [acquire.py](src/acquire.py) tek sorgunun yanıtını sıkıştırıp saklar. [model.py](src/model.py) EPSG:4326 koordinatlarını pyproj ile WGS 84 / UTM 36N’e (EPSG:32636) dönüştürür. Kapalı alanları kontrol eder ve Shapely ile geçerli hale getirir. 2.610 yol nesnesi, 139 konut ve 14 sanayi poligonu, 46 eğitim ve sağlık nesnesi, 21 akarsu parçası, 122 demiryolu parçası ve 8 orman poligonu vardır. Bunlar idari envanter sayıları değildir.
2. **Ağ.** Kategorik ağır taşıt senaryosunda ana yollar, ikincil yollar ve bağlantı kolları adaydır. Tüm üçüncül yollar aday alınınca model OSB içinden daha kısa bir yol seçti. Ana koridorları karşılaştırmak için üçüncül yollardan yalnızca OSB’nin D755’e erişimini sağlayan üç OSM yolunu tanımladık. Bu tercih fiziksel yasak anlamı taşımaz. İzin gerektiren, özel, kapalı ve bariyerli geçişler dışlanır. Ardışık ortak düğüm kimlikleri bağlantıyı kurar. Çizgilerin kesişmesi tek başına kavşak oluşturmaz. Tek yön ve dönel kavşak yönleri korunur. Dört dönüş kısıtının da başlangıç yolu aday ağın dışındadır. Sonuç 2.658 düğüm ve 3.413 yönlü kenardır.
3. **Yakınlık.** Konut için 50/100/200 m, eğitim ve sağlık için 100/200 m, akarsu için 100 m tampon oluşturulur. Bölge içinde kalan kısımlar dahildir. Aynı sınıftaki tamponlar birleşir. Farklı sınıflar ayrı tutulur. Bir bölüm iki sınıfa da girebilir. Yüzde = 100 × kesişim uzunluğu / toplam uzunluk. Hassas kullanım sorgusu okul, anaokulu, kolej, üniversite, hastane, klinik ve hekim etiketlerini tarar. Bu kesitte 36 okul, 2 üniversite, 3 hastane ve 5 klinik nesnesi vardır. Aynı kurum birden fazla nesneyle temsil edilebilir. Konut göstergesi yalnızca `landuse=residential` alanlarını kapsar. Akarsular merkez çizgileriyle temsil edilir.
4. **Güzergâhlar.** [Dijkstra (1959)](https://www.cs.cornell.edu/courses/JavaAndDS/shortestPath/1959dijkstra.pdf) negatif olmayan kenar maliyetleriyle çalışır. Her kenar için **C = L + aK + bH + cY**. L uzunluk, K ve H konut ve hassas kullanımların 100 m tamponunda kalan uzunluk, Y ikincil veya seçili üçüncül yol uzunluğudur. Tümü metredir. Katsayılar araştırma tercihidir. Puan zaman veya para değildir.

| Model | a | b | c | K seçimi | O seçimi |
|---|---:|---:|---:|---|---|
| Mesafe | 0 | 0 | 0 | K0 | O0 |
| Yol sınıfı hariç | 1 | 2 | 0 | K0 | O0 |
| Dengeli | 1 | 2 | 1 | K1 | O1 |
| Yerleşim ve hassas kullanım | 4 | 6 | 1 | K1 | O1 |

**Yorum.** Dengeli modelde K0’ın 7,072 km ikincil yolu var. K1’de bu değer sıfır. K1’in avantajında yol sınıfı belirleyicidir. Yalnızca konut yakınlığını azalttığı ileri sürülemez. Ek kontrolde 78-04 çıkarıldığında bulunan en kısa yol da K1/O1 ile aynıdır. Ortak yönlü kenar uzunluğu / kısa rota uzunluğu en az %80 ise aynı grupta sayılır. Ayrı kolların ortak payları K için %32,8 ve O için %68,1’dir. [Model tablosu](sonuclar/modeller.csv) ve [ayarlar](config.json) hesapları açıklar.

**Yol ağının seçimi sonucu değiştiriyor.** “En kısa” ifadesi seçilen ağ ve başlangıç için geçerlidir. [Yol sınıfı deneyi](sonuclar/ag_duyarliligi.csv) aynı uçlar ve erişim kontrolleriyle, yalnızca üçüncül yol kapsamını değiştirir. Genişletilmiş ağda K0 değişmez. OSB’den en kısa yol 23,018 km’den 19,885 km’ye düşer. Bu yolun yaklaşık 613 metresi OSB poligonu içindedir. Mesafe 3.134 m kısalırken konutların 100 m tamponunda kalan kısım 1,335 km’den 4,252 km’ye çıkar (yaklaşık 2.918 m artış). Farklar yuvarlanmamış değerlerle hesaplandı. Bu ek deneydeki yol da ağır taşıtlar için doğrulanmadı. Ana karşılaştırmadaki dört rota seçili ana ağa aittir.

**Sütunların anlamı.** `ortak_pct` aynı başlangıcın en kısa yoluyla, `grup_ortak_pct` ise atanan grubun temsilcisiyle ortak yönlü kenar yüzdesidir. `birebir` grup temsilcisiyle aynı yönlü kenar kümesini belirtir. `ikincil_km` maliyetteki Y teriminin kilometre karşılığıdır ve seçili üçüncül yolları da içerir. `hgv_belirsiz_km` açık bir `hgv` etiketi olmayan kenarların toplamıdır. OSM etiketi resmî izin belgesi yerine geçmez.

**Ek deney.** Yol sınıfı maliyeti kaldırıldığında K0’ın puanı 13.444,60, K1’in puanı 13.558,38 olur. Tam ağda Dijkstra tekrar çalıştırıldığında K0 ve O0 seçildi. Yalnızca açık ağır taşıt izni etiketi olan kenarlar kullanıldığında iki başlangıç da varışa bağlanmadı. Bu sonuç kamyon yasağını kanıtlamaz. [Konut kapsamı](sonuclar/konut_kapsam.csv) ayrı kollardaki 200 m tampon içinde sırasıyla 10 ve 8 konut poligonu bulunduğunu gösterir. Bu sayılar bina sayısı değildir.

## Yüzey profili ve trafik hacmi

[Copernicus GLO-30](https://registry.opendata.aws/copernicus-dem/) 2021 sürümü, 30.12.2026 tarihinde edinildi. [N41 E032 karosu](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N41_00_E032_00_DEM/Copernicus_DSM_COG_10_N41_00_E032_00_DEM.tif) 30 m UTM ızgarasına çift doğrusal enterpolasyonla taşındı. Kırpılmış raster depodadır. Yeniden oluşturmak için indirdiğiniz karoyu kullanarak `python src/terrain.py KARO.tif` çalıştırın. Yükseklik 100 ve 200 m aralıklarla örneklendi. Eğim, yükseklik farkının yatay mesafeye oranının 100 ile çarpımıdır. Köprü ve tünelle kesişen aralıklar, yarım adımdan kısa son parçalar ve eksik örnekler eğim ortalamasına girmez. GLO-30 binaları ve ağaçları içerir. Ölçülen yüzey eğimi geometri seçimine katılmaz. [Özet](sonuclar/egim.csv) geçerli uzunluk ve pozitif yükseklik farklarının toplamını da verir.

**GLO-30 kaynak bildirimi** — produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

[KGM 2023 devlet yolları](https://www.kgm.gov.tr/SiteCollectionDocuments/KGMdocuments/Istatistikler/TrafikveUlasimBilgileri/23TrafikUlasimBilgileri.pdf#page=181), [2023 il yolları](https://www.kgm.gov.tr/SiteCollectionDocuments/KGMdocuments/Istatistikler/TrafikveUlasimBilgileri/23IlYollariTrafikUlasimBilgileri.pdf#page=201) ve [2025 devlet yolları](https://www.kgm.gov.tr/SiteCollectionDocuments/KGMdocuments/Istatistikler/TrafikveUlasimBilgileri/25TrafikUlasimBilgileri.pdf#page=181) tablolarından yedi satır elle aktarıldı. Sayfa, dilim, yöntem ve araç sınıfları CSV’de bulunur. OTSS1 ve tahmin ayrımı korundu. 2025 için 78-04 doğrulanamadı. Sayım noktalarını gösteren koordinatlar olmadığı için yıl etiketleri ilgili OSM yolunun ortasına yerleştirildi. Bu bağlantı yaklaşık olup sayım istasyonu veya kesin kesim sınırı belirtmez. Örneğin 78-04 için KGM dilimi 4 km’dir. OSM’de aynı yol kodunu taşıyan çizgiler farklı uzunluktadır. Hacim, bütün rota boyunca sabit kabul edilemez. Ardışık kesimler toplanmadı. Yol hacimleri rota maliyetine eklenmedi.

## Su kaynakları için kullanım

Araç Çayı ve Bulak Deresi çevresinde, yağış sonrası yüzey akışı veya olası bir yük döküntüsü için saha kontrolü planlanabilir. QGIS’te `yakin_kesimler` katmanını `"tur" = 'su100' AND "rota" = 'K1'` ile süzün. Seçili 2,680 km, isimsiz kollar dahil tüm haritalanmış akarsu tamponlarının toplamıdır. Belediye ve DSİ bu kesimleri köprü, menfez, drenaj çıkışı ve su numunesi noktalarıyla çakıştırabilir. Yağış öncesi ve sonrası ölçümlerle izleme önceliği güncellenebilir. Drenaj, su kalitesi ve kaza verisi bu sürümde yoktur. Yakınlık tek başına kirlilik kanıtı sağlamaz.

[Saha listesi](sonuclar/su_inceleme.csv) aynı rotadaki bir kesimi bir kez gösterir. Birden çok akarsu örtüşüyorsa isimler birlikte verilir. Örneğin K1 üzerinde 5.635–5.836 m arası Bulak Deresi’ne yakındır.

## Veri yapısı ve tekrar üretim

`sonuclar/karabuk.qgz` ile `sonuclar/karabuk.gpkg` aynı dizinde kalmalıdır. Arşivdeki göreli yollar ve katman filtreleri programla kontrol edildi. QGIS masaüstünde görünüm doğrulaması bekliyor. İki baskı haritası Matplotlib ile üretilmiştir. 16 veri katmanından `ortak` ortak yolu, `trafik_etiket` temsili konumları, `su_inceleme` suya yakın kesimleri tutar.

GeoPackage bir SQLite dosyasıdır. QGIS’te `sonuclar/karabuk.gpkg` dosyasını açıp önce konut, sanayi, su ve yolları, üstlerine rotaları, yakın kesimleri ve uçları ekleyin. Bir güzergâhı izlemek için `rota` alanına göre süzün. Aşağıdaki ilişkiler mantıksaldır. CSV dosyaları dışarıdadır.

```text
yollar(osm_id, ref, sinif, yon, aday, hgv)  1 ── N  ag(u, v, osm_id, m)
ag(u, v)  1 ── N  rota_kenarlari.csv(rota, sira, u, v, osm_id)
rotalar(rota, senaryo, km)  1 ── N  rota_kenarlari.csv
rotalar(rota)  1 ── N  yakin_kesimler(rota, tur, metre)
uclar(kod, node_id) → başlangıç = senaryo, varış = B
konut + hassas_nokta + hassas_alan + su → mekânsal kesişim
```

Windows, Python 3.14.3 ve yerel tarayıcıda denendi. Kurulumdan sonra kaynak önbelleğiyle çevrimdışı çalışır. Özel sunucu veya GPU gerekmez. Aşağıdaki komutları proje klasöründe PowerShell ile yürütün. Yeniden üretmeden önce açık GeoPackage dosyasını kapatın.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/build.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

[build.py](src/build.py) veritabanını, CSV ve GeoJSON dosyalarını ve tarayıcı için sadeleştirilmiş `veri.js` dosyasını üretir. [maps.py](src/maps.py) iki baskı haritasını çizer. Ölçümler sadeleştirmeden önce yapılır. Ek testler KGM satırlarını, yüzey örneklerini, erişim durumunu, akarsu uzunluklarını ve QGIS katman bağlantılarını denetler. Rapor ve arayüz metinleri bu veri kesitine özgüdür. Veri veya ayarlar değişirse yorumlar gözden geçirilmelidir. İndirilen ham veri korunur. Önbellek yoksa üç denemeye kadar yeni sorgu yapılır. Güncel bir kesitte düğüm kimlikleri, dönüşler ve sonuçlar değişebilir. Testler ve arayüz bu kesitteki iki rota grubuna göre hazırlanmıştır.

**Kontrol.** On iki otomatik test yoldaki yön ve sürekliliği, tampon oranlarını, rota seçimini, SQLite bütünlüğünü, GeoJSON üzerindeki elipsoidal mesafeyi ve kesişimlerin toplamını denetler. Elipsoidal ve UTM uzunlukları arasındaki bağıl fark %0,1’in altında olmalıdır. Kod ayrıca kenar bazındaki toplam ile bütün rota kesişimini karşılaştırır. Shapely tamponlarında çeyrek daire başına 24 çizgi parçası kullanıldı. Aynı rotalarda 128 parçayla yinelenen kontrolde her tampon için toplam uzunluk farkı 2 metreden azdır. Bu test yalnızca hesaplamanın geometrik yaklaşımını sınar. OSM ve arazi doğruluğu için 2 m garanti vermez.

**Kaynak kontrolü · 30.12.2026.** Overpass sorgusu yinelendi. Tür ve kimlikle eşleştirilen 3.084 nesnenin tüm alanları arşivle aynıydı. KGM’nin üç PDF’indeki yedi satır sayfa, kod, dilim, yöntem ve araç sınıflarına göre kontrol edildi. İki 2023 satırı (030-01 / 2 ve 755-03 / 1) KGM tahminidir. Yeniden indirilen GLO-30 karosundan aynı işlemle üretilen kırpımın ızgarası ve piksel değerleri depodakiyle eşleşti. Bu kontroller sahadaki güncel durumu doğrulamaz.

**Sınırlar.** Aday yollarda `hgv`, ağırlık ve boyut bilgisi eksik. Bilinmeyen erişim mesafesi tüm rotayı kapsıyor. Tesis girişleri, sevkiyat ve sürüş izleri, köprü taşıma kapasitesi, eğim, şerit ve dönüş uygunluğu sahada doğrulanmalı. Önerilen eşikler yasal sınır değildir. Yeni yol, parsel, çevre etkisi, süre ve maliyet hesabı kapsam dışındadır. Uygulama sürüş talimatı vermez.

**Veri lisansı** — © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Kaynak kesiti ve türetilmiş coğrafi veri tabanları [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) kapsamındadır. KGM tablolarından seçilmiş sayısal kayıtlar kaynaklarıyla belirtilmiştir. GLO-30 için yukarıdaki ayrı bildirim geçerlidir.
