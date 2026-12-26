# Title typos: for decision

All 994 titles from CD 21–25 were checked with a Turkish word analyzer (zeyrek) and then read through by hand.
Ottoman and Sufi terms, names and foreign words were left alone (e.g. Buudlar, Sübuhat-ı Vech, Kadınefendi, Evliyaullah).
A typo that happens to form a real word can still slip through, so this list may not be complete.

**Decided 2026-12-25** (the project owner approved the suggestions). **How to decide:** in the Decision column write `fix` (use the suggestion), `keep` (leave as is), or your own title.
Whatever you decide goes into `pipeline/fixes.yaml`. The original title is always kept in the pipeline report.
Typos inside article text are out of scope for now.

## A. Clear typos (21)

| ID | Issue | Current | Suggested | Evidence | Decision |
|---|---|---|---|---|---|
| 3843 | 252 | Evdeki Sinsi Süşmanlar | Evdeki Sinsi Düşmanlar | || fix |
| 3840 | 252 | bugin.dün.yarın. | bugün.dün.yarın. | text says "bugün"; another article is titled "Dün-Bugün-Yarın" || fix |
| 3849 | 252 | Öğlun.. Kazakistan'dan... | Oğlun.. Kazakistan'dan... | a letter to "Canım Annem", signed "oğlun" || fix |
| 3839 | 252 | Biyoteknoloji İdeolojilere Aletmi Oluyor? | Biyoteknoloji İdeolojilere Alet mi Oluyor? | || fix |
| 3668 | 241 | Üçünüc Dünya Gerçeği | Üçüncü Dünya Gerçeği | || fix |
| 3672 | 241 | Günümüzde Çoğunlukl aİhmal Edilen El Temizliği | Günümüzde Çoğunlukla İhmal Edilen El Temizliği | || fix |
| 3689 | 242 | Organ Nakilnde Yeni Bir Boyut | Organ Naklinde Yeni Bir Boyut | || fix |
| 3696 | 243 | Yeri ve Soumlulukarıyla İnsan | Yeri ve Sorumluluklarıyla İnsan | text says "sorumlu" || fix |
| 3700 | 243 | Koku Almanın sıralrı Çözülüyor mu? | Koku Almanın Sırları Çözülüyor mu? | || fix |
| 3702 | 243 | Öyle Ağır bir Acıki... | Öyle Ağır Bir Acı ki... | text says "acı ki" || fix |
| 3731 | 245 | Derin Denizlerde Ayınlatma Teknolojisi | Derin Denizlerde Aydınlatma Teknolojisi | || fix |
| 3744 | 246 | Genlerin Sihirili Dünyası | Genlerin Sihirli Dünyası | || fix |
| 3764 | 247 | Hızlı yüzmek İçin Örenk Bir Tasarım: Ton Balığı | Hızlı Yüzmek İçin Örnek Bir Tasarım: Ton Balığı | || fix |
| 3794 | 249 | Bilim ve Dim Münasebeti Açısından Zelzele | Bilim ve Din Münasebeti Açısından Zelzele | || fix |
| 3817 | 250 | 21. Yüzyulda Hz.Muhammed (S.A.S.) Gerçeği | 21. Yüzyılda Hz. Muhammed (S.A.S.) Gerçeği | || fix |
| 3833 | 251 | Türküye'nin Buhranlı Günlerinde Mehmet Akif Ersoy | Türkiye'nin Buhranlı Günlerinde Mehmet Akif Ersoy | || fix |
| 2562 | 256 | Çocuk Eğitimi mi, Anne-Bana Eğitimi mi? | Çocuk Eğitimi mi, Anne-Baba Eğitimi mi? | || fix |
| 2693 | 269 | İgneyle Kazılan Kuyu: İnsan Genomu | İğneyle Kazılan Kuyu: İnsan Genomu | || fix |
| 2798 | 276 | Hz. Peygamberimiz Ve Hendek Şavaşı | Hz. Peygamberimiz ve Hendek Savaşı | || fix |
| 2829 | 289 | Kur’an’dan Bir Hakikat Daha: Sırt Omiriliği-Üreme Bağlantısı | Kur’an’dan Bir Hakikat Daha: Sırt Omuriliği-Üreme Bağlantısı | || fix |
| 2872 | 292 | Internet Kontrolü Niçin Gerekli | İnternet Kontrolü Niçin Gerekli | || fix |

