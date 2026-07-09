"""
Catalog views for the product search functionality.
"""

from django.core.paginator import Paginator
from django.shortcuts import render
from django.conf import settings

from .models import Category, Tag
from .filters import filter_products


def index(request):
    """
    List all products with optional filtering by search query, category, and tags.
    Results are paginated based on the PAGE_SIZE setting.
    """
    products = filter_products(request.GET)

    # Pagination logic
    paginator = Paginator(products, settings.PAGE_SIZE)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    # Re-construct the context for filling in pagination link templates
    search_query = request.GET.get("q", "").strip()
    category_id = request.GET.get("category", "").strip()
    selected_tag_ids = request.GET.getlist("tag")
    filters_query = request.GET.copy()
    filters_query.pop("page", None)

    context = {
        "products": page_obj.object_list,
        "page_obj": page_obj,
        "categories": Category.objects.all().order_by("name"),
        "tags": Tag.objects.all().order_by("name"),
        "selected_query": search_query,
        "selected_category": category_id,
        "selected_tag_ids": selected_tag_ids,
        "filters_query_string": filters_query.urlencode(),
    }
    return render(request, "catalog/index.html", context)
