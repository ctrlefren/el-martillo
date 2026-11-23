from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from .models import Producto, Cliente
from .forms import ProductoForm, ClienteForm


class FormularioContextMixin:
    """Manda a las plantillas el título y a dónde regresar al cancelar."""
    titulo = ''
    volver_url = 'lista_productos'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo'] = self.titulo
        context['volver_url'] = self.volver_url
        return context


# ---------- PRODUCTOS ----------

class ProductoListView(ListView):
    model = Producto
    template_name = 'inventario/productos_lista.html'
    context_object_name = 'productos'
    paginate_by = 6

    def get_queryset(self):
        queryset = super().get_queryset().select_related('categoria')
        query = self.request.GET.get('q', '').strip()
        if query:
            queryset = queryset.filter(
                Q(nombre__icontains=query) |
                Q(codigo_barras__icontains=query) |
                Q(categoria__nombre__icontains=query)
            )
        return queryset

        def get_context_data(self, **kwargs):
            context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '').strip()
        if self.request.user.is_authenticated:
            context['productos_stock_bajo'] = Producto.objects.filter(stock__lte=5).count()
        return context

class ProductoCreateView(LoginRequiredMixin, SuccessMessageMixin, FormularioContextMixin, CreateView):
    model = Producto
    form_class = ProductoForm
    template_name = 'inventario/formulario.html'
    success_url = reverse_lazy('lista_productos')
    success_message = "¡Producto %(nombre)s registrado correctamente!"
    titulo = 'Nuevo Producto'

    def form_valid(self, form):
        response = super().form_valid(form)
        if self.object.stock_bajo:
            messages.warning(
                self.request,
                f"¡Atención! {self.object.nombre} tiene stock bajo ({self.object.stock} unidades)."
            )
        return response



class ProductoUpdateView(LoginRequiredMixin, FormularioContextMixin, UpdateView):
    model = Producto
    form_class = ProductoForm
    template_name = 'inventario/formulario.html'
    success_url = reverse_lazy('lista_productos')
    titulo = 'Editar Producto'

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.info(self.request, f"¡Precios/Stock de {self.object.nombre} actualizados!")
        if self.object.stock_bajo:
            messages.warning(
                self.request,
                f"¡Atención! {self.object.nombre} tiene stock bajo ({self.object.stock} unidades)."
            )
        return response


class ProductoDeleteView(LoginRequiredMixin, FormularioContextMixin, DeleteView):
    model = Producto
    template_name = 'inventario/confirmar_eliminar.html'
    context_object_name = 'objeto'
    success_url = reverse_lazy('lista_productos')
    titulo = 'producto'

    def form_valid(self, form):
        messages.warning(self.request, f"El producto {self.object.nombre} fue retirado del inventario.")
        return super().form_valid(form)


# ---------- CLIENTES (solo empleados) ----------

class ClienteListView(LoginRequiredMixin, ListView):
    model = Cliente
    template_name = 'inventario/clientes_lista.html'
    context_object_name = 'clientes'


class ClienteCreateView(LoginRequiredMixin, SuccessMessageMixin, FormularioContextMixin, CreateView):
    model = Cliente
    form_class = ClienteForm
    template_name = 'inventario/formulario.html'
    success_url = reverse_lazy('lista_clientes')
    success_message = "¡Cliente %(nombre)s registrado correctamente!"
    titulo = 'Nuevo Cliente'
    volver_url = 'lista_clientes'


class ClienteUpdateView(LoginRequiredMixin, FormularioContextMixin, UpdateView):
    model = Cliente
    form_class = ClienteForm
    template_name = 'inventario/formulario.html'
    success_url = reverse_lazy('lista_clientes')
    titulo = 'Editar Cliente'
    volver_url = 'lista_clientes'

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.info(self.request, f"¡Datos de {self.object.nombre} actualizados!")
        return response


class ClienteDeleteView(LoginRequiredMixin, FormularioContextMixin, DeleteView):
    model = Cliente
    template_name = 'inventario/confirmar_eliminar.html'
    context_object_name = 'objeto'
    success_url = reverse_lazy('lista_clientes')
    titulo = 'cliente'
    volver_url = 'lista_clientes'

    def form_valid(self, form):
        messages.warning(self.request, f"El cliente {self.object.nombre} fue eliminado.")
        return super().form_valid(form)