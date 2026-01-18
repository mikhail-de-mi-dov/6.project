import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.core.database import Base, get_db
from app.main import app
from app.models.order import Order, OrderItem
from app.models.nomenclature import Nomenclature
from app.models.category import Category
from app.models.client import Client

SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def sample_category(db_session):
    category = Category(
        name="Бытовая техника",
        level=1
    )
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)
    return category


@pytest.fixture
def sample_nomenclature(db_session, sample_category):
    nomenclature = Nomenclature(
        name="Тестовый товар",
        quantity=100,
        price=1000.00,
        category_id=sample_category.id,
        is_active=True
    )
    db_session.add(nomenclature)
    db_session.commit()
    db_session.refresh(nomenclature)
    return nomenclature


@pytest.fixture
def sample_client(db_session):
    client = Client(
        name="Тестовый клиент",
        address="Тестовый адрес"
    )
    db_session.add(client)
    db_session.commit()
    db_session.refresh(client)
    return client


@pytest.fixture
def sample_order(db_session, sample_client):
    order = Order(
        client_id=sample_client.id,
        status="pending"
    )
    db_session.add(order)
    db_session.commit()
    db_session.refresh(order)
    return order
