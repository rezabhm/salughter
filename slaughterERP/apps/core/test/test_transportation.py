from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import Contact, CustomUser, Role
from apps.core.models.ownership import City
from apps.core.models.transportation import Car, Driver
from apps.product.models import ProductCategory, Unit


class CoreTransportationViewsTestCase(TestCase):
    """
    Integration tests for Core Transportation module:
    - Driver
    - Car
    """

    # =========================
    # Setup
    # =========================
    def setUp(self):
        # API clients
        self.client = APIClient()
        self.admin_client = APIClient()
        self.user_client = APIClient()

        # Create users
        self.admin_user = self._create_superuser()
        self.regular_user = self._create_regular_user()

        # Authenticate clients
        self._authenticate_clients()

        # Create common entities
        self._create_base_entities()

    # =========================
    # Helpers
    # =========================
    def _create_superuser(self):
        return CustomUser.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpass123'
        )

    def _create_regular_user(self):
        return CustomUser.objects.create_user(
            username='user',
            email='user@example.com',
            password='userpass123'
        )

    def _authenticate_clients(self):
        admin_refresh = RefreshToken.for_user(self.admin_user)
        user_refresh = RefreshToken.for_user(self.regular_user)

        self.admin_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {admin_refresh.access_token}'
        )
        self.user_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {user_refresh.access_token}'
        )

    def _create_base_entities(self):
        """Create base units, roles, contacts, city, product category, driver, car"""
        self.unit = Unit.objects.create(name='Test Unit', slug='test-unit')
        self.role = Role.objects.create(role_name='Test Role', role_slug='test-role')
        self.role.units.add(self.unit)

        self.city = City.objects.create(name='Test City', car_code=111)
        self.product_category = ProductCategory.objects.create(name='Test Category', slug='test-category')

        self.contact = Contact.objects.create(name='Test Contact')
        self.contact.units.add(self.unit)

        self.driver = Driver.objects.create(slug='test-driver', contact=self.contact)

        self.car = Car.objects.create(
            city_code=self.city,
            product_category=self.product_category,
            driver=self.driver,
            slug='test-car'
        )

    def _create_contact_driver(self, contact_name='Temp Contact', driver_slug='temp-driver'):
        """Helper to create a contact and driver"""
        contact = Contact.objects.create(name=contact_name)
        contact.units.add(self.unit)
        driver = Driver.objects.create(slug=driver_slug, contact=contact)
        return contact, driver

    # =========================
    # Driver Tests
    # =========================
    def test_admin_crud_driver(self):
        # Create
        contact, _ = self._create_contact_driver()
        data = {'contact': contact.id, 'slug': 'new-driver'}
        response = self.admin_client.post(reverse('admin-driver-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Driver.objects.count(), 2)

        # Retrieve
        response = self.admin_client.get(reverse('admin-driver-detail', kwargs={'slug': self.driver.slug}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['slug'], self.driver.slug)

        # Update
        new_contact, _ = self._create_contact_driver('Updated Contact', 'updated-driver')
        data = {'contact': new_contact.id, 'slug': 'updated-driver'}
        response = self.admin_client.put(reverse('admin-driver-detail', kwargs={'slug': self.driver.slug}),
                                         data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.driver.refresh_from_db()
        self.assertEqual(self.driver.slug, 'updated-driver')

        # Partial Update
        data = {'slug': 'partial-driver'}
        response = self.admin_client.patch(reverse('admin-driver-detail', kwargs={'slug': self.driver.slug}),
                                           data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.driver.refresh_from_db()
        self.assertEqual(self.driver.slug, 'partial-driver')

        # Delete
        response = self.admin_client.delete(reverse('admin-driver-detail', kwargs={'slug': self.driver.slug}))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Driver.objects.count(), 1)  # only the new driver remains

    def test_public_driver_access(self):
        response = self.user_client.get(reverse('driver-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response = self.user_client.get(reverse('driver-detail', kwargs={'slug': self.driver.slug}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        unauth = APIClient()
        response = unauth.get(reverse('driver-list'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # =========================
    # Car Tests
    # =========================
    def test_admin_crud_car_and_change_relations(self):
        # Create
        contact, driver = self._create_contact_driver('Car Contact', 'car-driver')
        data = {
            'city_code': self.city.id,
            'product_category': self.product_category.id,
            'driver': driver.id,
            'slug': 'new-car',
            'alphabet': 'G'
        }
        response = self.admin_client.post(reverse('admin-car-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Car.objects.count(), 2)

        # Retrieve
        response = self.admin_client.get(reverse('admin-car-detail', kwargs={'slug': self.car.slug}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Update
        new_contact, new_driver = self._create_contact_driver('Update Contact', 'update-driver')
        data = {
            'city_code': self.city.id,
            'product_category': self.product_category.id,
            'driver': new_driver.id,
            'slug': 'updated-car',
            'alphabet': 'G'
        }
        response = self.admin_client.put(reverse('admin-car-detail', kwargs={'slug': self.car.slug}),
                                         data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.car.refresh_from_db()
        self.assertEqual(self.car.slug, 'updated-car')

        # Partial Update
        data = {'slug': 'partial-car', 'alphabet': 'G'}
        response = self.admin_client.patch(reverse('admin-car-detail', kwargs={'slug': self.car.slug}),
                                           data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.car.refresh_from_db()
        self.assertEqual(self.car.slug, 'partial-car')

        # Change Driver
        contact2, driver2 = self._create_contact_driver('Driver2', 'driver2')
        data = {'driver_id': driver2.id}
        response = self.admin_client.post(reverse('admin-car-change-driver', kwargs={'slug': self.car.slug}),
                                          data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.car.refresh_from_db()
        self.assertEqual(self.car.driver, driver2)

        # Change City
        new_city = City.objects.create(name='New City', car_code=222)
        data = {'city_id': new_city.id}
        response = self.admin_client.post(reverse('admin-car-change-city', kwargs={'slug': self.car.slug}),
                                          data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.car.refresh_from_db()
        self.assertEqual(self.car.city_code, new_city)

        # Change Product Category
        new_category = ProductCategory.objects.create(name='New Category', slug='new-category')
        data = {'product_category_id': new_category.id}
        response = self.admin_client.post(reverse('admin-car-change-product-category', kwargs={'slug': self.car.slug}),
                                          data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.car.refresh_from_db()
        self.assertEqual(self.car.product_category, new_category)

        # Delete
        response = self.admin_client.delete(reverse('admin-car-detail', kwargs={'slug': self.car.slug}))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Car.objects.count(), 1)

    def test_public_car_access(self):
        # Public list and retrieve
        response = self.user_client.get(reverse('car-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response = self.user_client.get(reverse('car-detail', kwargs={'slug': self.car.slug}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        unauth = APIClient()
        response = unauth.get(reverse('car-list'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
