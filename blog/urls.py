from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from django.contrib import admin


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.post_list, name='post_list'),
    path('accounts/login/', auth_views.LoginView.as_view(), name='login'),
    path('create/', views.create_post, name='create_post'),
    path('edit/<slug:slug>/', views.edit_post, name='edit_post'),
    path('delete/<slug:slug>/', views.delete_post, name='delete_post'),
    path('post/<slug:slug>/', views.post_detail, name='post_detail'),
    path('comment/<int:comment_id>/delete/', views.delete_comment, name='delete_comment'),
    path('ajax/comment/<int:comment_id>/delete/', views.ajax_delete_comment, name='ajax_delete_comment'),
    path('generate-comment/', views.generate_comment, name='generate_comment'),
]