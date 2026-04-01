-- =============================================
-- Скрипт создания базы данных Products
-- =============================================

-- Удаление таблицы, если она существует (для повторного запуска)
DROP TABLE IF EXISTS Products;

-- Создание таблицы Products
CREATE TABLE Products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    price DECIMAL(10, 2) NOT NULL,
    image_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Создание индекса для поиска по названию товара
CREATE INDEX idx_products_name ON Products(name);

-- Комментарии к таблице и колонкам
COMMENT ON TABLE Products IS 'Таблица товаров магазина цветов';
COMMENT ON COLUMN Products.id IS 'Уникальный идентификатор товара';
COMMENT ON COLUMN Products.name IS 'Полное название товара';
COMMENT ON COLUMN Products.description IS 'Подробное описание товара';
COMMENT ON COLUMN Products.price IS 'Цена товара в рублях';
COMMENT ON COLUMN Products.image_url IS 'URL или путь к изображению товара';
COMMENT ON COLUMN Products.created_at IS 'Дата и время создания записи';
COMMENT ON COLUMN Products.updated_at IS 'Дата и время последнего обновления';
