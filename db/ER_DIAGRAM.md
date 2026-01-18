# ER-диаграмма базы данных

## Описание схемы

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           CATEGORIES (Категории)                            │
├─────────────────────────────────────────────────────────────────────────────┤
│ id (UUID, PK)                                                                │
│ name (VARCHAR(255), NOT NULL)                                               │
│ parent_id (UUID, FK → categories.id, NULL)                                  │
│ level (INTEGER, NOT NULL, DEFAULT 1)                                        │
│ path (TEXT, NULL)                                                           │
│ created_at (TIMESTAMP)                                                       │
│ updated_at (TIMESTAMP)                                                       │
└─────────────────────────────────────────────────────────────────────────────┘
                              │
                              │ self-reference
                              ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                      CATEGORY_CLOSURE (Closure Table)                       │
├─────────────────────────────────────────────────────────────────────────────┤
│ ancestor_id (UUID, PK, FK → categories.id)                                  │
│ descendant_id (UUID, PK, FK → categories.id)                                │
│ depth (INTEGER, PK, NOT NULL)                                               │
└─────────────────────────────────────────────────────────────────────────────┘


┌─────────────────────────────────────────────────────────────────────────────┐
│                        NOMENCLATURE (Номенклатура)                          │
├─────────────────────────────────────────────────────────────────────────────┤
│ id (UUID, PK)                                                                │
│ name (VARCHAR(255), NOT NULL)                                               │
│ quantity (INTEGER, NOT NULL, DEFAULT 0)                                     │
│ price (DECIMAL(12,2), NOT NULL)                                             │
│ category_id (UUID, FK → categories.id, NULL)                                │
│ first_level_category_id (UUID, FK → categories.id, NULL)                    │
│ sku (VARCHAR(100), UNIQUE, NULL)                                            │
│ is_active (BOOLEAN, DEFAULT TRUE)                                           │
│ created_at (TIMESTAMP)                                                       │
│ updated_at (TIMESTAMP)                                                       │
└─────────────────────────────────────────────────────────────────────────────┘
                              │
                              │ many-to-one
                              ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           CLIENTS (Клиенты)                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│ id (UUID, PK)                                                                │
│ name (VARCHAR(255), NOT NULL)                                               │
│ address (TEXT, NULL)                                                         │
│ email (VARCHAR(255), NULL)                                                  │
│ phone (VARCHAR(50), NULL)                                                   │
│ created_at (TIMESTAMP)                                                       │
│ updated_at (TIMESTAMP)                                                       │
└─────────────────────────────────────────────────────────────────────────────┘
                              │
                              │ one-to-many
                              ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                            ORDERS (Заказы)                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│ id (UUID, PK)                                                                │
│ client_id (UUID, FK → clients.id, NOT NULL)                                 │
│ order_date (TIMESTAMP, DEFAULT NOW())                                       │
│ status (VARCHAR(50), DEFAULT 'pending')                                     │
│ total_amount (DECIMAL(12,2), DEFAULT 0)                                     │
│ created_at (TIMESTAMP)                                                       │
│ updated_at (TIMESTAMP)                                                       │
└─────────────────────────────────────────────────────────────────────────────┘
                              │
                              │ one-to-many
                              ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         ORDER_ITEMS (Позиции заказа)                        │
├─────────────────────────────────────────────────────────────────────────────┤
│ id (UUID, PK)                                                                │
│ order_id (UUID, FK → orders.id, NOT NULL)                                   │
│ nomenclature_id (UUID, FK → nomenclature.id, NOT NULL)                      │
│ quantity (INTEGER, NOT NULL)                                                │
│ price (DECIMAL(12,2), NOT NULL)                                             │
│ created_at (TIMESTAMP)                                                       │
│ updated_at (TIMESTAMP)                                                       │
│                                                                              │
│ UNIQUE(order_id, nomenclature_id)  ──► один товар = одна позиция           │
└─────────────────────────────────────────────────────────────────────────────┘
                              │
                              │ many-to-one
                              ▼
                     ┌─────────────────────┐
                     │   NOMENCLATURE      │
                     │   (см. выше)        │
                     └─────────────────────┘
```
