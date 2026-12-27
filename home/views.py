
import logging

from django.shortcuts import render
from pymongo.errors import PyMongoError

from DealEaze.db import db

logger = logging.getLogger(__name__)


def home(request):
    try:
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
                    sum(float(review.get("rating", 0)) for review in reviews)
                    / len(reviews),
                    1
                )
            else:
                product["average_rating"] = 0

    except PyMongoError:
        logger.exception("MongoDB error while loading homepage")
        products = []

    return render(
        request,
        "home/index.html",
        {"products": products}
    )
