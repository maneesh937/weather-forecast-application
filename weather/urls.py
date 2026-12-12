from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('register/', views.register_view, name='register'),

    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='weather/login.html'
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

    path('history/', views.search_history, name='history'),

    path('delete-history/<int:id>/', views.delete_history, name='delete_history'),

    path('clear-history/', views.clear_history, name='clear_history'),

    path('dashboard/', views.dashboard, name='dashboard'),

    path('favorites/', views.favorites, name='favorites'),
    path('add-favorite/', views.add_favorite, name='add_favorite'),
    path('remove-favorite/<int:favorite_id>/', views.remove_favorite, name='remove_favorite'),
    path('compare/', views.compare_weather, name='compare_weather'),
    
]