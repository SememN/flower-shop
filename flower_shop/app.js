// ================================
// API Configuration
// ================================
const API_BASE = '';

// ================================
// State
// ================================
let products = [];
let totalProducts = 0;
let cartItems = [];
let currentProduct = null;
let isEditMode = false;
let uploadedImageUrl = '';
let currentPage = 1;
const ITEMS_PER_PAGE = 12;

// ================================
// DOM Elements
// ================================
const catalogView = document.getElementById('catalog-view');
const productView = document.getElementById('product-view');
const formView = document.getElementById('form-view');
const productsGrid = document.getElementById('products-grid');
const deleteModal = document.getElementById('delete-modal');

// ================================
// View Navigation
// ================================
function showView(viewId) {
    document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
    document.getElementById(viewId).classList.add('active');
    window.scrollTo(0, 0);
}

function showCatalog() {
    showView('catalog-view');
    currentPage = 1;
    loadProducts();
}

function showCart() {
    showView('cart-view');
    renderCart();
}

function showProductDetail(productId) {
    currentProduct = products.find(p => p.id === productId);
    if (!currentProduct) return;

    const imageContainer = document.getElementById('product-detail-image');
    if (currentProduct.image_url) {
        imageContainer.innerHTML = `<img src="${currentProduct.image_url}" alt="${currentProduct.name}">`;
    } else {
        imageContainer.innerHTML = `
            <svg class="placeholder-icon" width="65" height="65" viewBox="0 0 65 65" fill="none">
                <rect x="8" y="8" width="49" height="49" fill="#B7B7B7"/>
            </svg>
        `;
    }

    document.getElementById('product-detail-name').textContent = currentProduct.name;
    document.getElementById('product-detail-price').textContent = formatPrice(currentProduct.price);
    document.getElementById('product-detail-description').textContent = currentProduct.description || '';

    showView('product-view');
}

function showCreateForm() {
    isEditMode = false;
    currentProduct = null;
    uploadedImageUrl = '';
    resetForm();
    showView('form-view');
}

function showEditForm() {
    if (!currentProduct) return;
    isEditMode = true;
    uploadedImageUrl = currentProduct.image_url || '';

    document.getElementById('product-name').value = currentProduct.name;
    document.getElementById('product-price').value = currentProduct.price;
    document.getElementById('product-description').value = currentProduct.description || '';

    const preview = document.getElementById('image-preview');
    const placeholder = document.getElementById('upload-placeholder');

    if (currentProduct.image_url) {
        preview.src = currentProduct.image_url;
        preview.style.display = 'block';
        placeholder.style.display = 'none';
    } else {
        preview.style.display = 'none';
        placeholder.style.display = 'flex';
    }

    showView('form-view');
}

function cancelForm() {
    if (isEditMode && currentProduct) {
        showView('product-view');
    } else {
        showCatalog();
    }
}

function resetForm() {
    document.getElementById('product-name').value = '';
    document.getElementById('product-price').value = '';
    document.getElementById('product-description').value = '';
    document.getElementById('image-preview').style.display = 'none';
    document.getElementById('upload-placeholder').style.display = 'flex';
    document.getElementById('image-input').value = '';
}

// ================================
// API Functions (Products & Search)
// ================================
async function loadProducts(append = false) {
    const searchQuery = document.getElementById('search-input').value.trim();

    if (!append) {
        productsGrid.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
    }

    try {
        const offset = (currentPage - 1) * ITEMS_PER_PAGE;
        let url = `${API_BASE}/products?limit=${ITEMS_PER_PAGE}&offset=${offset}`;
        if (searchQuery) {
            url += `&search=${encodeURIComponent(searchQuery)}`;
        }

        const response = await fetch(url);
        const data = await response.json();
        
        totalProducts = data.total || 0;

        if (append) {
            products = products.concat(data.products || []);
        } else {
            products = data.products || [];
        }
        
        renderProducts();
        
        const loadMoreBtn = document.getElementById('load-more-btn');
        if (products.length < totalProducts) {
            loadMoreBtn.style.display = 'block';
        } else {
            loadMoreBtn.style.display = 'none';
        }
    } catch (error) {
        console.error('Error loading products:', error);
        productsGrid.innerHTML = '<div class="empty-state"><h3>Ошибка загрузки</h3><p>Не удалось загрузить товары</p></div>';
    }
}

function loadMoreProducts() {
    currentPage++;
    loadProducts(true);
}

