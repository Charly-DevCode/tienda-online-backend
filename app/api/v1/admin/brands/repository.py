from typing import Dict

from sqlmodel import asc, desc, func, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.brands import Brand

class BrandRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, brand_id: int) -> Brand | None:
        return await self.db.get(Brand, brand_id)


    async def get_brand_by_name(self, name: str) -> Brand:
        result = await self.db.exec(select(Brand).where(
            Brand.name == name)
        )        
        return result.one_or_none()


    async def get_all(self) -> list[Brand]:
        result = await self.db.exec(select(Brand))
        return result.all()


    async def count_all(
        self, 
        name: str | None = None,              
    ) -> int:        
        query = select(func.count()).select_from(Brand)  
                
        if name:
            query = query.where(Brand.name.ilike(f'%{name}%'))
                 
        result = await self.db.exec(query)
        return result.first() or 0
    
    
    async def get_all_pagination(
        self, 
        page_size: int, 
        offset: int, 
        name: str | None = None,                  
        sort_by: str = 'id',
        sort_order: str = 'asc'
    ) -> list[Brand]:
            query = select(Brand)
        
            if name:  
                query = query.where(Brand.name.ilike(f'%{name}%'))                             
                
            allowed_columns = {
                'id': Brand.id,
                'title': Brand.name            
            }
                
            # Selecciona la columna o usa 'id' por defecto si mandan un campo inválido
            column_to_sort = allowed_columns.get(sort_by, Brand.id)
                
            # Aplicar ordenamiento ASC o DESC
            if sort_order.lower() == 'desc':
                query = query.order_by(desc(column_to_sort))
            else:
                query = query.order_by(asc(column_to_sort))
                    
            # Aplicar paginación al final
            query = query.offset(offset).limit(page_size)
                
            result = await self.db.exec(query)
            return result.all()


    async def create(self, data: Brand) -> Brand:
        self.db.add(data)
        await self.db.flush()
        return data
    
    
    async def update(self, brand: Brand, updates: Dict[str, str]) -> Brand:
        for key, value in updates.items():
            setattr(brand, key, value)
            
        self.db.add(brand)
        return brand