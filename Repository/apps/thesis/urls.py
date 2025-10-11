# apps/thesis/urls.py
from django.urls import path
from . import views
  
app_name = "thesis"

urlpatterns = [


    path("api/<int:pk>/", views.thesis_detail_api, name="thesis_detail_api"),
    path("detail/<int:pk>/", views.thesis_detail_public, name="thesis_detail_public"),

    # Public search blurred
    path("search/", views.thesis_search, name="search_thesis"),


    # priv no blur
    path("search/private/", views.thesis_search_private, name="search_thesis_private"),

    path("api/search/", views.thesis_search, name="thesis_search"),

    path("favorites/", views.favorites_list, name="favorites"),
    path("favorites/add/", views.add_favorite, name="add_favorite"),
    path("favorites/remove/", views.remove_favorite, name="remove_favorite"),
    path("<int:pk>/is_favorite/", views.is_favorite, name="is_favorite"),

    path("toggle-favorite/<int:pk>/", views.toggle_favorite, name="toggle_favorite"),
    
]
