import pytest
from uuid import uuid4

from app.services.order_service import OrderService
from app.core.exceptions import NotFoundError, BusinessLogicError
from app.models.order import OrderItem


def test_add_item_to_order_new_item(db_session, sample_order, sample_nomenclature):
    result = OrderService.add_item_to_order(
        db=db_session,
        order_id=sample_order.id,
        nomenclature_id=sample_nomenclature.id,
        quantity=5
    )
    
    assert result.message == "Товар успешно добавлен в заказ"
    assert result.order_item.quantity == 5
    assert result.order_item.nomenclature_id == sample_nomenclature.id
    
    order_item = db_session.query(OrderItem).filter(
        OrderItem.order_id == sample_order.id,
        OrderItem.nomenclature_id == sample_nomenclature.id
    ).first()
    
    assert order_item is not None
    assert order_item.quantity == 5


def test_add_item_to_order_update_existing(db_session, sample_order, sample_nomenclature):
    OrderService.add_item_to_order(
        db=db_session,
        order_id=sample_order.id,
        nomenclature_id=sample_nomenclature.id,
        quantity=3
    )
    
    result = OrderService.add_item_to_order(
        db=db_session,
        order_id=sample_order.id,
        nomenclature_id=sample_nomenclature.id,
        quantity=2
    )
    
    assert result.message == "Количество товара в заказе обновлено"
    assert result.order_item.quantity == 5
    
    order_items = db_session.query(OrderItem).filter(
        OrderItem.order_id == sample_order.id
    ).all()
    assert len(order_items) == 1


def test_add_item_to_order_not_enough_quantity(db_session, sample_order, sample_nomenclature):
    with pytest.raises(BusinessLogicError) as exc_info:
        OrderService.add_item_to_order(
            db=db_session,
            order_id=sample_order.id,
            nomenclature_id=sample_nomenclature.id,
            quantity=150
        )
    
    assert "Недостаточно товара на складе" in str(exc_info.value.message)


def test_add_item_to_order_nonexistent_order(db_session, sample_nomenclature):
    with pytest.raises(NotFoundError) as exc_info:
        OrderService.add_item_to_order(
            db=db_session,
            order_id=uuid4(),
            nomenclature_id=sample_nomenclature.id,
            quantity=5
        )
    
    assert "Заказ" in str(exc_info.value.message)


def test_add_item_to_order_nonexistent_nomenclature(db_session, sample_order):
    with pytest.raises(NotFoundError) as exc_info:
        OrderService.add_item_to_order(
            db=db_session,
            order_id=sample_order.id,
            nomenclature_id=uuid4(),
            quantity=5
        )
    
    assert "Номенклатура" in str(exc_info.value.message)
