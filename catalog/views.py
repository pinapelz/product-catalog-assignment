from this import s

from django.core.paginator import Paginator
from django.shortcuts import render
from django.conf import settings
from django.db.models import Q


from .models import Category, Product, Tag


def index(request):
    """
    List all products with optional filtering by search query, category, and tags.
    Results are paginated based on the PAGE_SIZE setting.
    """
    products = Product.objects.all()\
        .select_related("category")\
        .prefetch_related("tags")

    # if search_query empty assume its a wildcard search for all products
    search_query = request.GET.get("q", "").strip()
    category_id = request.GET.get("category", "").strip()
    tag_ids = request.GET.getlist("tag")

    if search_query:
        # if the search query shows up in either the description or name, filter by it
        products = products.filter(Q(description__icontains=search_query) | Q(name__icontains=search_query))

    # filter by category and tags if they are provided and valid
    if category_id:
        if category_id.isdigit():
            products = products.filter(category_id=category_id)
        else:
            products = products.none()

    for tag_id in tag_ids:
        if tag_id and tag_id.isdigit():
            products = products.filter(tags__id=tag_id)
        else:
            products = products.none()

    # distinct() to avoid duplicates, and order_by to show a consistent order
    products = products.distinct().order_by("id")

    paginator = Paginator(products, settings.PAGE_SIZE)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    # normalize selected tag ids to strings for easy template comparison
    selected_tag_ids = []
    for tag_id in tag_ids:
        if tag_id and tag_id.isdigit():
            selected_tag_ids.append(str(tag_id))

    context = {
        "products": page_obj.object_list,
        "page_obj": page_obj,
        "categories": Category.objects.all().order_by("name"),
        "tags": Tag.objects.all().order_by("name"),
        "selected_query": search_query,
        "selected_category": category_id,
        "selected_tag_ids": selected_tag_ids,
    }
    return render(request, "catalog/index.html", context)
