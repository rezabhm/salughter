from django.test import TestCase
from rest_framework.test import APIClient
from django.urls import reverse
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from apps.accounts.models import CustomUser
from apps.product.models import Product, ProductCategory, Unit


class ProductViewsTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

        # Users
        self.admin_user = CustomUser.objects.create_superuser(
            username='admin', email='admin@example.com', password='adminpass123'
        )
        self.regular_user = CustomUser.objects.create_user(
            username='user', email='user@example.com', password='userpass123'
        )

        # Sample models
        self.unit = Unit.objects.create(name='Test Unit', slug='test-unit')
        self.product_category = ProductCategory.objects.create(name='Test Category', slug='test-category')
        self.product = Product.objects.create(
            name='Test Product', code='TP001', category=self.product_category, slug='test-product'
        )
        self.product.units.add(self.unit)

        # Authenticated clients
        self.admin_client = APIClient()
        self.user_client = APIClient()
        self.admin_client.credentials(HTTP_AUTHORIZATION=f'Bearer {RefreshToken.for_user(self.admin_user).access_token}')
        self.user_client.credentials(HTTP_AUTHORIZATION=f'Bearer {RefreshToken.for_user(self.regular_user).access_token}')

    # Helpers
    def create_new_unit(self, name='New Unit', slug='new-unit'):
        return {'name': name, 'slug': slug}

    def create_new_category(self, name='New Category', slug='new-category'):
        return {'name': name, 'slug': slug}

    def create_new_product(self, name='New Product', code='NP001', slug='new-product'):
        return {
            'name': name,
            'code': code,
            'slug': slug,
            'category': self.product_category.id,
            'units': [self.unit.id]
        }

    # ------------------ UNIT TESTS ------------------
    def test_admin_crud_unit(self):
        # Create
        response = self.admin_client.post(reverse('admin-unit-list'), self.create_new_unit(), format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        # Retrieve
        response = self.admin_client.get(reverse('admin-unit-detail', kwargs={'slug': self.unit.slug}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Update
        response = self.admin_client.put(reverse('admin-unit-detail', kwargs={'slug': self.unit.slug}),
                                         {'name': 'Updated Unit', 'slug': 'updated-unit'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.unit.refresh_from_db()
        self.assertEqual(self.unit.slug, 'updated-unit')
        # Partial Update
        response = self.admin_client.patch(reverse('admin-unit-detail', kwargs={'slug': self.unit.slug}),
                                           {'name': 'Partially Updated Unit'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.unit.refresh_from_db()
        self.assertEqual(self.unit.name, 'Partially Updated Unit')
        # Delete
        response = self.admin_client.delete(reverse('admin-unit-detail', kwargs={'slug': self.unit.slug}))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Unit.objects.count(), 0)

    def test_public_access_unit(self):
        response = self.user_client.get(reverse('unit-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response = self.user_client.get(reverse('unit-detail', kwargs={'slug': self.unit.slug}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_unauthenticated_unit_access(self):
        unauth_client = APIClient()
        response = unauth_client.get(reverse('unit-list'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # ------------------ PRODUCT CATEGORY TESTS ------------------
    def test_admin_crud_product_category(self):
        # Create
        response = self.admin_client.post(reverse('admin-product-category-list'), self.create_new_category(), format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        # Retrieve
        response = self.admin_client.get(reverse('admin-product-category-detail', kwargs={'slug': self.product_category.slug}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Update
        response = self.admin_client.put(reverse('admin-product-category-detail', kwargs={'slug': self.product_category.slug}),
                                         {'name': 'Updated Category', 'slug': 'updated-category'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product_category.refresh_from_db()
        self.assertEqual(self.product_category.slug, 'updated-category')
        # Partial Update
        response = self.admin_client.patch(reverse('admin-product-category-detail', kwargs={'slug': self.product_category.slug}),
                                           {'name': 'Partially Updated Category'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product_category.refresh_from_db()
        self.assertEqual(self.product_category.name, 'Partially Updated Category')
        # Delete (fails if products exist)
        response = self.admin_client.delete(reverse('admin-product-category-detail', kwargs={'slug': self.product_category.slug}))
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(ProductCategory.objects.count(), 1)

    def test_public_access_product_category(self):
        response = self.user_client.get(reverse('product-category-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response = self.user_client.get(reverse('product-category-detail', kwargs={'slug': self.product_category.slug}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_unauthenticated_product_category_access(self):
        unauth_client = APIClient()
        response = unauth_client.get(reverse('product-category-list'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # ------------------ PRODUCT TESTS ------------------
    def test_admin_crud_product(self):
        # Create
        response = self.admin_client.post(reverse('admin-product-list'), self.create_new_product(), format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        # Retrieve
        response = self.admin_client.get(reverse('admin-product-detail', kwargs={'slug': self.product.slug}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Update
        response = self.admin_client.put(reverse('admin-product-detail', kwargs={'slug': self.product.slug}),
                                         {'name': 'Updated Product', 'code': 'UP001', 'slug': 'updated-product',
                                          'category': self.product_category.id, 'units': [self.unit.id]}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product.refresh_from_db()
        self.assertEqual(self.product.slug, 'updated-product')
        # Partial Update
        response = self.admin_client.patch(reverse('admin-product-detail', kwargs={'slug': self.product.slug}),
                                           {'name': 'Partially Updated Product'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product.refresh_from_db()
        self.assertEqual(self.product.name, 'Partially Updated Product')
        # Delete
        response = self.admin_client.delete(reverse('admin-product-detail', kwargs={'slug': self.product.slug}))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_public_access_product(self):
        response = self.user_client.get(reverse('product-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response = self.user_client.get(reverse('product-detail', kwargs={'slug': self.product.slug}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_unauthenticated_product_access(self):
        unauth_client = APIClient()
        response = unauth_client.get(reverse('product-list'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
