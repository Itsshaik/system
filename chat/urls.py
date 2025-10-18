from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('', views.index, name='index'),
    path('room/<str:username>/', views.chat_room, name='chat_room'),
    path('api/upload-keys/', views.upload_keys, name='upload_keys'),
    path('api/prekey-bundle/<str:username>/', views.get_prekey_bundle, name='get_prekey_bundle'),
]