## B. Maybe intentional (5)

| ID | Issue | Current | Possible fix | Note | Decision |
|---|---|---|---|---|---|
| 2714 | 271 | Son Yolcuya Seranad | Son Yolcuya Serenat | standard spelling is "serenat" || fix |
| 2607 | 253 | Beyin Fırtınası ve Tınk Tanklar | Beyin Fırtınası ve Think Tank'lar | text writes "Think" || fix |
| 2746 | 273 | Okul Öncesi Altınçağ Eğitimi | Okul Öncesi Altın Çağ Eğitimi | || fix |
| 2753 | 273 | Tuhaf Raslantılar | Tuhaf Rastlantılar | "raslantı" is a common variant || fix |
| 2436 | 264 | Gözüyaşlı Bir Babanın Günlüğünden | Gözü Yaşlı Bir Babanın Günlüğünden | the text also writes "gözüyaşlı", so it's probably the author's style || keep |

## C. Consistency: one decision per group

| Group | Articles | Suggested | Decision |
|---|---|---|---|
| **C1. "İnternetten Sağlık Haberleri"** column. Currently 41× "İnternetten Sağlık Haberleri", 12× "Internet'ten…" (IDs 9, 24, 43, 59, 75, 109, 114, 137, 154, 169, 183, 191), 1× "İnternet'ten…" (2813), 1× "…Sağlık haberleri" (3806) | 55 | "İnternetten Sağlık Haberleri" everywhere || fix |
| **C2. "His ve Düşünce Ufku"** column. Currently 27× "His ve…", 7× "His Ve…" (2645, 2661, 2677, 2709, 2727, 2743, 2759), 1× "his ve…" (3742), 1× "His ve düşünce Ufku" (3808) | 36 | "His ve Düşünce Ufku" everywhere || fix |
| **C3. Capital "Ve" / "Veya"** in titles: 52, 2621, 2631, 2689, 2706, 2723, 2783 | 7 | lowercase "ve" / "veya" || fix |
| **C4. Lowercase words** in title-case titles: 28 "HollyWood Nereye Gidiyor?", 2838 "Ritalin'e Farklı bir Bakış", 3685 "Niçin diyalog", 3720 "Kan ver Uzun Yaşa", 3733 "Bir Işık sun", 3782 "Kaçınılmaz son", 3795 "Güzel sözün Tesiri", 3835 "Biz toprak Solucanları", 3816 "Biyoetik açısından tartışılan yeni bir konu : Genetik Müşavirlik" | 9 | Title Case (Hollywood, Bir Bakış, Diyalog, Kan Ver, Işık Sun, Son, Sözün, Toprak; 3816 → "Biyoetik Açısından Tartışılan Yeni Bir Konu: Genetik Müşavirlik") || fix |
| **C5. Spacing around colons**: 36 "…Sosyal Sermaye : DİYALOG", 2649 "Stratejisi:Halkla İlişkiler", 2963 "Yazı:Matematik-2", 3832 "Sinyalleri : Erken Uyarı Sistemi" | 4 | "word: Word" || fix |
| **C6. ALL-CAPS titles**: 3687, 3704, 3718 "SEYR U SÜLÛK-1/2/3", 3768, 3785 "SEYR U SÜLÛKTE BİR BAŞKA ÇİZGİ-1/2", 3734, 3751 "ÇİLE -1/2", 3784 "DÂÜSSILA", 3801 "SOHBET VE MUSÂHABE", 3815 "SEFER", 3831 "VÂSIL", 3845 "SAMT" (all "Kalbin Zümrüt Tepelerinde" style) | 12 | keep as printed (probably deliberate), or Title Case ("Seyr u Sülûk-1", "Samt"…) || keep as printed |
| **C7. Double space**: 3797 "Deprem ve yıkım...  ve ölüm..." | 1 | single space || fix |

## D. Needs research

| ID | Issue | Current | Note | Decision |
|---|---|---|---|---|
| 571 | 277 | uıo | Real title unknown. Text begins "Tarih bir düzine tekerrürlerden ibaret gibidir…". It also points to an image that isn't on the CD. || drop: stray copy of "Hisablaşma" (issue 25, 1981 Başyazı, CD 1–5 ID 572); page 555, not in the printed contents of 277 |
