from typing import Dict

from sqlmodel import asc, desc, func, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.categories import Category

class CategoryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db


    async def get(self, category_id: int) -> Category | None:
        return await self.db.get(Category, category_id)


    async def get_all(self) -> list[Category]:
        result = await self.db.exec(select(Category))
        return result.all()


    async def count_all(
        self, 
        name: str | None = None,              
    ) -> int:        
        query = select(func.count()).select_from(Category)  
            
        if name:
            query = query.where(Category.name.ilike(f'%{name}%'))
             
        result = await self.db.exec(query)
        return result.first() or 0


    async def get_all_pagination(
        self, 
        page_size: int, 
        offset: int, 
        name: str | None = None,                  
        sort_by: str = 'id',
        sort_order: str = 'asc'
        ) -> list[Category]:
            query = select(Category)
    
            if name:  
                query = query.where(Category.name.ilike(f'%{name}%'))                             
            
            allowed_columns = {
                'id': Category.id,
                'title': Category.name            
            }
            
            # Selecciona la columna o usa 'id' por defecto si mandan un campo inválido
            column_to_sort = allowed_columns.get(sort_by, Category.id)
            
            # Aplicar ordenamiento ASC o DESC
            if sort_order.lower() == 'desc':
                query = query.order_by(desc(column_to_sort))
            else:
                query = query.order_by(asc(column_to_sort))
                
            # Aplicar paginación al final
            query = query.offset(offset).limit(page_size)
            
            result = await self.db.exec(query)
            return result.all()


    async def get_category_by_name(self, name: str) -> Category:
        result = await self.db.exec(select(Category).where(
            Category.name == name)
        )        
        return result.one_or_none()


    async def get_category_by_slug(self, slug: str) -> Category:
        result = await self.db.exec(select(Category).where(
            Category.slug == slug)
        )        
        return result.one_or_none()


    async def create(self, data: Category) -> Category:
        self.db.add(data)
        await self.db.flush()
        return data


    async def update(self, category: Category, updates: Dict[str, str]) -> Category:
        for key, value in updates.items():
            setattr(category, key, value)
        
        self.db.add(category)
        return category