function searchProducts() {
    clearTimeout(window.searchTimeout);
    window.searchTimeout = setTimeout(() => {
        currentPage = 1;
        loadProducts(false);
    }, 500); // 0.5 sec delay
}

async function saveProduct() {
    const name = document.getElementById('product-name').value.trim();
    const price = parseFloat(document.getElementById('product-price').value);
    const description = document.getElementById('product-description').value.trim();

    if (!name) {
        alert('Введите название товара');
        return;
    }

    if (isNaN(price) || price < 0) {
        alert('Введите корректную цену');
        return;
    }

    const productData = {
        name,
        price,
        description,
        image_url: uploadedImageUrl
    };

    try {
        let response;
        if (isEditMode && currentProduct) {
            response = await fetch(`${API_BASE}/product/${currentProduct.id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(productData)
            });
        } else {
            response = await fetch(`${API_BASE}/product`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(productData)
            });
        }

        if (response.ok) {
            showCatalog();
        } else {
            const error = await response.json();
            alert(error.message || 'Ошибка сохранения');
        }
    } catch (error) {
        console.error('Error saving product:', error);
        alert('Ошибка сохранения товара');
    }
}

async function deleteProduct() {
    if (!currentProduct) return;

    try {
        const response = await fetch(`${API_BASE}/product/${currentProduct.id}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            hideDeleteModal();
            showCatalog();
        } else {
            const error = await response.json();
            alert(error.message || 'Ошибка удаления');
        }
    } catch (error) {
        console.error('Error deleting product:', error);
        alert('Ошибка удаления товара');
    }
}

// ================================
// Cart API & Logic
// ================================

async function loadCart() {
    try {
        const response = await fetch(`${API_BASE}/cart/items`);
        const data = await response.json();
        cartItems = data.items || [];
        const cartTotal = data.total_sum || 0;
        
        document.getElementById('cart-badge').textContent = cartItems.length;
        document.getElementById('cart-total').textContent = formatPrice(cartTotal);
        
        if (document.getElementById('cart-view').classList.contains('active')) {
            renderCart();
        } else if (document.getElementById('catalog-view').classList.contains('active')) {
            renderProducts(); // Refresh buttons state
        }
    } catch (error) {
        console.error('Error loading cart:', error);
    }
}

async function addToCart(productId) {
    try {
        const response = await fetch(`${API_BASE}/cart/items`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ product_id: productId, quantity: 1 })
        });
        
        if (response.ok) {
            await loadCart();
        } else {
            const error = await response.json();
            alert(error.message || 'Ошибка добавления в корзину');
        }
    } catch (error) {
        console.error('Error adding to cart:', error);
    }
}

async function removeFromCart(cartItemId) {
    try {
        const response = await fetch(`${API_BASE}/cart/items/${cartItemId}`, {
            method: 'DELETE'
        });
        if (response.ok) {
            await loadCart();
        } else {
            const error = await response.json();
            alert(error.message || 'Ошибка удаления из корзины');
        }
    } catch (error) {
        console.error('Error removing from cart:', error);
    }
}

// ================================
// Image Upload (Drag & Drop)
// ================================
function initDragAndDrop() {
    const uploadArea = document.getElementById('image-upload-area');

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        uploadArea.addEventListener(eventName, () => {
            uploadArea.classList.add('dragover');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, () => {
            uploadArea.classList.remove('dragover');
        }, false);
    });

    uploadArea.addEventListener('drop', handleDrop, false);
}

function handleDrop(e) {
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        uploadImage(files[0]);
    }
}

function handleImageSelect(event) {
    const file = event.target.files[0];
    if (file) {
        uploadImage(file);
    }
}

async function uploadImage(file) {
    if (!file.type.startsWith('image/')) {
        alert('Пожалуйста, выберите изображение');
        return;
    }

    const formData = new FormData();
    formData.append('image', file);

    try {
        const response = await fetch(`${API_BASE}/upload`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok && data.image_url) {
            uploadedImageUrl = data.image_url;

            const preview = document.getElementById('image-preview');
            const placeholder = document.getElementById('upload-placeholder');

            preview.src = uploadedImageUrl;
            preview.style.display = 'block';
            placeholder.style.display = 'none';
        } else {
            alert(data.message || 'Ошибка загрузки изображения');
        }
    } catch (error) {
        console.error('Error uploading image:', error);
        alert('Ошибка загрузки изображения');
    }
}

