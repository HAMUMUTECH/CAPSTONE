from django.shortcuts import render
from apps.thesis.models import Thesis
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from django.db.models import Count, Q
from django.urls import reverse
from django.db.models import Count 
from django.template.loader import render_to_string
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from .models import RecentActivity
from django.db.models import Count

def landing_view(request):
    query = request.GET.get("q", "").strip()

    # all approved theses
    all_theses_qs = Thesis.objects.filter(status="approved").select_related("program")

    # recently added (latest 10)
    recent_theses = all_theses_qs.order_by("-date_created")[:10]

    results = []
    if query:
        documents = [t.abstract or "" for t in all_theses_qs]
        if documents:
            vectorizer = TfidfVectorizer(stop_words="english")
            tfidf_matrix = vectorizer.fit_transform(documents + [query])
            cosine_sim = cosine_similarity(tfidf_matrix[-1], tfidf_matrix[:-1]).flatten()
            ranked_indices = np.argsort(-cosine_sim)[:10]

            for idx in ranked_indices:
                thesis = list(all_theses_qs)[int(idx)]
                score = float(cosine_sim[idx])

                # preview = first 2 sentences
                sentences = (thesis.abstract or "").split(".")
                preview = ". ".join(s.strip() for s in sentences[:2] if s.strip())
                if preview and not preview.endswith("."):
                    preview += "."

                results.append({
                    "obj": thesis,
                    "similarity": round(score, 3),
                    "preview": preview
                })

    return render(request, "core/landing.html", {
        "query": query,
        "results": results,
        "theses": recent_theses,  # ✅ recent list ipapasa sa template
    })

def home(request):
    theses_list = Thesis.objects.filter(status="approved").order_by("-date_created")  

    paginator = Paginator(theses_list, 5)  
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "core/home.html", {
        "page_obj": page_obj,
        "theses": page_obj.object_list,
    })
@login_required
def home_view(request):
    query = request.GET.get("q", "")
    filter_years = request.GET.getlist("years")
    filter_departments = request.GET.getlist("departments")

    queryset = Thesis.objects.filter(status="approved", is_archived=False)

    # filters ...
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
            vectorizer = TfidfVectorizer(stop_words="english")
            tfidf_matrix = vectorizer.fit_transform(documents + [query])
            cosine_sim = cosine_similarity(tfidf_matrix[-1], tfidf_matrix[:-1]).flatten()
            ranked_indices = np.argsort(-cosine_sim)[:10]
            queryset = [qs_list[int(idx)] for idx in ranked_indices]
    else:
        queryset = queryset.order_by("-date_created")

    # ✅ ADD PAGINATION dito
    paginator = Paginator(queryset, 5)  
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    # ✅ Ajax request? Return only results partial
    if request.headers.get("HX-Request") or request.headers.get("x-requested-with") == "XMLHttpRequest":
        html = render_to_string("core/_thesis_list.html", {"theses": page_obj}, request=request)
        return JsonResponse({"html": html})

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

    return render(request, "core/home.html", {
        "query": query,
        "page_obj": page_obj,           # ✅ para sa pagination buttons
        "theses": page_obj.object_list, # ✅ actual theses per page
        "year_range_counts": year_range_counts,
        "department_counts": department_counts,
        "selected_years": filter_years,
        "selected_departments": filter_departments,
        "search_action": reverse("home"),
    })


def aboutus_view(request):
    return render(request, "core/aboutus.html")




@login_required
def recent_activity(request):
    activities_qs = RecentActivity.objects.filter(user=request.user).select_related("thesis").order_by("-created_at")

    paginator = Paginator(activities_qs, 5)  # ✅ 5 activities per page
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "core/recent_activity_page.html", {"page_obj": page_obj})