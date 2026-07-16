from django.conf import settings
from .models import MenuItem


class Cart:
    def __init__(self, request):
        """カートを初期化する（セッションから取り出す or 新規作成）"""
        self.session = request.session
        cart = self.session.get(settings.CART_SESSION_ID)
        if not cart:
            # まだカートが無ければ、空の辞書を作る
            cart = self.session[settings.CART_SESSION_ID] = {}
        self.cart = cart

    def add(self, menu_item, quantity=1):
        """商品をカートに追加する（既にあれば個数を増やす）"""
        item_id = str(menu_item.id)   # セッションのキーは文字列にする決まり
        if item_id not in self.cart:
            self.cart[item_id] = {'quantity': 0}
        self.cart[item_id]['quantity'] += quantity
        self.save()

    def decrement(self, menu_item):
        """商品の個数を1つ減らす（0になったらカートから消す）"""
        item_id = str(menu_item.id)
        if item_id in self.cart:
            self.cart[item_id]['quantity'] -= 1
            if self.cart[item_id]['quantity'] <= 0:
                del self.cart[item_id]
            self.save()

    def remove(self, menu_item):
        """商品をカートから取り除く"""
        item_id = str(menu_item.id)
        if item_id in self.cart:
            del self.cart[item_id]
            self.save()

    def save(self):
        """セッションを『変更あり』とマークして保存させる"""
        self.session.modified = True

    def __iter__(self):
        """for文で回したとき、1商品ずつ（中身付きで）返す"""
        item_ids = self.cart.keys()
        items = MenuItem.objects.filter(id__in=item_ids)
        cart = self.cart.copy()
        for item in items:
            cart[str(item.id)]['item'] = item   # DBから取った商品本体をセット
        for entry in cart.values():
            entry['total_price'] = entry['item'].price * entry['quantity']
            yield entry

    def __len__(self):
        """カートの合計個数（バッジ表示などに使う）"""
        return sum(entry['quantity'] for entry in self.cart.values())

    def get_total_price(self):
        """カート全体の合計金額"""
        total = 0
        for item in MenuItem.objects.filter(id__in=self.cart.keys()):
            total += item.price * self.cart[str(item.id)]['quantity']
        return total

    def clear(self):
        """カートを空にする（注文完了後などに使う）"""
        del self.session[settings.CART_SESSION_ID]
        self.save()
