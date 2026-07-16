from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.utils.http import url_has_allowed_host_and_scheme
from django.http import JsonResponse
from .models import Restaurant, MenuItem, Order, OrderItem
from .cart import Cart
from .forms import OrderCreateForm


def _is_ajax(request):
    """JavaScriptのfetchから来たリクエストか判定する"""
    return request.headers.get('x-requested-with') == 'XMLHttpRequest'


def _cart_response(request, cart, item):
    """AJAXならJSON、通常アクセスならリダイレクトを返す"""
    if _is_ajax(request):
        entry = cart.cart.get(str(item.id))
        quantity = entry['quantity'] if entry else 0
        return JsonResponse({
            'quantity': quantity,                    # この商品の新しい個数
            'item_total': item.price * quantity,     # この商品の小計
            'cart_total': cart.get_total_price(),    # カート全体の合計
            'cart_count': len(cart),                 # カートの総個数
            'removed': quantity == 0,                # 0になって消えたか
        })
    # JavaScriptが無い環境向けのフォールバック（従来どおりページ遷移）
    next_url = request.POST.get('next')
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect('shop:cart_detail')


class RestaurantListView(ListView):
    model = Restaurant
    template_name = 'shop/restaurant_list.html'
    context_object_name = 'restaurants'

class RestaurantDetailView(DetailView):
    model = Restaurant
    template_name = 'shop/restaurant_detail.html'
    context_object_name = 'restaurant'


class MenuItemDetailView(DetailView):
    model = MenuItem
    template_name = 'shop/menu_item_detail.html'
    context_object_name = 'item'

    def get_context_data(self, **kwargs):
        """この商品が今カートに何個入っているかを渡す"""
        context = super().get_context_data(**kwargs)
        cart = Cart(self.request)
        entry = cart.cart.get(str(self.object.id))
        context['item'].cart_quantity = entry['quantity'] if entry else 0
        return context



def cart_add(request, menu_item_id):
    """商品をカートに追加（個数指定あり）"""
    cart = Cart(request)
    item = get_object_or_404(MenuItem, id=menu_item_id)
    quantity = int(request.POST.get('quantity', 1))   # フォームの個数（無ければ1）
    cart.add(menu_item=item, quantity=quantity)
    return _cart_response(request, cart, item)

def cart_decrement(request, menu_item_id):
    """カート内の商品を1つ減らす"""
    cart = Cart(request)
    item = get_object_or_404(MenuItem, id=menu_item_id)
    cart.decrement(item)
    return _cart_response(request, cart, item)

def cart_remove(request, menu_item_id):
    """商品をカートから削除"""
    cart = Cart(request)
    item = get_object_or_404(MenuItem, id=menu_item_id)
    cart.remove(item)
    return _cart_response(request, cart, item)

def cart_detail(request):
    """カートの中身を表示する"""
    cart = Cart(request)
    return render(request, 'shop/cart_detail.html', {'cart': cart})

class SignUpView(CreateView):
    """会員登録"""
    form_class = UserCreationForm
    template_name = 'registration/signup.html'
    success_url = reverse_lazy('login')   # 登録できたらログイン画面へ

@login_required
def checkout(request):
    """注文確定（ログイン必須）"""
    cart = Cart(request)
    if len(cart) == 0:
        return redirect('shop:cart_detail')   # カートが空なら戻す

    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)    # まだDBに保存しない
            order.user = request.user          # 注文者を今のログインユーザーに
            order.save()                       # ここで保存
            # カートの中身を注文明細にコピー
            for entry in cart:
                OrderItem.objects.create(
                    order=order,
                    menu_item=entry['item'],
                    price=entry['item'].price,   # ★注文時の価格をコピー
                    quantity=entry['quantity'],
                )
            # 決済ページに飛ばす
            cart.clear()
            return redirect('shop:payment', order_id=order.id)

    else:
        form = OrderCreateForm()

    return render(request, 'shop/checkout.html', {'cart': cart, 'form': form})


@login_required
def order_complete(request, order_id):
    """注文完了画面"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'shop/order_complete.html', {'order': order})

@login_required
def payment(request, order_id):
    """ダミー決済ページ"""
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if order.paid:
        # すでに支払い済みなら完了ページへ
        return redirect('shop:order_complete', order_id=order.id)

    if request.method == 'POST':
        # ★ダミー決済：本来はここでStripe等に問い合わせるが、今回は無条件で成功扱い
        order.paid = True
        order.save()
        return redirect('shop:order_complete', order_id=order.id)

    return render(request, 'shop/payment.html', {'order': order})
