from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError
from uuid import UUID
import logging

from app.models.order import Order, OrderItem
from app.models.nomenclature import Nomenclature
from app.core.exceptions import NotFoundError, BusinessLogicError
from app.schemas.order import OrderItemResponse, OrderItemUpdateResponse

logger = logging.getLogger(__name__)


class OrderService:
    
    @staticmethod
    def add_item_to_order(
        db: Session,
        order_id: UUID,
        nomenclature_id: UUID,
            quantity: int
    ) -> OrderItemUpdateResponse:
        if quantity < 0:
            raise BusinessLogicError("Количество товара не может быть отрицательным")
        
        MAX_QUANTITY = 1000
        if quantity > MAX_QUANTITY:
            raise BusinessLogicError(f"Количество товара не может превышать {MAX_QUANTITY}")
        
        try:
            order = db.query(Order).filter(Order.id == order_id).first()
            if not order:
                raise NotFoundError(f"Заказ с ID {order_id} не найден")
            
            if order.status in ('cancelled', 'completed'):
                raise BusinessLogicError(
                    f"Невозможно добавить товар в заказ со статусом '{order.status}'. "
                    f"Добавление возможно только в заказы со статусами 'pending' или 'confirmed'"
                )
            
            nomenclature_locked = db.query(Nomenclature).filter(
                Nomenclature.id == nomenclature_id
            ).with_for_update().first()
            
            if not nomenclature_locked:
                raise NotFoundError(f"Номенклатура с ID {nomenclature_id} не найдена")
            
            if not nomenclature_locked.is_active:
                raise BusinessLogicError(
                    f"Товар {nomenclature_locked.name} неактивен и не может быть добавлен в заказ"
                )
            
            existing_item = db.query(OrderItem).filter(
                OrderItem.order_id == order_id,
                OrderItem.nomenclature_id == nomenclature_id
            ).first()
            
            current_quantity_in_order = existing_item.quantity if existing_item else 0
            total_needed = current_quantity_in_order + quantity
            
            if total_needed > MAX_QUANTITY:
                raise BusinessLogicError(
                    f"Общее количество товара в заказе не может превышать {MAX_QUANTITY}. "
                    f"Текущее количество: {current_quantity_in_order}, "
                    f"добавляемое: {quantity}"
                )
            
            if nomenclature_locked.quantity < total_needed:
                available = nomenclature_locked.quantity - current_quantity_in_order
                raise BusinessLogicError(
                    f"Недостаточно товара на складе. "
                    f"Требуется: {quantity}, доступно: {max(0, available)}, "
                    f"в наличии: {nomenclature_locked.quantity}"
                )
            
            if existing_item:
                logger.debug(
                    f"Обновление позиции заказа: order_id={order_id}, "
                    f"nomenclature_id={nomenclature_id}, "
                    f"старое количество={existing_item.quantity}, "
                    f"новое количество={total_needed}"
                )
                
                existing_item.quantity = total_needed
                existing_item.price = nomenclature_locked.price 
                db.flush()  
                
                order_item = existing_item
                
                message = "Количество товара в заказе обновлено"
            else:
                logger.debug(
                    f"Добавление новой позиции в заказ: order_id={order_id}, "
                    f"nomenclature_id={nomenclature_id}, quantity={quantity}"
                )
                
                order_item = OrderItem(
                    order_id=order_id,
                    nomenclature_id=nomenclature_id,
                    quantity=quantity,
                    price=nomenclature_locked.price
                )
                db.add(order_item)
                db.flush() 
                
                message = "Товар успешно добавлен в заказ"
            
            db.refresh(order)
            
            try:
                db.commit()
            except SQLAlchemyError as commit_error:
                db.rollback()
                logger.error(f"Ошибка при коммите транзакции: {commit_error}", exc_info=True)
                raise BusinessLogicError("Ошибка при сохранении данных заказа. Попробуйте позже.")
            
            response = OrderItemUpdateResponse(
                message=message,
                order_item=OrderItemResponse(
                    id=order_item.id,
                    order_id=order_item.order_id,
                    nomenclature_id=order_item.nomenclature_id,
                    nomenclature_name=nomenclature_locked.name,
                    quantity=int(order_item.quantity),
                    price=float(order_item.price),
                    total=float(order_item.quantity * order_item.price)
                ),
                order_total=float(order.total_amount)
            )
            
            logger.debug(
                f"Успешно обработан запрос на добавление товара в заказ: "
                f"order_id={order_id}, nomenclature_id={nomenclature_id}"
            )
            
            return response
            
        except (NotFoundError, BusinessLogicError) as e:
            try:
                db.rollback()
            except Exception:
                pass
            raise
        except IntegrityError as e:
            try:
                db.rollback()
            except Exception:
                pass
            logger.error(f"Ошибка целостности данных: {e}", exc_info=True)
            raise BusinessLogicError("Ошибка при сохранении данных заказа. Проверьте корректность данных.")
        except OperationalError as e:
            try:
                db.rollback()
            except Exception:
                pass
            logger.error(f"Ошибка подключения к базе данных: {e}", exc_info=True)
            raise BusinessLogicError("Временная недоступность базы данных. Попробуйте позже.")
        except SQLAlchemyError as e:
            try:
                db.rollback()
            except Exception:
                pass
            logger.error(f"Ошибка базы данных: {e}", exc_info=True)
            raise BusinessLogicError("Ошибка при работе с базой данных. Попробуйте позже.")
        except Exception as e:
            try:
                db.rollback()
            except Exception:
                pass
            logger.error(
                f"Неожиданная ошибка при добавлении товара в заказ: {e}",
                exc_info=True
            )
            raise BusinessLogicError("Внутренняя ошибка сервера. Обратитесь к администратору.")
