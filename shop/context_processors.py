from .cart import Cart


def cart(request):
    """全テンプレートで {{ cart }} を使えるようにする（ヘッダーの個数バッジ用）"""
    return {'cart': Cart(request)}
