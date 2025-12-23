import requests
import json
import time

# --- COMPREHENSIVE 40-SAMPLE TEST DATASET ---
test_dataset = [
    # 1-15: Correct (DB Books) - Total 15
    {"text": "Feride'nin Anadolu'da öğretmenlik yapmasını anlatan Çalıkuşu romanı.", "expected": "Çalıkuşu", "cat": "Correct"},
    {"text": "Ahmet Celal'in bir köydeki yaşamını ve yaban görülmesini anlatan eser.", "expected": "Yaban", "cat": "Correct"},
    {"text": "Bihter ve Behlül'ün yasak aşkını anlatan Aşk-ı Memnu.", "expected": "Aşk-ı Memnu", "cat": "Correct"},
    {"text": "Raif Efendi ve Maria Puder'in Berlin'deki hüzünlü aşk hikayesi.", "expected": "Kürk Mantolu Madonna", "cat": "Correct"},
    {"text": "Mustafa İnan'ın hayatını ve bilime adanmışlığını anlatan biyografik eser.", "expected": "Bir Bilim Adamının Romanı", "cat": "Correct"},
    {"text": "Yusuf'un kasaba hayatındaki mücadelesi ve Muazzez'e olan aşkı.", "expected": "Kuyucaklı Yusuf", "cat": "Correct"},
    {"text": "Ahmet Cemil'in hayalleri ve hayal kırıklıklarını anlatan Servet-i Fünun klasiği.", "expected": "Mai ve Siyah", "cat": "Correct"},
    {"text": "Necip, Suat ve Süreyya arasındaki psikolojik aşk üçgeni.", "expected": "Eylül", "cat": "Correct"},
    {"text": "Bir bacağından rahatsız olan gencin hastane anıları ve Nüzhet'e aşkı.", "expected": "Dokuzuncu Hariciye Koğuşu", "cat": "Correct"},
    {"text": "Neriman'ın Fatih ve Harbiye hayatları arasındaki kimlik çatışması.", "expected": "Fatih-Harbiye", "cat": "Correct"},
    {"text": "Dilber adındaki esir bir kızın hürriyet arayışı ve trajik sonu.", "expected": "Sergüzeşt", "cat": "Correct"},
    {"text": "Hayri İrdal ve Halit Ayarcı'nın absurd kurumu üzerine bir eleştiri.", "expected": "Saatleri Ayarlama Enstitüsü", "cat": "Correct"},
    {"text": "Turgut Özben ve Selim Işık'ın uyumsuz hayatları.", "expected": "Tutunamayanlar", "cat": "Correct"},
    {"text": "Mümtaz ve Nuran'ın İstanbul'daki huzuru arama çabaları.", "expected": "Huzur", "cat": "Correct"},
    {"text": "Bihruz Bey'in Periveş Hanım'a olan yanlış Batılılaşma temalı aşkı.", "expected": "Araba Sevdası", "cat": "Correct"},

    # 16-25: Plagiarism (Birebir Copy from DB) - Total 10
    {"text": "Roman, II. Abdülhamit dönemi İstanbul'unun Aksaray semtindeki Sinekli Bakkal adlı bir sokakta geçer.", "expected": "Sinekli Bakkal", "cat": "Plagiarism"},
    {"text": "İşgal altındaki İstanbul'daki ahlaki çöküşü anlatır. Milli Mücadele'ye inanan Ahmet Celal tipi karakterlerin zıttı.", "expected": "Sodom ve Gomore", "cat": "Plagiarism"},
    {"text": "Milli Mücadele'yi doğrudan yaşayan bir yazarın kaleminden çıkan ilk Kurtuluş Savaşı romanıdır.", "expected": "Ateşten Gömlek", "cat": "Plagiarism"},
    {"text": "Ali Rıza Bey'in ailesinin, modern hayata uyum sağlama çabası içinde ahlaki değerlerini yitirişini anlatır.", "expected": "Yaprak Dökümü", "cat": "Plagiarism"},
    {"text": "Kenan adında ünlü bir müzisyenin, masum bir genç kız olan Lamia ile yaşadığı trajik aşkı anlatır.", "expected": "Dudaktan Kalbe", "cat": "Plagiarism"},
    {"text": "İhtiyar olduğu için doğaya terkedilen bir atın hayatta kalma mücadelesi.", "expected": "Yılkı Atı", "cat": "Plagiarism"},
    {"text": "Osmanlı Devleti'nin kuruluş dönemini bir aşiretten devlete geçiş süreci olarak anlatan roman.", "expected": "Devlet Ana", "cat": "Plagiarism"},
    {"text": "Nalkaşlar arasında geçen bir cinayet ve sanat felsefesi romanıdır.", "expected": "Benim Adım Kırmızı", "cat": "Plagiarism"},
    {"text": "Zebercet'in bir oteldeki saplantılı yalnızlığı ve cinneti.", "expected": "Anayurt Oteli", "cat": "Plagiarism"},
    {"text": "Kars'ta geçen siyasi gerilimler ve hüzünlü kış atmosferi.", "expected": "Kar", "cat": "Plagiarism"},

    # 26-33: Irrelevant Content (Gereksiz Metin) - Total 8
    {"text": "Hava bugün yağmurlu, şemsiyenizi almayı unutmayın.", "expected": "Tanımlanamadı", "cat": "Irrelevant"},
    {"text": "Borsa bugün %2 değer kazandı, yatırımcılar mutlu.", "expected": "Tanımlanamadı", "cat": "Irrelevant"},
    {"text": "Kek yapmak için yumurta ve şekeri iyice çırpın.", "expected": "Tanımlanamadı", "cat": "Irrelevant"},
    {"text": "Dolar kuru bugün sabit kaldı, piyasalarda durgunluk var.", "expected": "Tanımlanamadı", "cat": "Irrelevant"},
    {"text": "Galatasaray dün akşamki maçı 3-1 kazandı.", "expected": "Tanımlanamadı", "cat": "Irrelevant"},
    {"text": "Yapay zeka modelleri işlemci gücüne ihtiyaç duyar.", "expected": "Tanımlanamadı", "cat": "Irrelevant"},
    {"text": "Bu akşam sinemaya gitmek için bilet aldım.", "expected": "Tanımlanamadı", "cat": "Irrelevant"},
    {"text": "Kahve içmek odaklanmayı artırabilir.", "expected": "Tanımlanamadı", "cat": "Irrelevant"},

    # 34-40: Out of Database (Diğer Eserler/Kitaplar) - Total 7
    {"text": "Harry Potter ve felsefe taşı maceraları.", "expected": "Tanımlanamadı", "cat": "Out-of-DB"},
    {"text": "Yüzüklerin Efendisi serisi ve Frodo'nun yolculuğu.", "expected": "Tanımlanamadı", "cat": "Out-of-DB"},
    {"text": "Suç ve Ceza'da Raskolnikov'un vicdan azabı.", "expected": "Tanımlanamadı", "cat": "Out-of-DB"},
    {"text": "Simyacı'da çoban Santiago'nun hazine arayışı.", "expected": "Tanımlanamadı", "cat": "Out-of-DB"},
    {"text": "Dönüşüm'de Gregor Samsa'nın bir sabah böceğe dönüşmesi.", "expected": "Tanımlanamadı", "cat": "Out-of-DB"},
    {"text": "Küçük Prens'in gezegenler arası yolculuğu.", "expected": "Tanımlanamadı", "cat": "Out-of-DB"},
    {"text": "Sefiller'de Jean Valjean ve müfettiş Javert.", "expected": "Tanımlanamadı", "cat": "Out-of-DB"}
]

def run_evaluation():
    url = "http://127.0.0.1:5001/analyze"
    tp, fp, fn, tn = 0, 0, 0, 0
    
    print(f"Running Full 40-Sample Evaluation...")
    print("-" * 50)
    
    for case in test_dataset:
        try:
            resp = requests.post(url, json={"summary": case["text"]}, timeout=10)
            data = resp.json()
            detected = data.get("detected_book", "Tanımlanamadı")
            
            if case["expected"] != "Tanımlanamadı":
                if detected == case["expected"]: tp += 1
                else: fn += 1
            else:
                if detected == "Tanımlanamadı": tn += 1
                else: fp += 1
        except: pass

    accuracy = (tp + tn) / len(test_dataset)
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    
    print(f"Accuracy: {accuracy:.2f}")
    print(f"Precision: {precision:.2f}")
    print(f"Recall: {recall:.2f}")
    print(f"F1-Score: {f1:.2f}")
    print("-" * 50)

if __name__ == "__main__":
    run_evaluation()
