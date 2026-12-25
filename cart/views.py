
from django.shortcuts import render, redirect
from bson import ObjectId
from DealEaze.db import db


def add_to_cart(request, product_id):
    try:
        product = db.products.find_one({
            "_id": ObjectId(product_id)
        })
    except Exception:
        return redirect('home')

    if not product:
        return redirect('home')

    cart = request.session.get('cart', {})

    if product_id in cart:
        cart[product_id] += 1
    else:
        cart[product_id] = 1

    request.session['cart'] = cart

    return redirect('home')


def view_cart(request):
    cart = request.session.get('cart', {})

    cart_items = []
    total_price = 0

    for product_id, quantity in cart.items():
        product = db.products.find_one({
            "_id": ObjectId(product_id)
        })

        if product:
            product["id"] = str(product["_id"])

            item_total = product['price'] * quantity

            cart_items.append({
                'product': product,
                'quantity': quantity,
                'item_total': item_total
            })

            total_price += item_total

    return render(request, 'cart/cart.html', {
        'cart_items': cart_items,
        'total_price': total_price
    })

def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})

    if product_id in cart:
        del cart[product_id]

    request.session['cart'] = cart

    return redirect('view_cart')

def update_cart(request, product_id):
    if request.method == "POST":

        cart = request.session.get('cart', {})

        try:
            quantity = int(request.POST.get('quantity', 1))
        except ValueError:
            return redirect('view_cart')

        if product_id in cart:

            if quantity > 0:
                cart[product_id] = quantity
            else:
                del cart[product_id]

        request.session['cart'] = cart

    return redirect('view_cart')