from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models_dynamodb import Cart, Product

cart_bp = Blueprint('cart', __name__)


@cart_bp.route('/cart')
@login_required
def view_cart():
    """View shopping cart"""
    cart_items = Cart.get_by_user(current_user.id)
    
    # Calculate totals
    subtotal = sum(item.subtotal for item in cart_items)
    shipping = 500 if subtotal > 0 else 0  # Flat shipping rate
    total = subtotal + shipping
    
    return render_template('cart.html',
                         cart_items=cart_items,
                         subtotal=subtotal,
                         shipping=shipping,
                         total=total)


@cart_bp.route('/cart/add/<product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    """Add product to cart"""
    product = Product.get_by_id(product_id)
    if not product:
        flash('Product not found', 'danger')
        return redirect(url_for('main.products'))
    
    quantity = int(request.form.get('quantity', 1))
    
    # Check if product is in stock
    if product.stock < quantity:
        flash('Insufficient stock available', 'danger')
        return redirect(url_for('main.product_detail', product_id=product_id))
    
    # Check if item already in cart
    cart_item = Cart.get_item(current_user.id, product_id)
    
    if cart_item:
        # Update quantity
        new_quantity = cart_item.quantity + quantity
        if product.stock < new_quantity:
            flash('Cannot add more items. Insufficient stock.', 'danger')
            return redirect(url_for('main.product_detail', product_id=product_id))
        cart_item.quantity = new_quantity
    else:
        # Add new item
        cart_item = Cart(
            user_id=current_user.id,
            product_id=product_id,
            quantity=quantity
        )
    
    try:
        cart_item.save()
        flash('Product added to cart!', 'success')
    except Exception as e:
        flash('Error adding to cart', 'danger')
    
    return redirect(url_for('cart.view_cart'))


@cart_bp.route('/cart/update', methods=['POST'])
@login_required
def update_cart():
    """Update cart item quantity"""
    product_id = request.form.get('product_id')
    cart_item = Cart.get_item(current_user.id, product_id)
    
    if not cart_item:
        flash('Cart item not found', 'danger')
        return redirect(url_for('cart.view_cart'))
    
    quantity = int(request.form.get('quantity', 1))
    
    if quantity <= 0:
        cart_item.delete()
        flash('Item removed from cart', 'info')
    else:
        # Check stock
        if cart_item.product.stock < quantity:
            flash('Insufficient stock available', 'danger')
            return redirect(url_for('cart.view_cart'))
        cart_item.quantity = quantity
        cart_item.save()
        flash('Cart updated!', 'success')
    
    return redirect(url_for('cart.view_cart'))


@cart_bp.route('/cart/remove/<product_id>', methods=['POST'])
@login_required
def remove_from_cart(product_id):
    """Remove item from cart"""
    cart_item = Cart.get_item(current_user.id, product_id)
    
    if not cart_item:
        flash('Cart item not found', 'danger')
        return redirect(url_for('cart.view_cart'))
    
    try:
        cart_item.delete()
        flash('Item removed from cart', 'success')
    except Exception as e:
        flash('Error removing item', 'danger')
    
    return redirect(url_for('cart.view_cart'))


@cart_bp.route('/cart/clear', methods=['POST'])
@login_required
def clear_cart():
    """Clear all items from cart"""
    try:
        Cart.clear_user_cart(current_user.id)
        flash('Cart cleared', 'info')
    except Exception as e:
        flash('Error clearing cart', 'danger')
    
    return redirect(url_for('cart.view_cart'))


@cart_bp.route('/cart/count')
@login_required
def cart_count():
    """Get cart item count (for AJAX)"""
    count = len(Cart.get_by_user(current_user.id))
    return jsonify({'count': count})
