---
id: 336
source: epub-2014-2016
title: Biyometri ve Duygu Tanıma
slug: biyometri-ve-duygu-tanima
issue: 443
volume: 37
year: 2015
month: 12
page: null
page_end: null
section: null
category: muhendislik
author: bekir-karlik
author_title: Prof. Dr.
byline: null
images: []
glosses:
  Cenab-ı Hakk: cenab-ı-hak
  Enfâl: enfal
  Kur'ân-ı Kerîm'de: kuran-ı-kerim
  Kıyame: kıyam
  Meselâ: mesel
  algoritmaları: algoritma
  altın oranlar: altın-oran
  biyomedikal: biyomedikal
  diyafram: diyafram
  hâletine: halet
  hâsıl: hasıl
  idrakler: idrak
  molekülleri: molekül
  münâfıklar: münafık
  sair: sair
  yeis: yeis
first_published_in: null
republished_in: []
audio: null
text_missing: null
to_check: []
sources:
  text: epub
  author: epub
  category: epub
  glosses: epub
---

Bilimin pek çok sahasında olduğu gibi, bilgisayar mühendisliği alanındaki son gelişmeler de, bazı enteresan yeniliklerin çok önceden Kur'an'da haber verildiğini göstermekte. İlâhî Beyan Kur'ân-ı Kerîm'de ilim insanlarını teşvik için imâ ve işaretlerle belirtilen birçok husus keşfedilmeyi beklemekte; fakat maalesef Müslüman bilim adamları bu müjdelerden, keşifler başkaları tarafından yapıldıktan sonra haberdar olmaktadır. Dünya'nın yuvarlaklığından, sütün üretilmesine, ceninin gelişmesine ve tahılların saklanma usulüne kadar pek çok husus, ilmî çalışmalarla ortaya konulduktan sonra, "Bunlar zaten Kur'ân-ı Kerîm'de vardı." şeklinde bir övünme, bir züğürt tesellisi olmaktan öteye gitmemekte ve sair dinlerin mensuplarının: "Madem Kur'ân'da vardı da, niçin siz keşfetmediniz?" tenkitlerine sebep olmamaktadır.

Muhammed Sûresi 30. âyette, yeni gelişmelerden birisine işaret edilmektedir. Âyette mealen şöyle buyrulmaktadır: "Eğer dileseydik onları sana tek tek gösterirdik, sen de onları simalarından tanırdın. Hattâ sen onları ifadelerinden, ses tonlarından kesinlikle tanırsın. Allah bütün işlerinizi bilir." Bu âyetle; biyometrik tanıma metotlarından, parmak izi tanımaya da işaret eden "Evet, bizim onun parmak uçlarını bile aynen eski hâline getirmeye gücümüz yeter." (Kıyame/4) mealindeki âyet birlikte değerlendirildiğinde, onların bir yönüyle günümüz bilgisayar bilimlerinin popüler uygulamalarından biyometrik tanımaya (yüz ve konuşmayı tanıma) işaret ettiği söylenebilir. Bununla beraber, ileride aynı âyetlerin işaret ettiği farklı hususlar da ortaya çıkabilir.

Şekil 1

Son yıllarda, hem yüz hem de konuşma tanıması üzerine birçok ilmî araştırma yapıldı/yapılmaktadır. Yüz tanıma sistemlerinin çalışma mantığı, diğer biyometrik tanıma sistemleriyle birebir aynıdır. Yüz tanıma sisteminin temelinde, diğer biyometrik tanıma nesnelerinde olduğu gibi, her insanın farklı ve benzersiz bir yaratılışa sahip kılındığı hususu yatmaktadır. Cenab-ı Hakk (celle celâluhu) herkesin hem iç, hem de dış organlarını, bu organlara ait genetik bilgiden kaynaklanan biyomedikal işaretlerini benzersiz (farklı) yaratmıştır.

Şekil-2'de biyometrik tanıma sisteminin genel yapısı görülmektedir. Canlı varlığa ait çeşitli organ ve doku özelliklerinin dijital metotlarla ölçülmesi esasına dayanan biyometrik (biyo = canlı, metri = ölçme) nesnelere ait ölçümler (parmak izi, konuşma sesinin deseni, yüz veya iris resmi vs.), sensörler tarafından algılanır; sonra her bir kişiye ait bu biyometrik ölçümler, ham veri olarak ön-işlemlerden (filtre, kenar tanıma vb) geçtikten sonra, her bir nesne için özellik çıkarma algoritmaları ile öznitelik vektörleri elde edilir. Bu bilgi, öğrenme özelliğine sahip bir bilgisayarın sınıflandırıcı algoritmasına girdi yapılarak, biyometrik nesnenin kime ait olduğu hafızaya kaydedilir.

