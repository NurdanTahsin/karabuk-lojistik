"""Analiz çıktılarını kaynakçalı ve yazdırılabilir PDF olarak düzenle."""
import csv
from pathlib import Path
import matplotlib
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from acquire import ROOT
from terrain import CREDIT

OUT=ROOT/'sonuclar'
blue='#1749B1'
red='#C3263D'
ink='#172942'
muted='#43526A'
pale='#EEF4FF'
def fmt(v,n=2):
    return f'{float(v):,.{n}f}'.translate(str.maketrans(',.','.,'))

def read(name):
    with (OUT/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))

def report():
    for label,style in [('R',''),('B','-Bold')]:
        font=Path(matplotlib.get_data_path())/'fonts'/'ttf'/('DejaVuSans'+style+'.ttf')
        pdfmetrics.registerFont(TTFont(label,str(font)))
    c=canvas.Canvas(str(OUT/'rapor.pdf'),pagesize=(596,842))
    c.setTitle('Karabük | Sanayi bağlantılarında ağır taşıt erişimi')
    c.setAuthor('Karabük CBS çalışması')
    def txt(x,y,s,size=10,b=False,color=ink,align='left'):
        c.setFont('B' if b else 'R',size);c.setFillColor(HexColor(color))
        getattr(c,{'left':'drawString','right':'drawRightString','center':'drawCentredString'}[align])(x,842-y,s)
    def rect(x,y,w,h,col):
        c.setFillColor(HexColor(col));c.rect(x,842-y-h,w,h,fill=1,stroke=0)
    def para(y,s,size=10.1,x=40,width=516):
        lines=simpleSplit(s,'R',size,width)
        for i,t in enumerate(lines):txt(x,y+i*size*1.46,t,size)
        return y+len(lines)*size*1.46
    def page(n,title,area):
        rect(0,0,492,6,blue);rect(492,0,104,6,red)
        txt(40,37,'KARABÜK    /    LOJİSTİK ATLASI',9,True,blue)
        txt(556,37,area.upper(),9,True,muted,'right')
        txt(40,79,title,21,True)
        rect(40,796,516,1,'#D6E1ED')
        txt(40,816,'Ön etüt    /    CBS    •    30.12.2026    /    © OpenStreetMap contributors · ODbL 1.0',8,False,muted)
        txt(556,816,str(n)+'   /   4',9,True,blue,'right')
    def grid(y,rows,widths,h=25):
        for i,row in enumerate(rows):
            x=40
            rect(x,y,sum(widths),h,ink if i==0 else (pale if i%2 else '#F5F7FA'))
            for j,(cell,width) in enumerate(zip(row,widths)):
                font='B' if not i or not j else 'R'
                size=min(9.2,(width-13)*10/pdfmetrics.stringWidth(cell,font,10))
                txt(x+6,y+h/2+3,cell,size,font=='B','#FFFFFF' if i==0 else ink)
                x+=width
            y+=h
    rows=read('olcumler')
    k,a,o,b=rows
    base,expanded=[r for r in read('ag_duyarliligi') if r['senaryo']=='O']
    def delta(field):
        v=1000*float(a[field+'_fark'])
        return ('+' if v>=0 else '−')+fmt(abs(v),0)+' m'
    page(1,'Sanayi bağlantılarında ağır taşıt erişimi','01    /    Karar özeti')
    para(111,'KARDEMİR çevresinden veya Karabük OSB bağlantısından Bartın yönündeki D755 kavşağına giderken okul ve hastane çevrelerinden daha az geçen bir yol seçilebilir mi?')
    for j,(value,label) in enumerate([(delta('km'),'Ek mesafe'),(delta('hassas100_km'),'Eğitim ve sağlık'),(delta('su100_km'),'Akarsu yakınlığı')]):
        x=40+j*175
        rect(x,151,166,67,pale);txt(x+11,181,value,18,True,blue if j==1 else ink);txt(x+11,202,label,9.4,False,muted)
    txt(40,246,'Aynı varışa giden dört güzergâh',13,True,blue)
    grid(261,[['Rota','Toplam km','Konut km','Eğitim / sağlık km','Akarsu km']]+[
        [r['rota']+(' · 78-04' if r['rota'][1]=='0' else ' · D030')]+[fmt(r[t],3) for t in ('km','konut100_km','hassas100_km','su100_km')] for r in rows],[103,94,87,139,93])
    para(407,'0 seçili ağın en kısa yolu, 1 dengeli modelin seçimidir. Son üç sütun birleşik 100 m tamponlarında kalan uzunluğu verir. Farklar yuvarlamadan önce hesaplandı. Aynı kuzey kollarını paylaşan iki senaryo bağımsız gözlem sayılmaz.',9.6)
    txt(40,476,'Hangi karara yardımcı olabilir?',13,True,blue)
    para(501,'K1, K0’a göre %8,47 daha uzundur. Eğitim ve sağlık alanlarına yakın uzunluk yaklaşık %87 azalırken konut yakınlığı 209 m artar. Belediye ve OSB yönetimi, D030 kolundaki erişim ve dönüş koşullarını inceleyebilir. Bu bulgular kaza, gürültü veya kirlilikte azalma ölçmez.')
    txt(40,596,'Başlangıç ve varış nasıl seçildi?',13,True,blue)
    para(620,'K, KARDEMİR poligonunun sınırına 28 m, O ise OSB sınırına 148 m uzaklıkta birer yol düğümüdür. B, Safranbolu yakınındaki D755 kavşağıdır. Yolculuklar senaryodur. Tesis kapıları veya gerçekleşmiş sevkiyatlar doğrulanmadı.')
    rect(40,694,516,76,pale)
    txt(53,717,'Kamyon izni tüm rotalarda belirsiz',11,True,red)
    para(738,'Açık kamyon izni etiketi şart koşulduğunda iki başlangıç için de bağlantı kurulamadı. Eksik veri, geçiş yasağı anlamına gelmez. Sonuç sürüş talimatı vermez.',9.3,53,485)
    c.showPage()
    page(2,'Güzergâh seçimini ne değiştiriyor?','02    /    Yöntem ve duyarlılık')
    para(107,'Overpass verisi WGS 84 koordinatlarından UTM 36N’e (EPSG:32636) dönüştürüldü. Ana ve ikincil yollar ile OSB’nin üç bağlantı yolu seçildi. Tek yön ve erişim kontrolleri sonrasında 2.658 düğüm ve 3.413 yönlü kenar kaldı. Dört dönüş kısıtı aday ağın dışında başlıyor.')
    txt(40,186,'Kenar maliyeti     C = L + aK + bH + cY',13,True,blue)
    para(210,'L yol uzunluğu, K ve H konut ve hassas alanların 100 m çevresinde kalan uzunluklar, Y ikincil ve seçili üçüncül yol uzunluğudur. Dijkstra toplam maliyeti en aza indirir. Katsayılar senaryo tercihidir. Maliyet puanı süre veya para değildir.')
    grid(273,[['Öncelik','a / b / c','K0 puanı','K1 puanı','Seçim']]+[
        [name,co,fmt(k[key+'_maliyet'],0),fmt(a[key+'_maliyet'],0),choice]
        for name,co,key,choice in [('Mesafe','0 / 0 / 0','Mesafe','K0, O0'),('Yol sınıfı hariç','1 / 2 / 0','Sınıfsız','K0, O0'),('Dengeli','1 / 2 / 1','Dengeli','K1, O1'),('Yerleşim ve hassas alan','4 / 6 / 1','Yerleşim','K1, O1')]],[163,83,91,90,89])
    para(421,'Yol sınıfı hesaba katılmadığında K0 yaklaşık 114 puan öndedir. K0’daki 7,072 km ikincil yol dengeli senaryoda ek maliyet getirince seçim K1’e döner. Her ağırlık seti tüm ağda tekrar çözüldü. 78-04 çıkarıldığında da K1 ve O1 bulundu.')
    txt(40,501,'Konut yakınlığı eşik seçimine duyarlı',13,True,blue)
    for j,rad in enumerate([50,100,200]):
        y=533+j*45;txt(40,y+8,str(rad)+' m',10,True)
        for i,r in enumerate((k,a)):
            v=float(r['konut'+str(rad)+'_km'])
            rect(111,y+i*15-7,v*76,8,[blue,red][i])
            txt(121+v*76,y+i*15,r['rota']+'  '+fmt(v*1000,0)+' m',8.3,True,[blue,red][i])
    para(680,'100 m’de konut tamponunda kalan yol K0’da 209 m, 200 m’de K1’de 347 m daha kısadır. Bu ölçü konutların sayısını vermez. Eksik poligonlar sonucu etkileyebilir.')
    txt(40,733,'Üçüncül yolların tümü aday olursa',11,True,blue)
    extra=float(expanded['konut100_m'])-float(base['konut100_m'])
    para(752,'OSB’den en kısa yol '+fmt(float(base['uzunluk_m'])/1000,3)+' km’den '+fmt(float(expanded['uzunluk_m'])/1000,3)+' km’ye düşer. Konutların 100 m çevresindeki bölüm yaklaşık '+fmt(extra,0)+' m uzar. KARDEMİR için en kısa yol değişmez. Ek yolların kamyonlara uygunluğu bilinmiyor.',9.4)
    c.showPage()
    page(3,'Yüzey yüksekliği ve akarsu yakınlığı','03    /    Doğal kaynaklar')
    samples=read('profil');stats=read('egim')
    txt(40,112,'KARDEMİR çevresinden D755’e  •  100 m örnek aralığı',11,True,blue)
    for z in range(250,551,50):
        y=316-(z-250)*.56
        rect(80,y,450,.6,'#D7DFEA');txt(72,y+3,str(z),8,False,muted,'right')
    txt(46,136,'m',8)
    for d in range(0,13,2):txt(80+d*37.5,333,str(d),8,False,muted,'center')
    txt(544,333,'km',8)
    for j in (0,1):
        c.setStrokeColor(HexColor([blue,red][j]));c.setLineWidth(2);c.setDash([5,3] if j else [])
        last=None
        for r in samples:
            if r['adim']!='100' or r['rota']!='K'+str(j):continue
            if not r['kot_m']:last=None;continue
            point=(80+float(r['mesafe_m'])*.0375,842-316+(float(r['kot_m'])-250)*.56)
            if last:c.line(*last,*point)
            last=point
        c.setDash()
    txt(80,352,'K0   Düz çizgi',9,True,blue);txt(207,352,'K1   Kesikli çizgi',9,True,red)
    grid(370,[['Örnekleme','K0','K1','O0','O1']]+[[str(step)+' m']+['%'+fmt(r['ort_mutlak_pct']) for r in stats if int(r['adim'])==step] for step in [100,200]],[148,92,92,92,92])
    para(467,'Tablo, mesafe ağırlıklı ortalama mutlak yüzey eğimini verir. GLO-30 verisi 30 m ızgaraya taşındı. Örnekler arası yükseklik farkı yatay mesafeye bölündü. Köprü, tünel ve yarım adımdan kısa son kesimler eğim hesabına katılmadı. Yüzey modeli binaları ve bitki örtüsünü içerir. Yol eğimi ayrıca doğrulanmalıdır.')
    txt(40,567,'Su kaynakları için saha kontrolü',13,True,blue)
    para(592,'K1’de Araç Çayı, Bulak Deresi ve isimsiz kolların birleşik 100 m tamponunda 2,680 km yol vardır. Örneğin başlangıçtan 5,635–5,836 km arasındaki yaklaşık 201 m, Bulak Deresi yakınındadır. OSB bağlantısında Soğanlı Çayı da kapsama girer.')
    para(666,'Belediye ve DSİ, su_inceleme katmanındaki aralıkları drenaj çıkışları ve menfezlerle karşılaştırabilir. Yağış öncesi ve sonrası numune sonuçları eşleştirilerek saha önceliği güncellenebilir. Su kalitesi ve taşkın düzeyi ölçülmedi.')
    para(756,CREDIT,8)
    c.showPage()
    page(4,'Trafik hacmi ve veri kaynakları','04    /    Bölgesel bağlam')
    para(110,'KGM yıllık ortalama günlük trafik verileri taşıt/gün cinsindedir. Yol kodu ve dilim numarası birlikte okunmalıdır. 2023 ortak karşılaştırma yılıdır. 2025 için il yolu kaydı doğrulanamadı. Veri eksikliği sıfırla doldurulmadı.')
    traffic=list(csv.DictReader((ROOT/'data/kgm.csv').read_text(encoding='utf8').splitlines()))
    grid(176,[['Yıl','Kod / dilim','Yöntem','Kamyon','Römorklu¹','Toplam']]+[
        [r['yil'],r['kod']+' / '+r['dilim'],r['yontem'],fmt(r['kamyon'],0),fmt(r['cekici_romork'],0),fmt(r['toplam'],0)] for r in traffic]+[['2025','78-04 / 0','Teyitsiz','—','—','—']],[60,106,84,80,90,96])
    para(423,'¹ Kamyon + römork ve çekici + yarı römork. Toplam tüm taşıt sınıflarını içerir. OTSS1 otomatik taşıt sınıflandırma sayımıdır. Tahminler KGM’ye aittir. Etiketler temsili konumdadır. Kesim hacimleri bir tesise veya tüm rotaya atfedilemez.',9.5)
    txt(40,499,'Kaynaklar ve yeniden üretim',13,True,blue)
    prefix='https://www.kgm.gov.tr/SiteCollectionDocuments/KGMdocuments/Istatistikler/TrafikveUlasimBilgileri/'
    refs=[('OpenStreetMap katkıcıları · 30.12.2026 · ODbL 1.0','https://www.openstreetmap.org/copyright'),
          ('KGM · 2023 devlet yolları · s. 181 ve 183',prefix+'23TrafikUlasimBilgileri.pdf#page=181'),
          ('KGM · 2023 il yolları · s. 200–201 (78-04 dilimi 4 km)',prefix+'23IlYollariTrafikUlasimBilgileri.pdf#page=201'),
          ('KGM · 2025 devlet yolları · s. 181 ve 183',prefix+'25TrafikUlasimBilgileri.pdf#page=181'),
          ('Copernicus DEM GLO-30 · 2021 sürümü · N41 E032','https://registry.opendata.aws/copernicus-dem/'),
          ('Dijkstra, E. W. (1959). A note on two problems in connexion with graphs.','https://doi.org/10.1007/BF01386390'),
          ('KARORSAN · Karabük OSB adresi','https://karorsan.org.tr/firmalar/'),
          ('KARDEMİR · Tesis bilgileri','https://www.kardemir.com/dosyalar/sayfalar/1/04102023/2023100416533921_sayfalar_1_04102023.pdf#page=122'),
          ('GitHub · Kod, ham veriler, deney tabloları ve testler','https://github.com/NurdanTahsin/karabuk-lojistik'),
          ('Etkileşimli harita · Karabük Lojistik Atlası','https://nurdantahsin.github.io/karabuk-lojistik/')]
    for j,(name,href) in enumerate(refs):
        y=525+j*19;txt(40,y,str(j+1).zfill(2)+'   '+name,9.5,False,blue)
        c.linkURL(href,(40,842-y-4,550,842-y+10))
    para(730,'Bağlantılar tıklanabilir. Analizi yeniden üretmek için depodaki README adımlarını izleyin. Çıktılar arasında iki baskı haritası, profil örnekleri, kesim listesi ve QGIS katmanları bulunur. Sonuçlar yalnızca seçili yol ağı ve veri kesiti için geçerlidir.',9.6)
    c.showPage();c.save()

if __name__=='__main__':report()
