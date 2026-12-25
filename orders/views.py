
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from bson import ObjectId

from DealEaze.db import db
from django.contrib.admin.views.decorators import staff_member_required


@login_required
def checkout(request):
    cart = request.session.get('cart', {})

    if not cart:
        return redirect('view_cart')

    if request.method == 'POST':

        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()
        city = request.POST.get('city', '').strip()
        pincode = request.POST.get('pincode', '').strip()

        if not all([full_name, email, phone, address, city, pincode]):
            return render(request, 'orders/checkout.html', {
                'error': 'Please fill in all the fields.'
            })

        order_items = []
        total_price = 0

        for product_id, quantity in cart.items():
            try:
                product = db.products.find_one({
                    '_id': ObjectId(product_id)
                })
            except Exception:
                product = None

            if not product:
                return render(request, 'orders/checkout.html', {
                    'error': 'A product in your cart is no longer available.'
                })

            item_total = product['price'] * quantity
            total_price += item_total

            order_items.append({
                'product_id': product_id,
                'name': product['name'],
                'price': product['price'],
                'quantity': quantity,
                'item_total': item_total
            })

        order = {
            'user_id': str(request.user.id),
            'username': request.user.username,

            'customer': {
                'full_name': full_name,
                'email': email,
                'phone': phone,
                'address': address,
                'city': city,
                'pincode': pincode
            },

            'items': order_items,
            'total_price': total_price,
            'status': 'Placed'
        }

        result = db.orders.insert_one(order)

        request.session['cart'] = {}
        request.session['order_id'] = str(result.inserted_id)

        return redirect('order_success')

    return render(request, 'orders/checkout.html')


@login_required
def order_success(request):
    order_id = request.session.get('order_id')

    if not order_id:
        return redirect('home')

    try:
        order = db.orders.find_one({
            '_id': ObjectId(order_id),
            'user_id': str(request.user.id)
        })
    except Exception:
        order = None

    if not order:
        return redirect('home')

    return render(request, 'orders/order_success.html', {
        'order_id': order_id
    })


@login_required
def my_orders(request):
    orders = list(
        db.orders.find({
            'user_id': str(request.user.id)
        }).sort('_id', -1)
    )

    for order in orders:
        order['id'] = str(order['_id'])

    return render(request, 'orders/my_orders.html', {
        'orders': orders
    })


@login_required
def order_detail(request, order_id):
    try:
        order = db.orders.find_one({
            '_id': ObjectId(order_id),
            'user_id': str(request.user.id)
        })
    except Exception:
        order = None

    if not order:
        return redirect('my_orders')

    order['id'] = str(order['_id'])

    return render(request, 'orders/order_detail.html', {
        'order': order
    })


@login_required
def cancel_order(request, order_id):
    if request.method == 'POST':
        try:
            db.orders.update_one(
                {
                    '_id': ObjectId(order_id),
                    'user_id': str(request.user.id),
                    'status': 'Placed'
                },
                {
                    '$set': {
                        'status': 'Cancelled'
                    }
                }
            )
        except Exception:
            pass

    return redirect('my_orders')
@staff_member_required
def admin_order_list(request):
    orders = list(
        db.orders.find().sort('_id', -1)
    )

    for order in orders:
        order['id'] = str(order['_id'])

    return render(request, 'orders/admin_orders.html', {
        'orders': orders
    })


@staff_member_required
def update_order_status(request, order_id):

    allowed_statuses = [
        'Processing',
        'Shipped',
        'Delivered'
    ]

    if request.method == 'POST':
        new_status = request.POST.get('status', '')

        if new_status in allowed_statuses:
            try:
                db.orders.update_one(
                    {
                        '_id': ObjectId(order_id),
                        'status': {
                            '$in': ['Placed', 'Processing', 'Shipped']
                        }
                    },
                    {
                        '$set': {
                            'status': new_status
                        }
                    }
                )
            except Exception:
                pass

    return redirect('admin_order_list')