
from bson import ObjectId
from django.shortcuts import render, redirect
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from DealEaze.db import db


# PRODUCT LISTING, SEARCH, FILTERING AND SORTING
def product_list(request):
    search_query = request.GET.get('q', '').strip()
    selected_category = request.GET.get('category', '').strip()
    sort_option = request.GET.get('sort', '')

    query = {}

    if search_query:
        query['$or'] = [
            {
                'name': {
                    '$regex': search_query,
                    '$options': 'i'
                }
            },
            {
                'category': {
                    '$regex': search_query,
                    '$options': 'i'
                }
            }
        ]

    if selected_category:
        query['category'] = selected_category

    sort_mapping = {
        'price_low': ('price', 1),
        'price_high': ('price', -1),
        'name_asc': ('name', 1),
        'name_desc': ('name', -1)
    }

    products_cursor = db.products.find(query)

    if sort_option in sort_mapping:
        field, direction = sort_mapping[sort_option]
        products_cursor = products_cursor.sort(field, direction)

    products = list(products_cursor)

    for product in products:
        product['id'] = str(product['_id'])

    categories = db.products.distinct('category')

    return render(request, 'products/product_list.html', {
        'products': products,
        'search_query': search_query,
        'categories': categories,
        'selected_category': selected_category,
        'sort_option': sort_option
    })


# PRODUCT DETAILS, REVIEWS AND RELATED PRODUCTS
def product_detail(request, product_id):
    try:
        product = db.products.find_one({
            '_id': ObjectId(product_id)
        })
    except Exception:
        product = None

    if not product:
        return redirect('home')

    product['id'] = str(product['_id'])

    # Fetch product reviews
    reviews = list(
        db.reviews.find({
            'product_id': product_id
        }).sort('_id', -1)
    )

    # Calculate average rating
    total_reviews = len(reviews)

    if total_reviews > 0:
        average_rating = round(
            sum(review['rating'] for review in reviews) / total_reviews,
            1
        )
    else:
        average_rating = 0

    # Find logged-in user's review
    user_review = None

    if request.user.is_authenticated:
        user_review = db.reviews.find_one({
            'product_id': product_id,
            'user_id': str(request.user.id)
        })

    # Fetch related products from the same category
    related_products = list(
        db.products.find({
            'category': product.get('category'),
            '_id': {
                '$ne': ObjectId(product_id)
            }
        }).limit(4)
    )

    # Convert MongoDB IDs into strings
    for related_product in related_products:
        related_product['id'] = str(related_product['_id'])

    return render(request, 'products/product_detail.html', {
        'product': product,
        'reviews': reviews,
        'average_rating': average_rating,
        'total_reviews': total_reviews,
        'user_review': user_review,
        'related_products': related_products
    })


# ADMIN PRODUCT LIST
@staff_member_required
def admin_product_list(request):
    products = list(db.products.find())

    for product in products:
        product['id'] = str(product['_id'])

    return render(request, 'products/admin_products.html', {
        'products': products
    })


# ADD PRODUCT
@staff_member_required
def add_product(request):
    if request.method == 'POST':

        name = request.POST.get('name', '').strip()
        category = request.POST.get('category', '').strip()
        description = request.POST.get('description', '').strip()
        image = request.POST.get('image', '').strip()

        try:
            price = float(request.POST.get('price', 0))
            stock = int(request.POST.get('stock', -1))
        except (ValueError, TypeError):
            return render(request, 'products/add_product.html', {
                'error': 'Please enter valid price and stock values.'
            })

        if not all([name, category, description, image]):
            return render(request, 'products/add_product.html', {
                'error': 'Please fill in all fields.'
            })

        if price <= 0 or stock < 0:
            return render(request, 'products/add_product.html', {
                'error': 'Price must be positive and stock cannot be negative.'
            })

        db.products.insert_one({
            'name': name,
            'category': category,
            'price': price,
            'stock': stock,
            'description': description,
            'image': image
        })

        return redirect('admin_product_list')

    return render(request, 'products/add_product.html')


# EDIT PRODUCT
@staff_member_required
def edit_product(request, product_id):

    try:
        product = db.products.find_one({
            '_id': ObjectId(product_id)
        })
    except Exception:
        product = None

    if not product:
        return redirect('admin_product_list')

    product['id'] = str(product['_id'])

    if request.method == 'POST':

        name = request.POST.get('name', '').strip()
        category = request.POST.get('category', '').strip()
        description = request.POST.get('description', '').strip()
        image = request.POST.get('image', '').strip()

        try:
            price = float(request.POST.get('price', 0))
            stock = int(request.POST.get('stock', -1))
        except (ValueError, TypeError):
            return render(request, 'products/edit_product.html', {
                'product': product,
                'error': 'Please enter valid price and stock values.'
            })

        if not all([name, category, description, image]):
            return render(request, 'products/edit_product.html', {
                'product': product,
                'error': 'Please fill in all fields.'
            })

        if price <= 0 or stock < 0:
            return render(request, 'products/edit_product.html', {
                'product': product,
                'error': 'Price must be positive and stock cannot be negative.'
            })

        db.products.update_one(
            {'_id': ObjectId(product_id)},
            {
                '$set': {
                    'name': name,
                    'category': category,
                    'price': price,
                    'stock': stock,
                    'description': description,
                    'image': image
                }
            }
        )

        return redirect('admin_product_list')

    return render(request, 'products/edit_product.html', {
        'product': product
    })


# DELETE PRODUCT
@staff_member_required
def delete_product(request, product_id):

    if request.method == 'POST':
        try:
            db.products.delete_one({
                '_id': ObjectId(product_id)
            })
        except Exception:
            pass

    return redirect('admin_product_list')


# SUBMIT OR UPDATE PRODUCT REVIEW
@login_required
def submit_review(request, product_id):

    if request.method == 'POST':

        try:
            product = db.products.find_one({
                '_id': ObjectId(product_id)
            })
        except Exception:
            product = None

        if not product:
            return redirect('home')

        try:
            rating = int(request.POST.get('rating', 0))
        except (ValueError, TypeError):
            rating = 0

        comment = request.POST.get('comment', '').strip()

        if rating < 1 or rating > 5 or not comment:
            messages.error(
                request,
                'Please provide a valid rating and review.'
            )
            return redirect(
                'product_detail',
                product_id=product_id
            )

        db.reviews.update_one(
            {
                'product_id': product_id,
                'user_id': str(request.user.id)
            },
            {
                '$set': {
                    'product_id': product_id,
                    'user_id': str(request.user.id),
                    'username': request.user.username,
                    'rating': rating,
                    'comment': comment
                }
            },
            upsert=True
        )

        messages.success(
            request,
            'Your review has been submitted!'
        )

    return redirect(
        'product_detail',
        product_id=product_id
    )
