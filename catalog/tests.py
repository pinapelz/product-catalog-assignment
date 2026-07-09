"""
Tests for the catalog views
"""

from django.test import TestCase

from catalog.models import Category, Product, Tag


class IndexViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        """
        Set up test data for the IndexViewTests.
        """
        cls.food = Category.objects.create(name="Food")
        cls.drinks = Category.objects.create(name="Drinks")
        cls.cheap = Tag.objects.create(name="cheap")
        cls.organic = Tag.objects.create(name="organic")
        cls.apple = Product.objects.create(
            name="Apple",
            description="A fresh red apple",
            category=cls.food,
        )
        cls.apple.tags.add(cls.organic)

        cls.banana = Product.objects.create(
            name="Banana",
            description="A yellow banana",
            category=cls.food,
        )
        cls.banana.tags.add(cls.cheap)

        cls.coffee = Product.objects.create(
            name="Coffee",
            description="Hot coffee",
            category=cls.drinks,
        )
        cls.coffee.tags.add(cls.cheap, cls.organic)

    def test_list_all_products(self):
        """
        Check that all items are listed when no filters are applied.
        """
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["products"]), 3)

    def test_search_name(self):
        """
        Test searching by name returns the correct product.
        """
        response = self.client.get("/?q=apple")
        self.assertEqual({p.pk for p in response.context["products"]}, {self.apple.pk})

    def test_search_by_description_case_insensitive(self):
        """
        Test searching by description is case-insensitive.
        """
        response = self.client.get("/?q=YELLOW")
        # note: pk = primary key of model
        self.assertEqual({p.pk for p in response.context["products"]}, {self.banana.pk})

    def test_filter_by_category(self):
        """
        Filtering by category should return the correct products.
        """
        response = self.client.get(f"/?category={self.drinks.id}")
        self.assertEqual({p.pk for p in response.context["products"]}, {self.coffee.pk})

    def test_filter_by_single_tag(self):
        """
        Filtering by a single tag should return the correct products.
        """
        response = self.client.get(f"/?tag={self.organic.id}")
        self.assertEqual(
            {p.pk for p in response.context["products"]},
            {self.apple.pk, self.coffee.pk},
        )

    def test_filter_by_multiple_tags(self):
        """
        Filtering by multiple tags should return items that have all the specified tags.
        """
        response = self.client.get(f"/?tag={self.cheap.id}&tag={self.organic.id}")
        self.assertEqual({p.pk for p in response.context["products"]}, {self.coffee.pk})

    def test_non_existent_tag_returns_no_products(self):
        """
        Filtering by a non-existent tag should return no products/results.
        """
        response = self.client.get("/?tag=invalid")
        self.assertEqual(list(response.context["products"]), [])

    def test_invalid_tag(self):
        """
        Filtering by an invalid tag should return no products/results.
        """
        response = self.client.get("/?tag=&*#*NDUJWIR")
        self.assertEqual(list(response.context["products"]), [])

    def test_non_existent_category(self):
        """
        Filtering by a non-existent category should return no products/results.
        """
        response = self.client.get("/?category=invalid")
        self.assertEqual(list(response.context["products"]), [])

    def test_invalid_category(self):
        """
        Filtering by an invalid category should return no products/results.
        """
        response = self.client.get("/?category=abc123")
        self.assertEqual(list(response.context["products"]), [])

    def test_context_contains_categories_and_tags(self):
        """
        Ensure that context contains the full list of categories and tags.
        """
        response = self.client.get("/")
        self.assertEqual(
            [c.name for c in response.context["categories"]], ["Drinks", "Food"]
        )
        self.assertEqual(
            [t.name for t in response.context["tags"]], ["cheap", "organic"]
        )

    def test_selected_filters_persist_in_context(self):
        """
        Ensure that selected filters are passed back to the context.
        """
        response = self.client.get(
            f"/?q=apple&category={self.food.id}&tag={self.organic.id}"
        )
        self.assertEqual(response.context["selected_query"], "apple")
        self.assertEqual(response.context["selected_category"], str(self.food.id))
        self.assertEqual(response.context["selected_tag_ids"], [str(self.organic.id)])
