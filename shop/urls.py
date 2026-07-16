from django.urls import path
from . import views

app_name = 'shop'

urlpatterns = [
    path('', views.RestaurantListView.as_view(), name='restaurant_list'),
    path('restaurant/<int:pk>/', views.RestaurantDetailView.as_view(), name='restaurant_detail'),
    path('menu/<int:pk>/', views.MenuItemDetailView.as_view(), name='menu_item_detail'),
    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/add/<int:menu_item_id>/', views.cart_add, name='cart_add'),
    path('cart/decrement/<int:menu_item_id>/', views.cart_decrement, name='cart_decrement'),
    path('cart/remove/<int:menu_item_id>/', views.cart_remove, name='cart_remove'),
    path('signup/', views.SignUpView.as_view(), name='signup'),
    path('checkout/', views.checkout, name='checkout'),
    path('order/complete/<int:order_id>/', views.order_complete, name='order_complete'),
    path('order/<int:order_id>/payment/', views.payment, name='payment'),
]