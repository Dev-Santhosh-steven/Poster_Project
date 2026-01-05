from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

app_name = 'posters'

urlpatterns = [
    path('', views.poster_list, name='poster_list'),
    path('poster/<int:pk>/', views.poster_detail, name='poster_detail'),
    path('create/', views.poster_create, name='poster_create'),
    path('register/', views.register, name='register'),
    path('upload_csv/', views.upload_csv, name='upload_csv'),
    path('select_poster/', views.select_poster, name='select_poster'),
    path('whatsapp-webhook/', views.whatsapp_webhook, name='whatsapp_webhook'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('products/add', views.add_product, name='add_product'),

]
