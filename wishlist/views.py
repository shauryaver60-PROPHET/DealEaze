from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from bson import ObjectId
from DealEaze.db import db


def add_to_wishlist(request, product_id):
    wishlist = request.session.get('wishlist', [])

    if product_id not in wishlist:
        wishlist.append(product_id)

    request.session['wishlist'] = wishlist
    request.session.modified = True

    return redirect('home')

@login_required
def view_wishlist(request):
    wishlist = request.session.get('wishlist', [])

    wishlist_products = []

    for product_id in wishlist:
        try:
            product = db.products.find_one({
                '_id': ObjectId(product_id)
            })

            if product:
                product['id'] = str(product['_id'])
                wishlist_products.append(product)

        except Exception:
            continue

    return render(request, 'wishlist/wishlist.html', {
        'wishlist_products': wishlist_products
    })


def remove_from_wishlist(request, product_id):
    wishlist = request.session.get('wishlist', [])

    if product_id in wishlist:
        wishlist.remove(product_id)

    request.session['wishlist'] = wishlist
    request.session.modified = True

    return redirect('view_wishlist')
