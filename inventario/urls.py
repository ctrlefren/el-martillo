from django.urls import path
from . import views

urlpatterns = [
    # Productos
    path('', views.ProductoListView.as_view(), name='lista_productos'),
    path('nuevo/', views.ProductoCreateView.as_view(), name='crear_producto'),
    path('<int:pk>/editar/', views.ProductoUpdateView.as_view(), name='editar_producto'),
    path('<int:pk>/eliminar/', views.ProductoDeleteView.as_view(), name='eliminar_producto'),

    # Clientes
    path('clientes/', views.ClienteListView.as_view(), name='lista_clientes'),
    path('clientes/nuevo/', views.ClienteCreateView.as_view(), name='crear_cliente'),
    path('clientes/<int:pk>/editar/', views.ClienteUpdateView.as_view(), name='editar_cliente'),
    path('clientes/<int:pk>/eliminar/', views.ClienteDeleteView.as_view(), name='eliminar_cliente'),
]