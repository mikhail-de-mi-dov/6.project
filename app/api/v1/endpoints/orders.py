from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.order import OrderItemAddRequest, OrderItemUpdateResponse
from app.services.order_service import OrderService

router = APIRouter()


@router.post(
    "/add-item",
    response_model=OrderItemUpdateResponse,
    status_code=status.HTTP_200_OK,
    summary="Добавить товар в заказ",
    description="""
    Добавляет товар в заказ. Если товар уже присутствует в заказе,
    его количество увеличивается на указанное значение.
    
    **Бизнес-логика:**
    - Проверяет наличие товара на складе
    - Если товар уже есть в заказе - увеличивает количество
    - Если товара нет - создает новую позицию
    - Использует транзакцию для атомарности операции
    
    **Ошибки:**
    - 404: Заказ или номенклатура не найдены
    - 400: Недостаточно товара на складе или другая бизнес-ошибка
    """
)
async def add_item_to_order(
    request: OrderItemAddRequest,
    db: Session = Depends(get_db)
) -> OrderItemUpdateResponse:
    """Добавление товара в заказ"""
    return OrderService.add_item_to_order(
        db=db,
        order_id=request.order_id,
        nomenclature_id=request.nomenclature_id,
        quantity=request.quantity
    )
