# Цветочный — каталог цветочного магазина

Веб-приложение для управления каталогом цветочного магазина. Позволяет просматривать товары, добавлять их в корзину, создавать, редактировать и удалять позиции с загрузкой фотографий.

## Стек технологий

| Слой | Технологии |
|------|-----------|
| Backend | Python 3, Flask, SQLite |
| Frontend | Vanilla JavaScript, HTML5, CSS3 |
| Прочее | flask-cors, Werkzeug |

## Структура проекта

```
flower_shop/
├── app.py              # Flask-приложение, REST API, инициализация БД
├── index.html          # Единственная HTML-страница (SPA)
├── app.js              # Вся клиентская логика
├── styles.css          # Стили
├── requirements.txt    # Python-зависимости
└── run.sh              # Скрипт запуска
create_database.sql     # DDL-скрипт (справочный, PostgreSQL)
seed_data.sql           # Тестовые данные
```

## Запуск

### Быстрый старт (macOS / Linux)

```bash
cd flower_shop
chmod +x run.sh
./run.sh
```

Скрипт установит зависимости, запустит сервер и откроет браузер по адресу [http://localhost:5000](http://localhost:5000).

### Вручную

```bash
cd flower_shop
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 app.py
```

Приложение будет доступно на [http://localhost:5000](http://localhost:5000).

## Функциональность

- Каталог товаров с поиском и пагинацией («Показать ещё»)
- Карточка товара с подробной информацией
- Создание и редактирование товара с загрузкой фото (drag & drop)
- Удаление товара с подтверждением
- Корзина (добавление, удаление, подсчёт суммы)

## API

| Метод | Путь | Описание |
|-------|------|----------|
| `GET` | `/products` | Список товаров (`?limit=`, `?offset=`, `?search=`) |
| `GET` | `/product/:id` | Один товар по ID |
| `POST` | `/product` | Создать товар |
| `PUT` | `/product/:id` | Обновить товар |
| `DELETE` | `/product/:id` | Удалить товар |
| `GET` | `/cart/items` | Содержимое корзины |
| `POST` | `/cart/items` | Добавить в корзину |
| `DELETE` | `/cart/items/:id` | Удалить из корзины |
| `POST` | `/upload` | Загрузить изображение |

### Пример запроса

```bash
# Получить первые 12 товаров
curl http://localhost:5000/products?limit=12&offset=0

# Создать товар
curl -X POST http://localhost:5000/product \
  -H "Content-Type: application/json" \
  -d '{"name": "Розы красные", "price": 350, "description": "Букет из 11 роз"}'
```
