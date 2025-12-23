import json
import os
import random
import re
from sentence_transformers import SentenceTransformer, util

class ModelService:
    def __init__(self):
        print("Loading models... (Real AI Mode)")
        self.model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')
        self.reference_data = self.load_data()
        
        # Pre-compute embeddings for reference data
        print("Pre-computing reference embeddings...")
        for book in self.reference_data:
            book['embedding'] = self.model.encode(book['summary'], convert_to_tensor=True)
            
        print(f"Loaded {len(self.reference_data)} reference summaries.")

    def load_data(self):
        try:
            path = os.path.join(os.path.dirname(__file__), 'data', 'summaries.json')
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading data: {e}")
            return []

    def calculate_originality(self, text, reference_text):
        """
        Calculates originality (0-100).
        High overlap = Low Originality.
        """
        input_words = set(text.lower().split())
        ref_words = set(reference_text.lower().split())
        if not input_words: return 0
        
        common = input_words.intersection(ref_words)
        overlap_ratio = len(common) / len(input_words)
        
        # 0.8 overlap means 80% copy-paste -> Score 20
        # 0 overlap -> Score 100
        score = int(100 * (1 - overlap_ratio))
        return max(0, min(100, score))

    def calculate_formatting_score(self, text):
        """
        Calculates grammar/formatting score (0-100).
        Starts at 100, deducts 15 points per error.
        """
        errors = 0
        sentences = re.split(r'(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=\.|\?)\s', text)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence: continue
            if not sentence[0].isupper(): errors += 1
            if sentence[-1] not in ['.', '!', '?']: errors += 1
        
        score = 100 - (errors * 15)
        return max(0, score)

    def analyze_summary(self, summary_text):
        """
        Analyzes the summary and returns a breakdown of scores (0-100 scale).
        """
        best_match = None
        highest_cos_sim = 0.0
        
        # 1. Calculate Input Embedding
        input_embedding = self.model.encode(summary_text, convert_to_tensor=True)
        
        # 2. Find Best Match
        for book in self.reference_data:
            score = util.pytorch_cos_sim(input_embedding, book['embedding']).item()
            if score > highest_cos_sim:
                highest_cos_sim = score
                best_match = book

        if not best_match or highest_cos_sim < 0.32:
             return {
                "detected_book": "Tanımlanamadı",
                "scores": {
                    "ozgunluk": 0,
                    "anlama": 0,
                    "kapsam": 0,
                    "dilbilgisi": self.calculate_formatting_score(summary_text)
                },
                "feedback": ["Kitap tespit edilemedi veya özetiniz çok yetersiz."]
            }

        # 3. Calculate Scores (0-100)
        
        # A. Anlama (Understanding): mapped from cosine similarity
        anlama_score = int(highest_cos_sim * 100)
        if anlama_score > 0: anlama_score = min(100, anlama_score + 10)
        
        # B. Kapsam (Coverage)
        ref_len = len(best_match['summary'].split())
        input_len = len(summary_text.split())
        length_ratio = input_len / ref_len if ref_len > 0 else 0
        
        dist = abs(length_ratio - 1.0)
        if dist < 0.2: kapsam_score = 100
        else:
            kapsam_score = max(0, 100 - int(dist * 60))

        # C. Özgünlük
        ozgunluk_score = self.calculate_originality(summary_text, best_match['summary'])

        # D. Dilbilgisi
        dilbilgisi_score = self.calculate_formatting_score(summary_text)

        # Feedback
        feedback = []
        
        # Originality Status (Replacing the redundant book title line)
        if ozgunluk_score >= 80:
            feedback.append("✨ Özgünlük Durumu: Metin yüksek derecede orijinal bulundu.")
        elif ozgunluk_score >= 50:
            feedback.append("📌 Özgünlük Durumu: Metin yeterli seviyede özgünlük içeriyor.")
        else:
            feedback.append("⚠️ Özgünlük Uyarısı: Özetinizde yüksek oranda kopyalanmış içerik tespit edildi.")

        if anlama_score >= 80: feedback.append("Kitabın ana fikrini mükemmel anlamışsınız.")
        elif anlama_score >= 60: feedback.append("Kitabın ana fikrini genel olarak anlamışsınız.")
        else: feedback.append("Kitapla ilgili detayları kaçırmış olabilirsiniz.")
        
        if kapsam_score < 60: feedback.append("Özet uzunluğu idealden çok uzak.")
        
        if dilbilgisi_score < 70: feedback.append("Yazım kurallarına daha çok dikkat etmelisiniz.")

        return {
            "detected_book": best_match['title'],
            "scores": {
                "ozgunluk": ozgunluk_score,
                "anlama": anlama_score,
                "kapsam": kapsam_score,
                "dilbilgisi": dilbilgisi_score
            },
            "feedback": feedback
        }

model_service = ModelService()