Şekil 2

İnsanı diğer canlılardan ayıran konuşma özelliği de, diğer organlarımız gibi sadece kişiye has bir ses desenine sahip yaratılmıştır. Sesin ortaya çıkış süreci, akciğerlerden gelen hava ile başlar. Nefes borusundan geçen hava, duruma göre, gırtlakta ses tellerine çarparak veya çarpmadan ağız ve burun boşluklarını doldurur. Ağız ve burun yollarının daralıp genişletilmesi ile sıkışıp-gevşeyen hava molekülleri, ses sinyallerinin oluşmasına vesile olur. Nefes borusunun yutağa bağlandığı bölgede bulunan larynxdeki (ses kutusu) gerilmiş ses şeritlerinde üretilen titreşimler, hem karın boşluğu ile göğüs boşluğunu ayıran diyafram kaslarıyla, hem yanak ve dil kaslarının titreşimleriyle, hem de kafatası ve yüz bölgesindeki sinüs boşluklarının meydana getirdiği yankılanma (davul gibi) tesirleri ile değiştirilebilir. İnsanların kafatası, burun boşlukları, yanak, diş ve ağız anatomileri farklı farklı olduğundan, her insanın sesi de, parmak izi gibi özeldir. Konuşurken sahip olduğumuz ruh hâletine bağlı olarak yapacağımız vurgular, ses üreten her yapıya gelen sinirlerin hâsıl ettiği gerilime bağlı olarak organların aldığı şekiller, hava yollarından geçen havanın miktar ve basıncına tesir ederek, bütün ses yapılarında kendine has titreşimlere sebep olur. Meselâ, kadın sesleri erkek seslerine kıyasla yüksek perde değeri ile karakterizedir. Hava akımının ses kutusundan geçmesiyle üretilen bir konuşmanın en son çıkışı; dil, dudak, alt çene vs. yardımcı organların (artikülatör) katkısından sonra, kişiye has orijinal desene dönüştürülür. Konuşma, işlemeyi kullanım yerlerine göre; yazılan metni okuma (text-to-speech), konuşma tanıma (speech recognition), güvenlik gâyeli konuşmacı doğrulama (speaker verification) olarak kategorize edilebilir. Konuşma tanıma, sadece biyometrik tanımada değil, aynı zamanda iletişim ve insan-makine etkileşiminde de kullanılmaktadır.

Yüz tanıma işlemlerinde ise, öncelikle yüz resimlerine ait Temel Bileşen Analizi (PCA), Doğrusal Ayırt Edici Analiz (LDA) metotları veya Dalgacık, Ayrık Kosinüs vs. gibi değişik dönüştürme yöntemleri kullanılarak, resim numerik değerlere dönüştürülür. Ameliyat veya makyajla değiştirilmiş yüzleri tanımada, Şekil-3'te görüldüğü gibi, insan çehresindeki organların ebatlarına ait altın oranlar veya bu organlar arası yatay, dikey ve çapraz uzaklık mesafeleri kullanılır. Bu numerik değerler, Yapay Sinir Ağları, Destek Vektör Makineleri, Naïve Bayes sınıflandırma algoritmalarından birine giriş yapılarak tanıma işlemi gerçekleştirilir.

Şekil 3

Yüz tanıma, havaalanı gibi güvenlik kontrolü istenen yerlere girişte, bankacılıkta ve finans sektöründe kimlik belirlemede, insan-makine etkileşiminde ve aranan suçluların bulunmasında sıkça kullanılmaktadır.

Yukarıda zikredilen Muhammed Sûresi'nin 30. âyetini, bir önceki "Yoksa kalblerinde hastalık (nifak) bulunan münâfıklar Allah'ın, kalblerinde müminlere karşı duydukları kinleri açığa çıkarmayacağını mı zannediyorlar?" (Muhammed, 29), mealindeki âyetle birlikte değerlendirdiğimizde, bu âyetlerde, son zamanların popüler konusu, davranış ve duygu tanımaya işaret edildiği görülür.

