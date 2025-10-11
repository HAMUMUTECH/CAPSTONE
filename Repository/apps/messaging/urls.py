from django.urls import path
from . import views

app_name = 'messaging'
urlpatterns = [
    path('send/', views.send_request_view, name='send_request'),
    path('', views.request_list_view, name='request_list'),  # list user's requests
]
