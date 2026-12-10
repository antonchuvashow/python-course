"""ORM-модели проекта.

Импорт всех моделей здесь гарантирует, что они зарегистрированы в
``Base.metadata`` (нужно для автогенерации миграций и создания таблиц в тестах).
"""
from app.models.cart import CartItem
from app.models.category import Category
from app.models.product import Product
from app.models.promotion import Promotion
from app.models.review import Review
from app.models.user import ROLE_ADMIN, ROLE_USER, User

__all__ = [
    "CartItem",
    "Category",
    "Product",
    "Promotion",
    "Review",
    "User",
    "ROLE_ADMIN",
    "ROLE_USER",
]