// ================================
// Modal Functions
// ================================
function showDeleteModal() {
    if (!currentProduct) return;
    document.getElementById('modal-product-name').textContent = currentProduct.name;
    deleteModal.classList.add('active');
}

function hideDeleteModal() {
    deleteModal.classList.remove('active');
}

function confirmDelete() {
    deleteProduct();
}

// Close modal on outside click
deleteModal.addEventListener('click', (e) => {
    if (e.target === deleteModal) {
        hideDeleteModal();
    }
});

// ================================
// Render Functions
// ================================
function renderProducts() {
    if (products.length === 0) {
        productsGrid.innerHTML = `
            <div class="empty-state">
                <h3>Товары не найдены</h3>
                <p>Добавьте первый товар в каталог</p>
            </div>
        `;
        return;
    }

    productsGrid.innerHTML = products.map(product => {
        const isInCart = cartItems.some(item => item.id === product.id);
        
        return `
        <div class="product-card" onclick="showProductDetail(${product.id})">
            <div class="product-card-image">
                ${product.image_url
            ? `<img src="${product.image_url}" alt="${product.name}">`
            : `<svg class="placeholder-icon" width="65" height="65" viewBox="0 0 65 65" fill="none">
                        <rect x="8" y="8" width="49" height="49" fill="#B7B7B7"/>
                       </svg>`
        }
            </div>
            <div class="product-card-name">${product.name}</div>
            <div class="product-card-price">${formatPrice(product.price)}</div>
            <div class="product-card-description">${product.description || ''}</div>
            ${isInCart 
                ? `<button class="btn btn-cart btn-added" onclick="event.stopPropagation()" disabled>Товар уже добавлен в корзину</button>`
                : `<button class="btn btn-cart" onclick="event.stopPropagation(); addToCart(${product.id})">Добавить в корзину</button>`
            }
        </div>
        `;
    }).join('');
}

function renderCart() {
    const cartContainer = document.getElementById('cart-items');
    
    if (cartItems.length === 0) {
        cartContainer.innerHTML = `
            <div class="empty-state" style="padding: 40px 0;">
                <svg width="60" height="60" viewBox="0 0 24 24" fill="none" style="margin-bottom: 20px;">
                    <path d="M9 20C9 21.1 8.1 22 7 22C5.9 22 5 21.1 5 20C5 18.9 5.9 18 7 18C8.1 18 9 18.9 9 20ZM17 18C15.9 18 15 18.9 15 20C15 21.1 15.9 22 17 22C18.1 22 19 21.1 19 20C19 18.9 18.1 18 17 18ZM7.2 14.8V14.7L8.1 13H15.5C16.2 13 16.9 12.6 17.2 12L21.1 5H5.2L4.3 3H1V5H3.3L6.9 12.6L5.6 15C5.2 15.6 5.4 16.4 6 16.8C6.3 16.9 6.6 17 7 17H19V15H7.4C7.3 15 7.2 14.9 7.2 14.8Z" fill="#B7B7B7"/>
                </svg>
                <h3>Корзина пуста</h3>
                <p>Добавьте товары из каталога</p>
            </div>
        `;
        return;
    }

    cartContainer.innerHTML = cartItems.map(item => `
        <div class="cart-item">
            <div class="cart-item-image" onclick="showProductDetail(${item.id})">
                ${item.image_url
            ? `<img src="${item.image_url}" alt="${item.name}">`
            : `<svg class="placeholder-icon" width="40" height="40" viewBox="0 0 65 65" fill="none">
                        <rect x="8" y="8" width="49" height="49" fill="#B7B7B7"/>
                       </svg>`
                }
            </div>
            <div class="cart-item-info">
                <div class="cart-item-name" onclick="showProductDetail(${item.id})">${item.name}</div>
                <div class="cart-item-price">${formatPrice(item.price)}</div>
            </div>
            <div class="cart-item-actions">
                <button class="btn btn-danger" style="padding: 10px 20px;" onclick="removeFromCart(${item.cart_item_id})">Удалить</button>
            </div>
        </div>
    `).join('');
}

// ================================
// Utility Functions
// ================================
function formatPrice(price) {
    return new Intl.NumberFormat('ru-RU', {
        style: 'currency',
        currency: 'RUB',
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    }).format(price);
}

// ================================
// Initialize App
// ================================
document.addEventListener('DOMContentLoaded', () => {
    initDragAndDrop();
    loadCart().then(() => {
        loadProducts();
    });
});
