"""
Catalog filters for the product search functionality.
"""
from django.db.models import Q

from .models import Product


def filter_products(query_params):
    products = Product.objects.all() \
        .select_related("category") \
        .prefetch_related("tags")

    # if search_query empty assume its a wildcard search for all products
    search_query = query_params.get("q", "").strip()
    category_id = query_params.get("category", "").strip()
    tag_ids = query_params.getlist("tag")

    if search_query:
        # if the search query shows up in either the description or name, filter by it
        products = products.filter(
            Q(description__icontains=search_query) | Q(name__icontains=search_query)
        )

    # filter by category and tags if they are provided and valid
    try:
        if category_id:
            products = products.filter(category_id=int(category_id))

        # make sure that the passed tag ids are valid integers
        tag_ids = [int(tag_id) for tag_id in tag_ids]

        # filter by tags if they are provided and valid
        for tag_id in tag_ids:
            products = products.filter(tags__id=tag_id)
    except ValueError:
        products = products.none()

    # distinct() to avoid duplicates, order_by to show a consistent order across queries
    return products.distinct().order_by("id")
