from __future__ import annotations

from typing import TYPE_CHECKING

from sqlmodel.ext.asyncio.session import AsyncSession

from app.api.v1.shop.articles.repository import ArticleRepository
from app.api.v1.admin.articles.schemas import UpdateStock
from app.models.items import InvoiceItem

from app.models.movements import GenericActivityLog

from app.enums.movements import MovementType, TargetType

from app.api.v1.admin.movements.repositoy import ActivityRepository
from app.core.exceptions import ArticleNotFound, InsufficientInventory 
from app.core.exceptions import PriceMismatch

from .repository import ItemRepository

if TYPE_CHECKING:
    from app.models.invoice import Invoice          
    from app.api.v1.shop.items.schemas import ItemCreate


class ItemsService:
    def __init__(self, db: AsyncSession):
        self.items_repo = ItemRepository(db=db)
        self.article_repo = ArticleRepository(db=db)
        self.activity_repo = ActivityRepository(db=db)

    async def insert_items(
        self,
        items: list[ItemCreate],
        invoice: Invoice,
        user_id: int,
    ) -> list[ItemCreate]:
        try:
            for item in items:
                article_db = await self.article_repo.get(
                    article_id=item.article_id
                )

                if not article_db:
                    raise ArticleNotFound()

                prev_stock = article_db.stock

                if article_db.stock < item.units:
                    raise InsufficientInventory()

                if article_db.price > item.price:
                    raise PriceMismatch()

                item_db = InvoiceItem(
                    invoice_id=invoice.id,
                    article_id=item.article_id,
                    detail=item.detail,
                    units=item.units,
                    price=item.price,
                    subtotal=item.subtotal,
                )

                await self.items_repo.create_item(item_db)

                rest_units = prev_stock - item.units

                data_article = UpdateStock(stock=rest_units)
                update_article = data_article.model_dump(
                    exclude_unset=True
                )

                if rest_units == 0:
                    update_article['status'] = 'unavailable'

                new_article = await self.article_repo.update(
                    article=article_db,
                    updates=update_article,
                )

                details = (
                    f'Se actualizó el stock artículo NRO. {item.article_id} '
                    f'de {prev_stock} a {new_article.stock} unidades'
                )
                if rest_units == 0:
                    details += ' y su estado pasó a unavailable'

                log_stock = GenericActivityLog(
                    user_id=user_id,
                    target_type=TargetType.ARTICLE.value,
                    target_id=str(item.article_id),
                    movement_type=MovementType.STOCK_CHANGE.value,
                    details=details,
                )
                await self.activity_repo.create_movement(log=log_stock)
            return items
        
        except Exception:
            raise