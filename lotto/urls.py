from django.urls import path
from . import views

app_name = 'lotto'
urlpatterns = [
    path('', views.index, name='index'),
    path('buy/', views.buy_ticket, name='buy'),
    path('my-tickets/', views.my_tickets, name='my_tickets'),
]
