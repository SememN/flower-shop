import os
import sqlite3
import uuid
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)

# Конфигурация
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, 'products.db')
IMAGES_DIR = os.path.join(BASE_DIR, 'images')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# Создание директории для изображений
os.makedirs(IMAGES_DIR, exist_ok=True)


def get_db():
    """Подключение к базе данных SQLite"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Инициализация базы данных"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            image_url TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS CartItems (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL UNIQUE,
            quantity INTEGER DEFAULT 1,
            FOREIGN KEY(product_id) REFERENCES Products(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_products_name ON Products(name)')
    conn.commit()
    conn.close()


def allowed_file(filename):
    """Проверка допустимого расширения файла"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def row_to_dict(row):
    """Преобразование строки SQLite в словарь"""
    if row is None:
        return None
    return dict(row)


# ================================
# API ENDPOINTS
# ================================

@app.route('/products', methods=['GET'])
def get_products():
    """GET /products — Получение списка всех товаров"""
    try:
        limit = request.args.get('limit', 12, type=int)
        offset = request.args.get('offset', 0, type=int)
        search = request.args.get('search', '', type=str)

        conn = get_db()
        cursor = conn.cursor()

        if search:
            cursor.execute(
                'SELECT COUNT(*) as total FROM Products WHERE name LIKE ?',
                (f'%{search}%',)
            )
            total = cursor.fetchone()['total']
            cursor.execute(
                'SELECT * FROM Products WHERE name LIKE ? ORDER BY id DESC LIMIT ? OFFSET ?',
                (f'%{search}%', limit, offset)
            )
        else:
            cursor.execute('SELECT COUNT(*) as total FROM Products')
            total = cursor.fetchone()['total']
            cursor.execute(
                'SELECT * FROM Products ORDER BY id DESC LIMIT ? OFFSET ?',
                (limit, offset)
            )

        products = [row_to_dict(row) for row in cursor.fetchall()]
        conn.close()

        return jsonify({'products': products, 'total': total}), 200

    except Exception as e:
        return jsonify({
            'statusCode': 500,
            'error': 'Internal Server Error',
            'message': f'Ошибка при получении списка товаров: {str(e)}',
            'timestamp': datetime.now().isoformat()
        }), 500


@app.route('/product/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """GET /product/{product_id} — Получение информации о товаре"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM Products WHERE id = ?', (product_id,))
        product = row_to_dict(cursor.fetchone())
        conn.close()

        if not product:
            return jsonify({
                'statusCode': 404,
                'error': 'Not Found',
                'message': 'Товар с указанным идентификатором не найден',
                'timestamp': datetime.now().isoformat()
            }), 404

        return jsonify(product), 200

    except Exception as e:
        return jsonify({
            'statusCode': 500,
            'error': 'Internal Server Error',
            'message': f'Ошибка при получении информации о товаре: {str(e)}',
            'timestamp': datetime.now().isoformat()
        }), 500


