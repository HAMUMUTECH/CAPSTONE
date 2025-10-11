# apps/thesis/views.py
from django.http import JsonResponse, Http404
from django.shortcuts import render, get_object_or_404
from django.urls import reverse
from apps.users.decorators import check_approval, student_required, staff_required
from django.contrib.auth.decorators import login_required
from .models import Thesis
from apps.core.models import RecentActivity
from django.views.decorators.http import require_GET, require_POST

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

from django.db.models import Count, Q
from django.core.paginator import Paginator

import json

from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from nltk.tokenize import word_tokenize


# Custom Tokenizer for Clean Search
ps = PorterStemmer()
stop_words = set(stopwords.words('english'))

def stem_tokenizer(text):
    tokens = word_tokenize(text.lower())
    filtered = [t for t in tokens if t.isalpha() and t not in stop_words]
    return [ps.stem(t) for t in filtered]


# Home (Private)
@check_approval
@student_required
def thesis_home_private(request):
    theses_qs = Thesis.objects.filter(
        status="approved", is_archived=False
    ).order_by("-date_created")

    paginator = Paginator(theses_qs, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    ranges = [
        ("2021–2025", 2021, 2025),
        ("2016–2020", 2016, 2020),
        ("2011–2015", 2011, 2015),
        ("2006–2010", 2006, 2010),
        ("2001–2005", 2001, 2005),
    ]
    year_range_counts = []
    for label, start, end in ranges:
        count = Thesis.objects.filter(
            status="approved", is_archived=False, year__gte=start, year__lte=end
        ).count()
        year_range_counts.append({"label": label, "value": f"{start}-{end}", "count": count})

    department_counts = (
        Thesis.objects.filter(status="approved", is_archived=False)
        .values("program__name")
        .annotate(count=Count("id"))
        .order_by("program__name")
    )

    return render(request, "thesis/home_private.html", {
        "page_obj": page_obj,
        "year_range_counts": year_range_counts,
        "department_counts": department_counts,
        "selected_years": [],
        "selected_departments": [],
        "search_action": reverse("thesis:search_thesis_private"),
    })


# Thesis Detail (Public)
def thesis_detail_public(request, pk):
    thesis = get_object_or_404(Thesis, pk=pk, status="approved")
    return render(request, "thesis/detail_public.html", {"thesis": thesis})



# Thesis Detail API (Logs Activity)
def thesis_detail_api(request, pk):
    thesis = get_object_or_404(Thesis, pk=pk, status="approved")

    if request.user.is_authenticated:
        RecentActivity.objects.create(user=request.user, thesis=thesis)

    data = {
        "id": thesis.id,
        "title": thesis.title,
        "program": thesis.program.name if thesis.program else None,
        "year": thesis.year,
        "author": thesis.author,
        "abstract": thesis.abstract,
    }
    return JsonResponse(data)


# Public Search
@require_GET
def thesis_search(request):
    query = request.GET.get("q", "")
    filter_years = request.GET.getlist("years")
    filter_departments = request.GET.getlist("departments")
    results = []

    queryset = Thesis.objects.filter(status="approved", is_archived=False)

    if filter_years:
        year_q = Q()
        for yr in filter_years:
            if "-" in yr:
                start, end = yr.split("-")
                if start.isdigit() and end.isdigit():
                    year_q |= Q(year__gte=int(start), year__lte=int(end))
            elif yr.isdigit():
                year_q |= Q(year=int(yr))
        queryset = queryset.filter(year_q)


    if filter_departments:
        queryset = queryset.filter(program__name__in=filter_departments)

    if query:
        qs_list = list(queryset)
        documents = [t.abstract for t in qs_list]
        if documents:
            vectorizer = TfidfVectorizer(tokenizer=stem_tokenizer)
            tfidf_matrix = vectorizer.fit_transform(documents + [query])
            cosine_sim = cosine_similarity(tfidf_matrix[-1], tfidf_matrix[:-1]).flatten()
            ranked_indices = np.argsort(-cosine_sim)[:10]

            for idx in ranked_indices:
                thesis = qs_list[int(idx)]
                score = cosine_sim[idx]
                if score <= 0:
                    continue
                sentences = thesis.abstract.split(".")
                preview = ". ".join(sentences[:2]) + "." if len(sentences) > 2 else thesis.abstract
                results.append({
                    "obj": thesis,
                    "similarity": round(float(score), 3),
                    "preview": preview
                })

    paginator = Paginator(results, 5)
    page_number = request.GET.get("page")
    results_page = paginator.get_page(page_number)

    ranges = [
        ("2021–2025", 2021, 2025),
        ("2016–2020", 2016, 2020),
        ("2011–2015", 2011, 2015),
        ("2006–2010", 2006, 2010),
        ("2001–2005", 2001, 2005),
    ]
    year_range_counts = []
    for label, start, end in ranges:
        count = Thesis.objects.filter(status="approved", is_archived=False, year__gte=start, year__lte=end).count()
        year_range_counts.append({"label": label, "value": f"{start}-{end}", "count": count})

    department_counts = (
        Thesis.objects.filter(status="approved", is_archived=False)
        .values("program__name")
        .annotate(count=Count("id"))
        .order_by("program__name")
    )

    return render(request, "thesis/detail_public.html", {
        "query": query,
        "results": results_page,
        "filtered_theses": queryset,
        "year_range_counts": year_range_counts,
        "department_counts": department_counts,
        "selected_years": filter_years,
        "selected_departments": filter_departments,
        "search_action": reverse("thesis:search_thesis"),
    })

@check_approval
@student_required
@require_GET
def thesis_search_private(request):
    query = request.GET.get("q", "")
    filter_years = request.GET.getlist("years")
    filter_departments = request.GET.getlist("departments")

    queryset = Thesis.objects.filter(status="approved", is_archived=False)

    if filter_years:
        year_q = Q()
        for yr in filter_years:
            if "-" in yr:
                start, end = yr.split("-")
                if start.isdigit() and end.isdigit():
                    year_q |= Q(year__gte=int(start), year__lte=int(end))
            elif yr.isdigit():
                year_q |= Q(year=int(yr))
        queryset = queryset.filter(year_q)

    if filter_departments:
        queryset = queryset.filter(program__name__in=filter_departments)

    if query:
        qs_list = list(queryset)
        documents = [t.abstract for t in qs_list]
        if documents:
            vectorizer = TfidfVectorizer(tokenizer=stem_tokenizer)
            tfidf_matrix = vectorizer.fit_transform(documents + [query])
            cosine_sim = cosine_similarity(tfidf_matrix[-1], tfidf_matrix[:-1]).flatten()
            ranked_indices = np.argsort(-cosine_sim)[:10]
            queryset = [qs_list[int(idx)] for idx in ranked_indices]

    paginator = Paginator(queryset, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    ranges = [
        ("2021–2025", 2021, 2025),
        ("2016–2020", 2016, 2020),
        ("2011–2015", 2011, 2015),
        ("2006–2010", 2006, 2010),
        ("2001–2005", 2001, 2005),
    ]
    year_range_counts = []
    for label, start, end in ranges:
        count = Thesis.objects.filter(status="approved", is_archived=False, year__gte=start, year__lte=end).count()
        year_range_counts.append({"label": label, "value": f"{start}-{end}", "count": count})

    department_counts = (
        Thesis.objects.filter(status="approved", is_archived=False)
        .values("program__name")
        .annotate(count=Count("id"))
        .order_by("program__name")
    )

    return render(request, "thesis/home_private.html", {
        "query": query,
        "page_obj": page_obj,
        "year_range_counts": year_range_counts,
        "department_counts": department_counts,
        "selected_years": filter_years,
        "selected_departments": filter_departments,
        "search_action": reverse("thesis:search_thesis_private"),
    })


@login_required
@require_GET
def toggle_favorite(request, pk):
    thesis = get_object_or_404(Thesis, pk=pk, status="approved")

    if request.user in thesis.favorited_by.all():
        thesis.favorited_by.remove(request.user)
        return JsonResponse({"status": "removed"})
    else:
        thesis.favorited_by.add(request.user)
        return JsonResponse({"status": "added"})


@login_required
def favorites_list(request):
    favorites_qs = request.user.favorite_theses.all()
    paginator = Paginator(favorites_qs, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, "thesis/favorites.html", {"page_obj": page_obj})


@login_required
@require_POST
def add_favorite(request):
    try:
        data = json.loads(request.body)
        thesis_id = data.get("thesis_id")
        thesis = get_object_or_404(Thesis, pk=thesis_id)
        request.user.favorite_theses.add(thesis)
        return JsonResponse({"success": True})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=400)


@login_required
@require_POST
def remove_favorite(request):
    try:
        data = json.loads(request.body)
        thesis_id = data.get("thesis_id")
        thesis = get_object_or_404(Thesis, pk=thesis_id)
        request.user.favorite_theses.remove(thesis)
        return JsonResponse({"success": True})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=400)


@login_required
def is_favorite(request, pk):
    thesis = get_object_or_404(Thesis, pk=pk, status="approved")
    return JsonResponse({"is_fav": thesis in request.user.favorite_theses.all()})
