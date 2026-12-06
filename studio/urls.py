from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='index'), name='logout'),
    path('profile/', views.profile, name='profile'),
    path('applications/create/', views.create_application, name='create_application'),
    path('applications/<int:pk>/delete/', views.delete_application, name='delete_application'),
    path('admin-panel/', views.admin_panel, name='admin_panel'),
    path('admin-panel/applications/<int:pk>/in-progress/', views.change_status_in_progress, name='status_in_progress'),
    path('admin-panel/applications/<int:pk>/completed/', views.change_status_completed, name='status_completed'),
    path('admin-panel/categories/add/', views.add_category, name='add_category'),
    path('admin-panel/categories/<int:pk>/delete/', views.delete_category, name='delete_category'),
]