from flask import Blueprint, render_template, request
from models_dynamodb import Product

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Home page with featured products"""
    featured_products = Product.get_all(is_featured=True, is_active=True, limit=8)
    latest_products = Product.get_all(is_active=True, limit=8)
    
    return render_template('index.html', 
                         featured_products=featured_products,
                         latest_products=latest_products)


@main_bp.route('/products')
def products():
    """Product listing page with filters"""
    page = request.args.get('page', 1, type=int)
    category = request.args.get('category')
    search = request.args.get('search')
    sort_by = request.args.get('sort', 'newest')
    
    # Get products with filters
    if search:
        all_products = Product.search(search, is_active=True)
    elif category:
        all_products = Product.get_all(category=category, is_active=True)
    else:
        all_products = Product.get_all(is_active=True)
    
    # Sort products
    if sort_by == 'price_low':
        all_products.sort(key=lambda x: x.final_price)
    elif sort_by == 'price_high':
        all_products.sort(key=lambda x: x.final_price, reverse=True)
    elif sort_by == 'name':
        all_products.sort(key=lambda x: x.name)
    else:  # newest
        all_products.sort(key=lambda x: x.created_at, reverse=True)
    
    # Manual pagination
    per_page = 12
    total = len(all_products)
    start = (page - 1) * per_page
    end = start + per_page
    products = all_products[start:end]
    
    # Get all categories for filter
    all_prods = Product.get_all(is_active=True)
    categories = sorted(list(set(p.category for p in all_prods)))
    
    # Create pagination object-like dict
    class Pagination:
        def __init__(self, page, per_page, total, items):
            self.page = page
            self.per_page = per_page
            self.total = total
            self.items = items
            self.pages = (total + per_page - 1) // per_page
            self.has_prev = page > 1
            self.has_next = page < self.pages
            self.prev_num = page - 1 if self.has_prev else None
            self.next_num = page + 1 if self.has_next else None
        
        def iter_pages(self, left_edge=2, left_current=2, right_current=3, right_edge=2):
            last = 0
            for num in range(1, self.pages + 1):
                if num <= left_edge or \
                   (num > self.page - left_current - 1 and num < self.page + right_current) or \
                   num > self.pages - right_edge:
                    if last + 1 != num:
                        yield None
                    yield num
                    last = num
    
    pagination = Pagination(page, per_page, total, products)
    
    return render_template('products.html',
                         products=products,
                         pagination=pagination,
                         categories=categories,
                         current_category=category,
                         search_query=search,
                         sort_by=sort_by)


@main_bp.route('/product/<product_id>')
def product_detail(product_id):
    """Product detail page"""
    product = Product.get_by_id(product_id)
    if not product:
        from flask import abort
        abort(404)
    
    # Get related products (same category)
    related_products = Product.get_all(category=product.category, is_active=True, limit=4)
    related_products = [p for p in related_products if p.id != product.id][:4]
    
    return render_template('product_detail.html',
                         product=product,
                         related_products=related_products)


@main_bp.route('/about')
def about():
    """About page"""
    return render_template('about.html')


@main_bp.route('/contact')
def contact():
    """Contact page"""
    return render_template('contact.html')
