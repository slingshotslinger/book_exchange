from django.urls import path

from . import views

app_name = 'accounts'

urlpatterns = [
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.HubLoginView.as_view(), name='login'),
    path('logout/', views.HubLogoutView.as_view(), name='logout'),
    path('profile/', views.profile_view, name='profile'),
]