@app.route('/product', methods=['POST'])
def create_product():
    """POST /product — Создание нового товара"""
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'statusCode': 400,
                'error': 'Bad Request',
                'message': 'Отсутствует тело запроса',
                'timestamp': datetime.now().isoformat()
            }), 400

        name = data.get('name')
        price = data.get('price')

        if not name or price is None:
            return jsonify({
                'statusCode': 400,
                'error': 'Bad Request',
                'message': 'Отсутствуют обязательные поля: name, price',
                'timestamp': datetime.now().isoformat()
            }), 400

        if not isinstance(price, (int, float)) or price < 0:
            return jsonify({
                'statusCode': 422,
                'error': 'Unprocessable Entity',
                'message': 'Некорректное значение цены. Цена должна быть положительным числом',
                'timestamp': datetime.now().isoformat()
            }), 422

        description = data.get('description', '')
        image_url = data.get('image_url', '')
        now = datetime.now().isoformat()

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO Products (name, description, price, image_url, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?)''',
            (name, description, price, image_url, now, now)
        )
        conn.commit()
        product_id = cursor.lastrowid

        cursor.execute('SELECT * FROM Products WHERE id = ?', (product_id,))
        product = row_to_dict(cursor.fetchone())
        conn.close()

        return jsonify(product), 201

    except Exception as e:
        return jsonify({
            'statusCode': 500,
            'error': 'Internal Server Error',
            'message': f'Ошибка при создании товара: {str(e)}',
            'timestamp': datetime.now().isoformat()
        }), 500


@app.route('/product/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    """PUT /product/{product_id} — Обновление товара"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM Products WHERE id = ?', (product_id,))
        existing = cursor.fetchone()

        if not existing:
            conn.close()
            return jsonify({
                'statusCode': 404,
                'error': 'Not Found',
                'message': 'Товар с указанным идентификатором не найден',
                'timestamp': datetime.now().isoformat()
            }), 404

        data = request.get_json()

        if not data:
            conn.close()
            return jsonify({
                'statusCode': 400,
                'error': 'Bad Request',
                'message': 'Отсутствует тело запроса',
                'timestamp': datetime.now().isoformat()
            }), 400

        name = data.get('name')
        price = data.get('price')

        if not name or price is None:
            conn.close()
            return jsonify({
                'statusCode': 400,
                'error': 'Bad Request',
                'message': 'Отсутствуют обязательные поля: name, price',
                'timestamp': datetime.now().isoformat()
            }), 400

        if not isinstance(price, (int, float)) or price < 0:
            conn.close()
            return jsonify({
                'statusCode': 422,
                'error': 'Unprocessable Entity',
                'message': 'Некорректное значение цены. Цена должна быть положительным числом',
                'timestamp': datetime.now().isoformat()
            }), 422

        description = data.get('description', '')
        image_url = data.get('image_url', '')
        now = datetime.now().isoformat()

        cursor.execute(
            '''UPDATE Products SET name = ?, description = ?, price = ?, image_url = ?, updated_at = ?
               WHERE id = ?''',
            (name, description, price, image_url, now, product_id)
        )
        conn.commit()

        cursor.execute('SELECT * FROM Products WHERE id = ?', (product_id,))
        product = row_to_dict(cursor.fetchone())
        conn.close()

        return jsonify(product), 200

    except Exception as e:
        return jsonify({
            'statusCode': 500,
            'error': 'Internal Server Error',
            'message': f'Ошибка при обновлении товара: {str(e)}',
            'timestamp': datetime.now().isoformat()
        }), 500


@app.route('/product/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    """DELETE /product/{product_id} — Удаление товара"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM Products WHERE id = ?', (product_id,))
        existing = cursor.fetchone()

        if not existing:
            conn.close()
            return jsonify({
                'statusCode': 404,
                'error': 'Not Found',
                'message': 'Товар с указанным идентификатором не найден',
                'timestamp': datetime.now().isoformat()
            }), 404

        # Удаление изображения, если оно существует
        if existing['image_url']:
            image_path = os.path.join(IMAGES_DIR, os.path.basename(existing['image_url']))
            if os.path.exists(image_path):
                os.remove(image_path)

        cursor.execute('DELETE FROM Products WHERE id = ?', (product_id,))
        conn.commit()
        conn.close()

        return jsonify({
            'success': True,
            'message': 'Товар успешно удалён',
            'deleted_id': product_id
        }), 200

    except Exception as e:
        return jsonify({
            'statusCode': 500,
            'error': 'Internal Server Error',
            'message': f'Ошибка при удалении товара: {str(e)}',
            'timestamp': datetime.now().isoformat()
        }), 500


# ================================
# CART API ENDPOINTS
# ================================

@app.route('/cart/items', methods=['GET'])
def get_cart_items():
    """GET /cart/items — Получение содержимого корзины"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        query = '''
            SELECT c.id as cart_item_id, c.quantity, p.* 
            FROM CartItems c
            JOIN Products p ON c.product_id = p.id
        '''
        cursor.execute(query)
        items = [row_to_dict(row) for row in cursor.fetchall()]
        
        total_sum = sum(item['price'] * item['quantity'] for item in items)
        
        conn.close()
        
        return jsonify({
            'items': items,
            'total_sum': total_sum
        }), 200

    except Exception as e:
        return jsonify({
            'statusCode': 500,
            'error': 'Internal Server Error',
            'message': f'Ошибка при получении корзины: {str(e)}',
            'timestamp': datetime.now().isoformat()
        }), 500


@app.route('/cart/items', methods=['POST'])
def add_to_cart():
    """POST /cart/items — Добавление товара в корзину"""
    try:
        data = request.get_json()
        if not data or 'product_id' not in data:
            return jsonify({
                'statusCode': 400,
                'error': 'Bad Request',
                'message': 'Отсутствует product_id'
            }), 400

        product_id = data['product_id']
        quantity = data.get('quantity', 1)

        conn = get_db()
        cursor = conn.cursor()
        
        # Проверяем, существует ли такой товар
        cursor.execute('SELECT id FROM Products WHERE id = ?', (product_id,))
        if not cursor.fetchone():
            conn.close()
            return jsonify({'message': 'Товар не найден'}), 404

        # Добавляем или обновляем количество
        cursor.execute('''
            INSERT INTO CartItems (product_id, quantity) 
            VALUES (?, ?) 
            ON CONFLICT(product_id) DO UPDATE SET quantity = quantity + ?
        ''', (product_id, quantity, quantity))
        
        conn.commit()
        conn.close()
        
        return jsonify({'message': 'Товар добавлен в корзину'}), 201

    except Exception as e:
        return jsonify({
            'statusCode': 500,
            'error': 'Internal Server Error',
            'message': f'Ошибка при добавлении в корзину: {str(e)}',
            'timestamp': datetime.now().isoformat()
        }), 500


@app.route('/cart/items/<int:item_id>', methods=['DELETE'])
def remove_from_cart(item_id):
    """DELETE /cart/items/{item_id} — Удаление позиции из корзины"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM CartItems WHERE id = ?', (item_id,))
        conn.commit()
        conn.close()
        
        return jsonify({'message': 'Товар удален из корзины'}), 200

    except Exception as e:
        return jsonify({
            'statusCode': 500,
            'error': 'Internal Server Error',
            'message': f'Ошибка при удалении из корзины: {str(e)}',
            'timestamp': datetime.now().isoformat()
        }), 500



# ================================
# UPLOAD IMAGE
# ================================

@app.route('/upload', methods=['POST'])
def upload_image():
    """Загрузка изображения товара"""
    try:
        if 'image' not in request.files:
            return jsonify({
                'statusCode': 400,
                'error': 'Bad Request',
                'message': 'Изображение не найдено в запросе',
                'timestamp': datetime.now().isoformat()
            }), 400

        file = request.files['image']

        if file.filename == '':
            return jsonify({
                'statusCode': 400,
                'error': 'Bad Request',
                'message': 'Файл не выбран',
                'timestamp': datetime.now().isoformat()
            }), 400

        if file and allowed_file(file.filename):
            # Генерация уникального имени файла
            ext = file.filename.rsplit('.', 1)[1].lower()
            filename = f"{uuid.uuid4().hex}.{ext}"
            filepath = os.path.join(IMAGES_DIR, filename)
            file.save(filepath)

            return jsonify({
                'success': True,
                'filename': filename,
                'image_url': f'/images/{filename}'
            }), 200

        return jsonify({
            'statusCode': 400,
            'error': 'Bad Request',
            'message': 'Недопустимый формат файла',
            'timestamp': datetime.now().isoformat()
        }), 400

    except Exception as e:
        return jsonify({
            'statusCode': 500,
            'error': 'Internal Server Error',
            'message': f'Ошибка при загрузке изображения: {str(e)}',
            'timestamp': datetime.now().isoformat()
        }), 500


# ================================
# STATIC FILES
# ================================

@app.route('/images/<filename>')
def serve_image(filename):
    """Отдача изображений"""
    return send_from_directory(IMAGES_DIR, filename)


@app.route('/')
def index():
    """Главная страница"""
    return send_from_directory('.', 'index.html')


@app.route('/<path:filename>')
def static_files(filename):
    """Отдача статических файлов"""
    return send_from_directory('.', filename)


if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
