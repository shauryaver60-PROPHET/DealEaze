
from django.shortcuts import render
from DealEaze.db import db


def home(request):
    products = list(db.products.find())

    for product in products:
        product["id"] = str(product["_id"])

        # Fetch reviews for this product
        reviews = list(
            db.reviews.find({
                "product_id": product["id"]
            })
        )

        # Calculate total reviews
        product["review_count"] = len(reviews)

        # Calculate average rating
        if reviews:
            product["average_rating"] = round(
                sum(review["rating"] for review in reviews) / len(reviews),
                1
            )
        else:
            product["average_rating"] = 0

    return render(request, 'home/index.html', {
        'products': products
    })