Kalbin elektrikî aktivitesini ölçen elektrokardiyogram (EKG) sinyalinin sadece aritmi teşhisinde değil, aynı zamanda kişinin kimlik ve duygu tanınmasında da kullanılabileceği üzerinde ilmî çalışmalar bulunmaktadır. Şekil-4'te EKG uyartı sinyalinden başlayarak üretilen duygu tanıma sisteminin blok diyagramı görülmektedir. Yapı ve işletim sistemi itibari ile genel biyometrik tanıma sistemine benzerdir. Burada biyometrik bilgi kalbden alınan EKG uyartı sinyalinin QRS kompleksi ile P ve T dalgasına veya RR aralığından elde edilmektedir ve farklı psikolojik duygularda bu EKG işaretine ait P, T dalgaları, QRS kopleksi ve/veya RR aralığı değişmektedir. Meselâ, korku duygusunun hissedilmesinde, EKG bir nevi taşikardi (kalbin hızlı çalışması) formunda sinyallerden bir desen üretecektir.

Farklı insanlar farklı şekillerde duygular yaşayabilir. Önceleri âlimler, kalbi; fizikî ve mânevî olarak ikiye ayırmışlar. Fizikî kalbin, bedeni; mânevî kalbin ise, kişiliği düzenlediğini iddia etmişler. Ancak son çalışmalar; fizikî ve mânevî kalbin ayrı ayrı değil, bir bütün olarak ele alınması gerektiğini doğrulamaktadır. Zîrâ, çeşitli duygu ve heyecanlar, inançlar, idrakler, niyet ve iradeye bağlı faaliyetler, ahlâkî tutumlar, acıma, korku, öfke vs. bütün psikolojik davranışlar, doğrudan kalb ile bağlantılıdır. Kısacası, kalbi hassas insanların duyguları da hassastır.

Şekil 4

Kalb; Allah'la (celle celâluhu) münasebet ve iletişimin başlıca organıdır. Allah (celle celâluhu) insanların sürekli kalblerine bakar (Müslim Birr, 34), orada olup biten her şeyi bilir (Âl-İmran, 154) ve onları sorgular (Bakara, 74). Yani Allah (celle celâluhu) kişi ile kalbi arasına girer (Enfâl, 24). İnsan kalbi ile nereye yönelmek istiyorsa, Allah (celle celâluhu) onu oraya yöneltir. Kalblerinde hayır olduğunu bildiği kimselere, Allah (celle celâluhu) daha fazla hayır verir (Enfâl, 70). Mânevî kalbin bu özellikleri maddî kalbe de tesir eder. Bütün bunlar hep birlikte ruh dünyamız üzerinden ses ve görüntümüze de tesir ederek, biyometrik ölçümler hâline dönüştürülebilir ve insanın tanınmasında bazı yeni pencereler açabilir. Ümitsizlik ve yeis içindeki birisi ile huzur ve sevinç içindeki birisinin görüntülerinin aynı olmadığını hepimiz biliriz.

KAYNAKLAR

\- Altun, H. and Polat, G. (2009): Boosting Selection of Speech Related Features to Improve Performance of Multi-Class SVMs in Emotion Detection. Expert Systems with Applications. 36 (4), 8197 – 8203.

\- Agrafioti, F., Hatzinakos, D., and Anderson, A. K. (2012): ECG Pattern Analysis for Emotion Detection. IEEE Trans. on Affective Computing. 3 (1), 102 – 115.

\- Atamuradov, V., Eleyan, A., Karlık, B. (2013, May): Performance Evaluation for Face Recognition Using Wavelet-based Image De-noising. Inter. Conf. on Technological Advances in Electrical, Electronics and Computer Engineering (TAEECE2013), 284–287.

\- Ceylan, R., Ozbay, Y., Karlık, B. (2014): Comparison of Type-2 Fuzzy Clustering Based Cascade Classifier Models for ECG Arrhythmias. Biomedical Engineering: Applications, Basis and Communications (BME), 26 (6), 1450075 (12 pages).

\- Kim, J. and Andre, E. (2008): Emotion Recognition Based on Physiological Changes in Music Listening. IEEE Trans. on Pattern Analysis and Machine Intelligence. 30 (12), 2067 – 2083.

\- Xu, Y. and Liu, G. Y. (2009, June): A Method of Emotion Recognition Based on ECG Signal. Inter. Conf. on Computational Intelligence and Natural Computing. 202 – 205.

\- Rabhi, E. and Lachiri, Z. (2013, September): Biometric Personal Identification System Using the ECG Signal. Computing in Cardiology Conference (CinC), 40, 507–510.

\- Tilki, B. and Karlık, B. (2010, May): Face Recognition by Using Face Dimensions and Artificial Neural Networks. the 4th Inter. Conf. on Information Security and Cryptology (ISC'10), 355–359.

\- Hökelekli, H. (2013): "Psikolojik Boyutlarıyla Kur'an'da Kalp Kavramı", Yeni Ümit, 99 (26).

\- Yıldırım, S. (2013): Kur'ân-ı Hakîm ve Açıklamalı Meâli, Define Yayınları.
