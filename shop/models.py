from django.db import models
from django.conf import settings

class Restaurant(models.Model):
    """レストラン(お店)"""
    name = models.CharField('店名', max_length=100)
    description = models.TextField('説明', blank=True)
    image = models.ImageField('店舗画像', upload_to='restaurants/', blank=True, null=True)
    created_at = models.DateTimeField('登録日時', auto_now_add=True)

    def __str__(self):
        return self.name


class MenuItem(models.Model):
    """メニュー(料理)"""
    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.CASCADE,
        related_name='menu_items',
        verbose_name='レストラン',
    )
    name = models.CharField('商品名', max_length=100)
    description = models.TextField('説明', blank=True)
    price = models.PositiveIntegerField('価格(円)')
    image = models.ImageField('商品画像', upload_to='menu_items/', blank=True, null=True)
    is_available = models.BooleanField('販売中', default=True)
    created_at = models.DateTimeField('登録日時', auto_now_add=True)

    def __str__(self):
        return f'{self.name}（{self.restaurant.name}）'


class Order(models.Model):
    """注文（伝票）"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name='注文者',
    )
    address = models.CharField('お届け先住所', max_length=255)
    phone = models.CharField('電話番号', max_length=20)
    note = models.TextField('備考', blank=True)
    paid = models.BooleanField('支払い済み', default=False)
    created_at = models.DateTimeField('注文日時', auto_now_add=True)

    def __str__(self):
        return f'注文 #{self.id}'

    def get_total_price(self):
        """注文全体の合計金額"""
        return sum(item.get_cost() for item in self.items.all())


class OrderItem(models.Model):
    """注文の明細（1商品ぶん）"""
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='注文',
    )
    menu_item = models.ForeignKey(
        MenuItem,
        on_delete=models.PROTECT,
        verbose_name='商品',
    )
    price = models.PositiveIntegerField('購入時の価格')
    quantity = models.PositiveIntegerField('数量', default=1)

    def __str__(self):
        return f'{self.menu_item.name} × {self.quantity}'

    def get_cost(self):
        """この明細の小計"""
        return self.price * self.quantity
