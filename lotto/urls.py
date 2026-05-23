from django.urls import path
from . import views

app_name = 'lotto'
urlpatterns = [
    path('', views.index, name='index'),
    path('buy/', views.buy_ticket, name='buy'),
    path('my-tickets/', views.my_tickets, name='my_tickets'),
    path('results/', views.results, name='results'),
    path('results/<int:round_number>/', views.result_detail, name='result_detail'),
    path('admin/create-round/', views.admin_create_round, name='admin_create_round'),
    path('admin/draw/', views.admin_draw, name='admin_draw'),
    path('admin/sales/', views.admin_sales, name='admin_sales'),
]
