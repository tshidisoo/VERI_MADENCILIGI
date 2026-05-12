# -*- coding: utf-8 -*-
"""
Proje raporu oluşturma betiği.
"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

doc = Document()

# ── Sayfa kenar boşlukları (A4) ─────────────────────────────
for section in doc.sections:
    section.top_margin    = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin   = Cm(3.0)
    section.right_margin  = Cm(2.5)

# ── Varsayılan stil ─────────────────────────────────────────
style_normal = doc.styles['Normal']
style_normal.font.name = 'Times New Roman'
style_normal.font.size = Pt(12)

def set_heading_style(doc, level=1):
    """Returns proper heading paragraph."""
    pass

def add_h1(text):
    p = doc.add_heading(text, level=1)
    p.runs[0].font.name = 'Times New Roman'
    p.runs[0].font.size = Pt(14)
    p.runs[0].font.bold = True
    p.runs[0].font.color.rgb = RGBColor(0, 0, 0)
    return p

def add_h2(text):
    p = doc.add_heading(text, level=2)
    p.runs[0].font.name = 'Times New Roman'
    p.runs[0].font.size = Pt(12)
    p.runs[0].font.bold = True
    p.runs[0].font.color.rgb = RGBColor(0, 0, 0)
    return p

def add_para(text, bold=False, indent=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    run.font.bold = bold
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.first_line_indent = Cm(1.25) if indent else None
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p

def add_bullet(text):
    p = doc.add_paragraph(style='List Bullet')
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    p.paragraph_format.space_after = Pt(3)
    return p

def add_numbered(text, num):
    p = doc.add_paragraph(style='List Number')
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    p.paragraph_format.space_after = Pt(3)
    return p

def add_table(headers, rows, col_widths=None):
    table = doc.add_table(rows=1+len(rows), cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Header row
    hdr = table.rows[0]
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        cell.paragraphs[0].clear()
        run = cell.paragraphs[0].add_run(h)
        run.font.bold = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(11)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        # Header background
        tc = cell._tc
        tcPr = tc.get_or_add_tcPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:fill'), '1F3A6B')
        shd.set(qn('w:color'), 'FFFFFF')
        shd.set(qn('w:val'), 'clear')
        tcPr.append(shd)
        run.font.color.rgb = RGBColor(255, 255, 255)

    # Data rows
    for r_idx, row_data in enumerate(rows):
        row = table.rows[r_idx + 1]
        for c_idx, cell_text in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.paragraphs[0].clear()
            run = cell.paragraphs[0].add_run(cell_text)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(11)
            if r_idx % 2 == 1:
                tc = cell._tc
                tcPr = tc.get_or_add_tcPr()
                shd = OxmlElement('w:shd')
                shd.set(qn('w:fill'), 'EEF2F7')
                shd.set(qn('w:val'), 'clear')
                tcPr.append(shd)

    # Set column widths
    if col_widths:
        for row in table.rows:
            for i, cell in enumerate(row.cells):
                cell.width = Cm(col_widths[i])

    doc.add_paragraph()
    return table


# ═══════════════════════════════════════════════════════════════
#  KAPAK SAYFASI
# ═══════════════════════════════════════════════════════════════
doc.add_paragraph()
doc.add_paragraph()
doc.add_paragraph()

cover_title = doc.add_paragraph()
cover_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = cover_title.add_run('WEB TABANLI FİLM ÖNERİ SİSTEMİ')
run.font.name = 'Times New Roman'
run.font.size = Pt(18)
run.font.bold = True
run.font.color.rgb = RGBColor(15, 47, 100)

cover_sub = doc.add_paragraph()
cover_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
run2 = cover_sub.add_run('Veri Madenciliği Dersi Dönem Sonu Projesi')
run2.font.name = 'Times New Roman'
run2.font.size = Pt(13)
run2.font.color.rgb = RGBColor(80, 80, 80)

doc.add_paragraph()
doc.add_paragraph()

cover_fields = [
    ('Ders Adı',               'Veri Madenciliği'),
    ('Proje Adı',              'Web Tabanlı Film Öneri Sistemi'),
    ('Öğrenci Adı Soyadı',     'Tshidiso Mduduzi DUBE'),
    ('Öğrenci Numarası',       '22670708031'),
    ('Kullanılan Veri Seti',   'MovieLens ml-32m'),
    ('Kullanılan Algoritma',   'KNN (K-En Yakın Komşu)'),
    ('Teslim Tarihi',          '12.05.2026'),
]

for label, value in cover_fields:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p.add_run(f'{label}: ')
    r1.font.bold = True
    r1.font.name = 'Times New Roman'
    r1.font.size = Pt(12)
    r2 = p.add_run(value)
    r2.font.name = 'Times New Roman'
    r2.font.size = Pt(12)
    p.paragraph_format.space_after = Pt(4)

doc.add_page_break()


# ═══════════════════════════════════════════════════════════════
#  1. GİRİŞ
# ═══════════════════════════════════════════════════════════════
add_h1('1. Giriş')

add_para(
    'Bu projenin amacı, kullanıcıların film türü, minimum ortalama puan ve yıl aralığı gibi '
    'tercihlerini temel alarak kişiselleştirilmiş film önerileri sunan web tabanlı bir öneri '
    'sistemi geliştirmektir. Film öneri sistemleri, kullanıcıların büyük veri setleri arasından '
    'ilgi alanlarına uygun içeriklere hızlıca ulaşmasını sağlayan veri madenciliği uygulamalarıdır. '
    'Bu projede MovieLens ml-32m veri seti kullanılarak 200.948 kullanıcı ve 32 milyon puanlama '
    'içeren gerçek veriler üzerinde çalışılmıştır.', indent=True
)

add_para(
    'Projede seçilen film veri seti üzerinde kapsamlı veri temizleme ve örnek veri optimizasyonu '
    'işlemleri yapılmış, ardından K-En Yakın Komşu (KNN) algoritması kullanılarak bir öneri modeli '
    'oluşturulmuştur. Geliştirilen sistem üç sayfalık bir web arayüzü aracılığıyla kullanıcılara '
    'sunulmaktadır: Ana sayfa, veri seti analizi sayfası ve film öneri ekranı.', indent=True
)

bullets_giris = [
    'Projenin amacı nedir? Kullanıcı tercihlerine göre kişiselleştirilmiş film önerileri üretmek.',
    'Film öneri sistemi neden geliştirilmiştir? Kullanıcıların büyük veri setlerinden ilgili filmlere kolayca ulaşmasını sağlamak.',
    'Sistem kullanıcıya nasıl katkı sağlamaktadır? Film türü, puan ve yıl filtreleriyle en uygun filmleri önererek zaman tasarrufu sağlamaktadır.',
    'Projede hangi algoritma kullanılmıştır? KNN (K-En Yakın Komşu) algoritması kullanılmıştır.',
]
for b in bullets_giris:
    add_bullet(b)

doc.add_paragraph()


# ═══════════════════════════════════════════════════════════════
#  2. VERİ SETİ TANITIMI
# ═══════════════════════════════════════════════════════════════
add_h1('2. Veri Seti Tanıtımı')

add_para(
    'Bu projede GroupLens Research tarafından sağlanan MovieLens ml-32m veri seti kullanılmıştır. '
    'Veri seti, film öneri sistemleri araştırmalarında yaygın olarak kullanılan kapsamlı ve gerçek '
    'dünya verilerini içermektedir.', indent=True
)

add_table(
    headers=['Bilgi', 'Açıklama'],
    rows=[
        ['Veri seti adı',           'MovieLens ml-32m'],
        ['Kaynak',                  'GroupLens Research (grouplens.org)'],
        ['Kullanılan dosyalar',      'movies.csv, ratings.csv'],
        ['Toplam kullanıcı sayısı', '200.948'],
        ['Toplam film sayısı',       '87.585'],
        ['Toplam puanlama sayısı',   '32.000.204'],
        ['Puan aralığı',            '0,5 – 5,0 (0,5 artışlarla)'],
        ['Kullanılan algoritma',     'KNN (K-En Yakın Komşu)'],
        ['Örnek film sayısı',        '10.000 (en çok puanlanan)'],
    ],
    col_widths=[6.5, 9.5]
)

add_para(
    'movies.csv dosyası; movieId, title (yıl bilgisi ile birlikte) ve genres (| ile ayrılmış tür '
    'listesi) alanlarını içermektedir. ratings.csv dosyası ise userId, movieId, rating ve timestamp '
    'alanlarından oluşmaktadır. Bu iki dosya movieId değişkeni üzerinden birleştirilmiş ve her film '
    'için ortalama puan ile puanlama sayısı hesaplanmıştır.', indent=True
)

doc.add_paragraph()


# ═══════════════════════════════════════════════════════════════
#  3. VERİ ÖN İŞLEME
# ═══════════════════════════════════════════════════════════════
add_h1('3. Veri Ön İşleme ve Örnek Veri Optimizasyonu')

add_para(
    'MovieLens ml-32m veri seti 877 MB büyüklüğünde bir ratings.csv dosyası içerdiğinden, '
    'sistemin verimli çalışabilmesi için çeşitli veri ön işleme ve örneklem alma işlemleri '
    'uygulanmıştır.', indent=True
)

add_h2('3.1 Veri Temizleme Adımları')

numbered_clean = [
    'Türsüz filmlerin çıkarılması: "(no genres listed)" değerine sahip filmler veri setinden çıkarılmıştır. Bu filmler içerik tabanlı filtreleme için kullanılabilecek tür bilgisine sahip olmadığından öneri modelinde anlamsız sonuçlar üretebilirdi.',
    "Az puanlanan filmlerin filtrelenmesi: 10'dan az puanlama almış filmler veri setinden kaldırılmıştır. Bu işlem sonucunda 87.585 filmden 31.326 film kalmıştır.",
    'Örnek veri seçimi: Sistemin hızlı çalışabilmesi için en çok puanlanan 10.000 film örnek olarak seçilmiştir. Bu filmler, kullanıcılar tarafından en fazla ilgi gören ve dolayısıyla öneri için en güvenilir veriyi sağlayan filmlerdir.',
    'Veri birleştirme: movies.csv ve ratings.csv dosyaları movieId değişkeni üzerinden birleştirilmiş; her film için toplam puanlama sayısı ve ortalama puan hesaplanmıştır.',
    'Yıl çıkarma: Film başlıklarından düzenli ifade (regex) kullanılarak yapım yılı ayrıştırılmış ve ayrı bir değişken olarak kaydedilmiştir.',
]
for i, item in enumerate(numbered_clean, 1):
    add_numbered(item, i)

add_h2('3.2 Veri Optimizasyonu')

add_para(
    'ratings.csv dosyası 500.000 satırlık parçalar (chunk) halinde okunmuştur. Bu yöntem, '
    '877 MB\'lık dosyanın tamamının belleğe yüklenmesini önleyerek bellek tasarrufu sağlamıştır. '
    'Her parça okundukça film bazında puanlama toplamı ve sayısı hesaplanmış, tüm parçalar '
    'işlendikten sonra genel istatistikler bir araya getirilmiştir.', indent=True
)

add_para('Ön işleme sonucunda:', indent=True)
for b in [
    'Toplam kullanıcı sayısı: 200.948',
    'Toplam puanlama sayısı: 32.000.204',
    'Kullanılan örnek film sayısı: 10.000 (en çok puanlanan filmler)',
]:
    add_bullet(b)

doc.add_paragraph()


# ═══════════════════════════════════════════════════════════════
#  4. ALGORİTMA VE ÖNERİ MODELİ
# ═══════════════════════════════════════════════════════════════
add_h1('4. Kullanılan Algoritma ve Öneri Modeli')

add_h2('4.1 KNN Algoritmasının Seçilme Gerekçesi')

add_para(
    'Bu projede K-En Yakın Komşu (KNN) algoritması kullanılmıştır. KNN, özellik uzayında '
    'birbirine yakın olan nesnelerin benzer olduğu ilkesine dayanmaktadır. Film öneri sistemleri '
    'bağlamında bu ilke şu şekilde uygulanmaktadır: bir filmin türü, ortalama puanı ve yapım yılı '
    'gibi özellikleri göz önüne alındığında, bu özellikleri kullanıcının tercihlerine en yakın olan '
    'filmler öneri listesine eklenmektedir.', indent=True
)

add_para('KNN algoritması şu gerekçelerle tercih edilmiştir:')
for b in [
    'Yorumlanabilirlik: Önerilerin neden üretildiği açıklanabilmektedir (tür eşleşmesi, puan benzerliği).',
    'Esneklik: Kullanıcı girdisine göre dinamik olarak sorgu vektörü oluşturulabilmektedir.',
    'Kategorisel verilerle uyumluluk: One-hot encoding ile film türleri kolayca sayısal özelliklere dönüştürülebilmektedir.',
    'Cosine benzerliği: Film özellik vektörleri arasındaki açısal benzerlik ölçülmüştür; bu yöntem, vektör büyüklüklerine değil yönlerine odaklanmaktadır.',
]:
    add_bullet(b)

add_h2('4.2 Özellik Mühendisliği')

add_para('KNN modelinde kullanılan özellikler şu şekilde oluşturulmuştur:')

for i, item in enumerate([
    'Tür one-hot encoding: 20 farklı film türü (Action, Drama, Comedy vb.) binary özellikler olarak kodlanmıştır. Tür özellikleri 2,0 katsayısıyla ağırlıklandırılmış; böylece tür eşleşmesinin öneri kalitesine katkısı artırılmıştır.',
    'Ortalama puan normalizasyonu: Her filmin ortalama puanı MinMax ölçeklendirme ile [0, 1] aralığına normalleştirilmiştir.',
    'Yıl normalizasyonu: Filmin yapım yılı MinMax ölçeklendirme ile normalleştirilmiştir.',
    'Puanlama sayısı normalizasyonu: Her filmin toplam puanlama sayısı normalleştirilmiş ve popülerlik göstergesi olarak modele eklenmiştir.',
], 1):
    add_numbered(item, i)

add_h2('4.3 Öneri Üretim Süreci')

add_para('Kullanıcı film öneri formunu doldurduğunda sistem şu adımları izlemektedir:')

for i, item in enumerate([
    'Filtreleme: Seçilen tür, minimum puan ve yıl aralığına uymayan filmler önce elenir.',
    'Sorgu vektörü oluşturma: Kullanıcının seçtiği kriterler özellik uzayında bir sorgu noktasına dönüştürülür. Seçilen türler one-hot encoding ile kodlanır; puan ve yıl tercihleri ise normalleştirilerek vektöre eklenir.',
    'KNN arama: Filtrelenmiş filmler üzerinde yerel bir KNN modeli oluşturulur (cosine benzerliği, brute-force algoritması). En yakın K film hesaplanır.',
    'Öneri listesi: En yakın filmler sıralanarak kullanıcıya film adı, türü, ortalama puanı, yapım yılı ve öneri gerekçesi ile birlikte sunulur.',
], 1):
    add_numbered(item, i)

doc.add_paragraph()


# ═══════════════════════════════════════════════════════════════
#  5. WEB ARAYÜZİ
# ═══════════════════════════════════════════════════════════════
add_h1('5. Web Arayüzü ve Sistem Kullanımı')

add_para(
    "Geliştirilen web arayüzü, Python Flask backend'i ile React 18 frontend'i birleştiren tek sayfa "
    "uygulaması (SPA) mimarisini kullanmaktadır. Flask, REST API uç noktaları aracılığıyla veri ve "
    "öneri hizmetleri sunarken, React frontend kullanıcı etkileşimlerini yönetmekte ve sonuçları "
    "dinamik olarak görüntülemektedir.", indent=True
)

add_h2('5.1 Ana Sayfa')
add_para(
    'Ana sayfada aşağıdaki bilgiler yer almaktadır: proje adı (Film Öneri Sistemi), kullanılan '
    'veri seti (MovieLens ml-32m), kullanılan algoritma (KNN), projenin kısa açıklaması ve '
    'sistemin nasıl çalıştığının adım adım özeti. Ayrıca kullanılan teknolojiler '
    '(Python, Flask, React, scikit-learn, pandas) listelenmiştir.', indent=True
)

add_h2('5.2 Veri Seti Analizi Sayfası')
add_para(
    'Bu sayfada veri setine ilişkin dört özet istatistik kartı (toplam kullanıcı sayısı: 200.948; '
    'toplam film sayısı: 87.585; toplam puanlama sayısı: 32.000.204; örnek film sayısı: 10.000) '
    'sunulmaktadır. Ayrıca en çok puanlanan 10 film ve en yüksek ortalama puana sahip 10 film '
    'tablolar halinde gösterilmektedir. Veri temizleme adımları da bu sayfada listelenmektedir.', indent=True
)

add_h2('5.3 Film Öneri Ekranı')
add_para('Öneri ekranında kullanıcı aşağıdaki kriterleri seçebilmektedir:')
for b in [
    'Film türü (çoklu seçim — Action, Drama, Comedy vb.)',
    'Minimum ortalama puan (kaydırmalı çubuk, 0,0–5,0)',
    'Film yılı aralığı (minimum ve maksimum yıl)',
    'Öneri sayısı (5–30 arası, kaydırmalı çubuk)',
]:
    add_bullet(b)

add_para(
    'Form gönderildikten sonra KNN algoritması çalışmakta ve sonuçlar kart düzeninde '
    'görüntülenmektedir. Her kart; film adı, yapım yılı, türler, ortalama puan (yıldız gösterimi) '
    've öneri gerekçesi bilgilerini içermektedir.', indent=True
)

doc.add_paragraph()


# ═══════════════════════════════════════════════════════════════
#  6. BULGULAR VE SONUÇ
# ═══════════════════════════════════════════════════════════════
add_h1('6. Bulgular ve Sonuç')

add_para(
    'Geliştirilen sistem, kullanıcının belirlediği kriterlere göre anlamlı ve tutarlı film önerileri '
    'üretebilmektedir. Action ve Drama türü seçildiğinde sistem, yüksek puanlı ve çok izlenen '
    'filmleri (örneğin Kill Bill, Band of Brothers, Everything Everywhere All at Once) önermektedir. '
    'Bu sonuçlar, KNN algoritmasının cosine benzerliği ile film özellik uzayında etkili bir arama '
    'yapabildiğini göstermektedir.', indent=True
)

add_para('Kullanılan algoritmanın avantajları:')
for b in [
    'Parametre ayarı basittir (K sayısı ve benzerlik metriği).',
    'Yeni film türleri veya özellikler kolayca eklenebilir.',
    'Önerilerin gerekçesi şeffaf biçimde açıklanabilmektedir.',
]:
    add_bullet(b)

add_para('Karşılaşılan zorluklar:')
for b in [
    "877 MB'lık veri setinin işlenmesi için chunk tabanlı okuma yaklaşımı gerekmiştir.",
    'Python 3.14 kurulumunun bozuk olması nedeniyle Python 3.12 embeddable paketi kullanılmıştır.',
]:
    add_bullet(b)

add_para(
    'Gelecekte sistem şu şekillerde geliştirilebilir: iş birliğine dayalı filtreleme '
    '(collaborative filtering) eklenerek kullanıcı bazlı öneriler sunulabilir; farklı algoritmalar '
    '(Naive Bayes, Decision Tree) karşılaştırılabilir; öneri doğruluğu test verisiyle ölçülebilir.', indent=True
)

add_para(
    'Bu proje sayesinde veri madenciliği sürecinin tüm aşamaları (veri toplama, temizleme, '
    'özellik mühendisliği, model oluşturma ve sonuçların görselleştirilmesi) uygulamalı olarak '
    'deneyimlenmiştir.', indent=True
)

doc.add_paragraph()


# ═══════════════════════════════════════════════════════════════
#  7. YAPAY ZEKÂ KULLANIM BEYANI
# ═══════════════════════════════════════════════════════════════
add_h1('7. Yapay Zekâ Kullanım Beyanı')

add_para(
    'Bu projede Claude (Anthropic) yapay zekâ aracından yararlanılmıştır. Aşağıda hangi adımda '
    'nasıl kullanıldığı ve örnek yönergeler açıklanmaktadır.', indent=True
)

add_table(
    headers=['Adım', 'Kullanılan Araç', 'Açıklama'],
    rows=[
        ['Proje planlaması',    'Claude (Anthropic)', 'Proje gereksinimlerinin analizi ve mimari kararlar'],
        ['Backend geliştirme',  'Claude (Anthropic)', 'Flask API ve KNN modelinin Python kodu'],
        ['Frontend geliştirme', 'Claude (Anthropic)', 'React bileşenleri ve UI tasarımı'],
        ['Veri ön işleme',      'Claude (Anthropic)', 'preprocess.py betiğinin yazılması'],
        ['Rapor yazımı',        'Claude (Anthropic)', 'Akademik dilde rapor taslağı oluşturma'],
    ],
    col_widths=[4.0, 4.5, 7.5]
)

add_para('Örnek yönergeler (promptlar):')
for b in [
    '"KNN algoritmasını kullanarak film öneri sistemi geliştir. Girdi: film türü, minimum puan, yıl aralığı. Çıktı: cosine benzerliğine göre sıralanmış film listesi."',
    '"Flask REST API\'si yaz. /api/recommend uç noktası POST isteği alarak KNN sonuçlarını JSON formatında döndürsün."',
    '"React 18 CDN kullanarak üç sayfalık Türkçe web arayüzü oluştur: Ana Sayfa, Veri Analizi, Öneri Ekranı."',
]:
    add_bullet(b)

add_para(
    'Üretilen tüm kodlar incelenmiş, test edilmiş ve projenin gereksinimlerine uygunluğu '
    'doğrulanmıştır. Yapay zekâ aracı bir üretkenlik aracı olarak kullanılmış; temel veri '
    'madenciliği kavramlarının anlaşılması ve uygulanması öğrenci tarafından gerçekleştirilmiştir.', indent=True
)

# ── Kaydet ─────────────────────────────────────────────────────
out = r'C:\Users\BARU\Downloads\VM\VERI_MADENCILIGI\Proje_Raporu_Tshidiso_DUBE.docx'
doc.save(out)
print(f'Rapor kaydedildi: {out}')
