from django.urls import path

from . import views

app_name = 'books'

urlpatterns = [
    path('', views.book_list, name='book_list'),
    path('books/create/', views.book_create, name='book_create'),
    path('books/<int:pk>/', views.book_detail, name='book_detail'),
    path('books/<int:pk>/edit/', views.book_update, name='book_update'),
    path('books/<int:pk>/availability/', views.book_update_availability, name='book_update_availability'),
    path('books/<int:pk>/delete/', views.book_delete, name='book_delete'),
    path('requests/', views.my_requests, name='my_requests'),
]
