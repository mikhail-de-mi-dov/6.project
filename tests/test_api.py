import pytest
from uuid import uuid4


def test_add_item_to_order_success(client, sample_order, sample_nomenclature):
    response = client.post(
        "/api/v1/orders/add-item",
        json={
            "order_id": str(sample_order.id),
            "nomenclature_id": str(sample_nomenclature.id),
            "quantity": 5
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["message"] in ["Товар успешно добавлен в заказ", "Количество товара в заказе обновлено"]
    assert data["order_item"]["quantity"] == 5
    assert "order_total" in data


def test_add_item_to_order_validation_error(client):
    response = client.post(
        "/api/v1/orders/add-item",
        json={
            "order_id": "invalid-uuid",
            "nomenclature_id": str(uuid4()),
            "quantity": -1
        }
    )
    
    assert response.status_code == 422


def test_add_item_to_order_not_enough_quantity(client, sample_order, sample_nomenclature):
    response = client.post(
        "/api/v1/orders/add-item",
        json={
            "order_id": str(sample_order.id),
            "nomenclature_id": str(sample_nomenclature.id),
            "quantity": 150
        }
    )
    
    assert response.status_code == 400
    data = response.json()
    assert "Недостаточно товара" in data["message"]


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_root_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
