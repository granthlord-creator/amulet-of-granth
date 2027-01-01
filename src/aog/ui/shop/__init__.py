"""
Classes or Structs:
    None

Purpose:
    This package holds the window of a shop.
    The player sees all goods, their prices and what they would change at once.
    Nothing can be bought by accident.

Description:
    ShopView draws the window and remembers the chosen place on the shelf.
    GoodsLines writes the text about one piece.
    Both run on the main thread and never change the world.
"""

from aog.ui.shop.goods_lines import GoodsLines
from aog.ui.shop.shop_view import ShopView

__all__ = ["GoodsLines", "ShopView"]
