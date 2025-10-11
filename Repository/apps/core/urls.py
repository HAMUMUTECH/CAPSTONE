from django.urls import path
from . import views

urlpatterns = [
    path("", views.landing_view, name="landing"),
    path("home/private/", views.home_view, name="home_view"),
    path("about/", views.aboutus_view, name="aboutus"),  
    
    path("activity/recent/", views.recent_activity, name="recent_activity"),
    
]