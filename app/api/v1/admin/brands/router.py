from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query 
from fastapi import Path, status

from sqlmodel.ext.asyncio.session import AsyncSession

from app.api.v1.admin.articles.schemas import ArticleResponse

from app.api.v1.admin.brands.schemas import BrandCreate, BrandResponse
from app.models.users import User

from .services import BrandService

from app.core.db import get_session
from app.core.exceptions import BrandExistsException, BrandNotFound

from app.utils.permission import it_support_specialist


router = APIRouter()


@router.post('/insert', response_model=BrandResponse, status_code=status.HTTP_201_CREATED)
async def insert_brand(
    data: BrandCreate,
    current: User = it_support_specialist,
    db: AsyncSession = Depends(get_session)
) -> BrandResponse:
    service = BrandService(db=db)
    try:
        return await service.insert_brand(data=data, user_id=current.id)

    except BrandExistsException:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='No se pudo añadir la marca'
        )


@router.put('/update/{brand_id}', response_model=BrandResponse, status_code=status.HTTP_200_OK)
async def update_brand(
    brand_id: int,
    data: BrandCreate,
    current: User = it_support_specialist,
    db: AsyncSession = Depends(get_session)
) -> BrandResponse:
    service = BrandService(db=db)
    try:
        return await service.update_brand(
            data=data, 
            brand_id=brand_id,
            user_id=current.id
        )

    except (BrandExistsException, BrandNotFound):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='No se pudo actualizar la marca'
        )


@router.get(
    '/{brand_id}/brands', 
    response_model=list[ArticleResponse],
    status_code=status.HTTP_200_OK
)
async def get_articles_by_brand(  
    brand_id: int = Path(
        ..., 
        ge=1,
        description='Identificador entero de la marca, debe ser mayor o igual a 1',
        examples=[1]
    ),  
    db: AsyncSession = Depends(get_session)
) -> list[ArticleResponse]:
    brand_service = BrandService(db=db)

    try:
        return await brand_service.get_articles_by_brand(
            brand_id=brand_id
        )
    except BrandNotFound:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Marca no encontrada'
        ) 


@router.get(
    '/all', 
    response_model=list[BrandResponse],
    status_code=status.HTTP_200_OK
)
async def get_all(     
    db: AsyncSession = Depends(get_session)
) -> list[BrandResponse]:
    brand_service = BrandService(db=db)

    return await brand_service.get_all()


@router.get(
    '', 
    response_model=list[BrandResponse],
    status_code=status.HTTP_200_OK
)
async def get_all_brands(     
    page_size: int = Query(default=10, ge=1, le=50),
    page: int = Query(default=1, ge=1),  
    name: str | None = Query(default=None, min_length=2, max_length=50),       
    sort_by: Literal['id', 'name'] = Query(
        default='id', 
        description='Campo por el cual ordenar'
    ),    
    sort_order: Literal['asc', 'desc'] = Query(
        default='asc', 
        description='Dirección del ordenamiento: asc o desc'
    ),
    db: AsyncSession = Depends(get_session)
) -> list[BrandResponse]:
    brand_service = BrandService(db=db)
    return await brand_service.get_all_pagination(
        page_size=page_size,
        page=page,
        name=name,
        sort_by=sort_by,       
        sort_order=sort_order
    )