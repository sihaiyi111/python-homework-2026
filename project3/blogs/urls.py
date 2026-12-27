from django.urls import path
from . import views
app_name = 'blogs'
urlpatterns = [path('', views.home, name='home'), path('index.html', views.home), path('work.html', views.work, name='work'), path('posts/new/', views.new_post, name='new'), path('posts/<int:pk>/', views.detail, name='detail'), path('posts/<int:pk>/edit/', views.edit_post, name='edit')]

urlpatterns.append(path('images/', views.upload_image, name='upload_image'))
