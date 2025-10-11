# apps/messaging/utils.py
from apps.thesis.models import Thesis
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from django.urls import reverse
from django.conf import settings

def run_text_search(query, topn=5):
    qs = Thesis.objects.filter(status='approved').order_by('-date_created')  # adjust as needed
    docs = [t.abstract or "" for t in qs]
    if not query or not docs:
        return []
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf = vectorizer.fit_transform(docs + [query])
    cos = cosine_similarity(tfidf[-1], tfidf[:-1]).flatten()
    idxs = np.argsort(-cos)[:topn]#numpy
    qlist = list(qs)
    results = []
    for i in idxs:
        t = qlist[int(i)]   
        results.append((t, float(cos[i])))
    return results

def format_results_text(results, request=None):
    if not results:
        return "No related theses found."
    lines = []
    for thesis, score in results:
        if request:
            link = request.build_absolute_uri(reverse('thesis:thesis_detail_public', args=[thesis.pk]))
        else:
            link = f"{settings.SITE_BASE_URL}/thesis/detail/{thesis.pk}/"
        lines.append(
            f"{thesis.title}\nAuthor: {thesis.author}\nYear: {thesis.year}\nScore: {score:.3f}\nLink: {link}\n"
        )
    return "\n".join(lines)
