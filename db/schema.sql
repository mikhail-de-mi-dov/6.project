CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE categories (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    parent_id UUID REFERENCES categories(id) ON DELETE CASCADE,
    level INTEGER NOT NULL DEFAULT 1,
    path TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
   
    CONSTRAINT categories_name_not_empty CHECK (LENGTH(TRIM(name)) > 0),
    CONSTRAINT categories_level_positive CHECK (level > 0),
    CONSTRAINT categories_no_self_parent CHECK (id != parent_id)
);

CREATE TABLE category_closure (
    ancestor_id UUID NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
    descendant_id UUID NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
    depth INTEGER NOT NULL DEFAULT 0,
    
    PRIMARY KEY (ancestor_id, descendant_id, depth),
    CONSTRAINT category_closure_no_negative_depth CHECK (depth >= 0)
);

CREATE TABLE nomenclature (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 0,
    price DECIMAL(12, 2) NOT NULL,
    sku VARCHAR(100) UNIQUE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT nomenclature_name_not_empty CHECK (LENGTH(TRIM(name)) > 0),
    CONSTRAINT nomenclature_quantity_non_negative CHECK (quantity >= 0 AND quantity <= 1000),
    CONSTRAINT nomenclature_price_positive CHECK (price > 0)
);

CREATE TABLE nomenclature_categories (
    nomenclature_id UUID NOT NULL REFERENCES nomenclature(id) ON DELETE CASCADE,
    category_id UUID NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
    is_primary BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    PRIMARY KEY (nomenclature_id, category_id)
);

CREATE OR REPLACE FUNCTION check_one_primary_category()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.is_primary = TRUE THEN
        IF EXISTS (
            SELECT 1 FROM nomenclature_categories
            WHERE nomenclature_id = NEW.nomenclature_id
              AND is_primary = TRUE
              AND (TG_OP = 'INSERT' OR category_id != OLD.category_id)
        ) THEN
            RAISE EXCEPTION 'Товар может иметь только одну основную категорию';
        END IF;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_check_one_primary_category
    BEFORE INSERT OR UPDATE OF is_primary ON nomenclature_categories
    FOR EACH ROW
    WHEN (NEW.is_primary = TRUE)
    EXECUTE FUNCTION check_one_primary_category();

CREATE TABLE clients (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    address TEXT,
    email VARCHAR(255),
    phone VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT clients_name_not_empty CHECK (LENGTH(TRIM(name)) > 0),
    CONSTRAINT clients_email_format CHECK (email IS NULL OR email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}$')
);

CREATE TABLE orders (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    client_id UUID NOT NULL REFERENCES clients(id) ON DELETE RESTRICT,
    order_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'pending',
    total_amount DECIMAL(12, 2) DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT orders_status_valid CHECK (status IN ('pending', 'confirmed', 'cancelled', 'completed')),
    CONSTRAINT orders_total_non_negative CHECK (total_amount >= 0)
);

CREATE TABLE order_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id UUID NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    nomenclature_id UUID NOT NULL REFERENCES nomenclature(id) ON DELETE RESTRICT,
    quantity INTEGER NOT NULL,
    price DECIMAL(12, 2) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT order_items_quantity_valid CHECK (quantity >= 0 AND quantity <= 1000),
    CONSTRAINT order_items_price_positive CHECK (price > 0),
    CONSTRAINT order_items_unique_product UNIQUE (order_id, nomenclature_id)
);

CREATE INDEX IF NOT EXISTS idx_categories_parent_id ON categories(parent_id);
CREATE INDEX IF NOT EXISTS idx_categories_level ON categories(level);
CREATE INDEX IF NOT EXISTS idx_categories_path ON categories(path) WHERE path IS NOT NULL;

CREATE INDEX IF NOT EXISTS idx_category_closure_ancestor ON category_closure(ancestor_id);
CREATE INDEX IF NOT EXISTS idx_category_closure_descendant ON category_closure(descendant_id);
CREATE INDEX IF NOT EXISTS idx_category_closure_depth ON category_closure(depth);

CREATE INDEX IF NOT EXISTS idx_nomenclature_sku ON nomenclature(sku) WHERE sku IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_nomenclature_is_active ON nomenclature(is_active) WHERE is_active = TRUE;

CREATE INDEX IF NOT EXISTS idx_nomenclature_categories_nomenclature ON nomenclature_categories(nomenclature_id);
CREATE INDEX IF NOT EXISTS idx_nomenclature_categories_category ON nomenclature_categories(category_id);
CREATE INDEX IF NOT EXISTS idx_nomenclature_categories_primary ON nomenclature_categories(nomenclature_id) WHERE is_primary = TRUE;

CREATE INDEX IF NOT EXISTS idx_orders_client_id ON orders(client_id);
CREATE INDEX IF NOT EXISTS idx_orders_order_date ON orders(order_date);
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
CREATE INDEX IF NOT EXISTS idx_orders_client_date ON orders(client_id, order_date DESC);

CREATE INDEX IF NOT EXISTS idx_order_items_order_id ON order_items(order_id);
CREATE INDEX IF NOT EXISTS idx_order_items_nomenclature_id ON order_items(nomenclature_id);
CREATE INDEX IF NOT EXISTS idx_order_items_order_nomenclature ON order_items(order_id, nomenclature_id);

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_categories_updated_at BEFORE UPDATE ON categories
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_nomenclature_updated_at BEFORE UPDATE ON nomenclature
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_clients_updated_at BEFORE UPDATE ON clients
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_orders_updated_at BEFORE UPDATE ON orders
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_order_items_updated_at BEFORE UPDATE ON order_items
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE OR REPLACE FUNCTION add_category_closure()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO category_closure (ancestor_id, descendant_id, depth)
    VALUES (NEW.id, NEW.id, 0);
    
    IF NEW.parent_id IS NOT NULL THEN
        INSERT INTO category_closure (ancestor_id, descendant_id, depth)
        SELECT 
            c.ancestor_id,
            NEW.id,
            c.depth + 1
        FROM category_closure c
        WHERE c.descendant_id = NEW.parent_id;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_add_category_closure
    AFTER INSERT ON categories
    FOR EACH ROW
    EXECUTE FUNCTION add_category_closure();

CREATE OR REPLACE FUNCTION update_order_total()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE orders
    SET total_amount = (
        SELECT COALESCE(SUM(quantity * price), 0)
        FROM order_items
        WHERE order_id = COALESCE(NEW.order_id, OLD.order_id)
    )
    WHERE id = COALESCE(NEW.order_id, OLD.order_id);
    
    RETURN COALESCE(NEW, OLD);
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_order_total
    AFTER INSERT OR UPDATE OR DELETE ON order_items
    FOR EACH ROW
    EXECUTE FUNCTION update_order_total();
