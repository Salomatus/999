from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.core.exceptions import ValidationError

from .models import Category, Product

User = get_user_model()


class CategoryModelTest(TestCase):
    """Тесты для модели Category"""

    def setUp(self):
        """Настройка тестовых данных"""
        self.category_data = {
            'name': 'Электроника',
            'description': 'Технические устройства и гаджеты'
        }
        self.category = Category.objects.create(**self.category_data)

    def test_category_creation(self):
        """Тест создания категории"""
        self.assertEqual(Category.objects.count(), 1)
        self.assertEqual(self.category.name, self.category_data['name'])
        self.assertEqual(self.category.description, self.category_data['description'])

    def test_category_string_representation(self):
        """Тест строкового представления категории"""
        expected_str = f"{self.category.name} {self.category.description}"
        self.assertEqual(str(self.category), expected_str)

    def test_category_verbose_names(self):
        """Тест verbose names"""
        self.assertEqual(Category._meta.verbose_name, "Категория")
        self.assertEqual(Category._meta.verbose_name_plural, "Категории")

    def test_category_field_verbose_names(self):
        """Тест verbose names полей категории"""
        name_field = Category._meta.get_field('name')
        description_field = Category._meta.get_field('description')

        self.assertEqual(name_field.verbose_name, "Наименование")
        self.assertEqual(description_field.verbose_name, "Описание")

    def test_category_field_help_text(self):
        """Тест help text полей категории"""
        name_field = Category._meta.get_field('name')
        description_field = Category._meta.get_field('description')

        self.assertEqual(name_field.help_text, "Укажите наименование")
        self.assertEqual(description_field.help_text, "Описание")

    def test_category_name_max_length(self):
        """Тест максимальной длины поля name"""
        max_length = Category._meta.get_field('name').max_length
        self.assertEqual(max_length, 150)

    def test_category_description_max_length(self):
        """Тест максимальной длины поля description"""
        max_length = Category._meta.get_field('description').max_length
        self.assertEqual(max_length, 150)


class ProductModelTest(TestCase):
    """Тесты для модели Product"""

    def setUp(self):
        """Настройка тестовых данных"""
        # Создаем пользователя
        self.user = User.objects.create_user(
            username='user',
            email='admin@example.com',
            password='1234qwe'
        )

        # Создаем категорию
        self.category = Category.objects.create(
            name='Тестовая категория',
            description='Описание тестовой категории'
        )

        # Данные для продукта
        self.product_data = {
            'name': 'Тестовый продукт',
            'description': 'Описание тестового продукта',
            'category': self.category,
            'price': '999.99',
            'owner': self.user
        }

        # Создаем продукт
        self.product = Product.objects.create(**self.product_data)

    def test_product_creation(self):
        """Тест создания продукта"""
        self.assertEqual(Product.objects.count(), 1)
        self.assertEqual(self.product.name, self.product_data['name'])
        self.assertEqual(self.product.description, self.product_data['description'])
        self.assertEqual(self.product.category, self.category)
        self.assertEqual(self.product.price, self.product_data['price'])
        self.assertEqual(self.product.owner, self.user)

    def test_product_string_representation(self):
        """Тест строкового представления продукта"""
        self.assertEqual(str(self.product), self.product_data['name'])

    def test_product_verbose_names(self):
        """Тест verbose names"""
        self.assertEqual(Product._meta.verbose_name, "продукт")
        self.assertEqual(Product._meta.verbose_name_plural, "продукты")

    def test_product_ordering(self):
        """Тест ordering в Meta классе"""
        self.assertEqual(Product._meta.ordering, ['name'])

    def test_product_permissions(self):
        """Тест кастомных permissions"""
        expected_permissions = [
            ("can_edit", "can edit"),
            ("can_edit_description", "can edit description"),
        ]
        self.assertEqual(Product._meta.permissions, expected_permissions)

    def test_product_field_verbose_names(self):
        """Тест verbose names полей продукта"""
        fields_verbose_names = {
            'name': "Модель",
            'description': "Описание продукта",
            'category': "Категория",
            'foto': "Фото",
            'date': "Дата выпуска",
            'price': "Стоимость",
            'created_at': "Дата создания",
            'updated_at': "Дата последнего изменения",
            'owner': "Производитель"
        }

        for field_name, expected_verbose in fields_verbose_names.items():
            field = Product._meta.get_field(field_name)
            self.assertEqual(field.verbose_name, expected_verbose)

    def test_product_field_help_text(self):
        """Тест help text полей продукта"""
        fields_help_text = {
            'name': "Укажите модель",
            'description': "Введите описание продукта",
            'category': "Продукт",
            'foto': "Загрузите фото",
            'date': "Укажите дату выпуска",
            'owner': "Укажите производителя"
        }

        for field_name, expected_help_text in fields_help_text.items():
            field = Product._meta.get_field(field_name)
            self.assertEqual(field.help_text, expected_help_text)

    def test_product_foreign_key_relationships(self):
        """Тест внешних ключей"""
        # Тест связи с Category
        self.assertEqual(self.product.category, self.category)

        # Тест related_name
        self.assertIn(self.product, self.category.products.all())

        # Тест связи с User
        self.assertEqual(self.product.owner, self.user)

    def test_product_price_decimal_places(self):
        """Тест decimal places для поля price"""
        price_field = Product._meta.get_field('price')
        self.assertEqual(price_field.decimal_places, 2)
        self.assertEqual(price_field.max_digits, 10)

    def test_product_auto_now_add(self):
        """Тест auto_now_add для created_at"""
        created_at_field = Product._meta.get_field('created_at')
        self.assertTrue(created_at_field.auto_now_add)

    def test_product_auto_now(self):
        """Тест auto_now для updated_at"""
        updated_at_field = Product._meta.get_field('updated_at')
        self.assertTrue(updated_at_field.auto_now)

    def test_product_on_delete_set_null(self):
        """Тест on_delete=SET_NULL для категории и владельца"""
        # Тест для категории
        self.category.delete()
        self.product.refresh_from_db()
        self.assertIsNone(self.product.category)

        # Тест для владельца
        self.user.delete()
        self.product.refresh_from_db()
        self.assertIsNone(self.product.owner)

    def test_product_blank_null_fields(self):
        """Тест полей с blank=True и null=True"""
        # Создаем продукт без опциональных полей
        product = Product.objects.create(
            name='Продукт без опциональных полей',
            description='Описание',
            price='100.00'
        )

        self.assertIsNone(product.category)
        self.assertIsNone(product.foto)
        self.assertIsNone(product.date)
        self.assertIsNone(product.owner)

    def test_product_name_max_length(self):
        """Тест максимальной длины поля name"""
        max_length = Product._meta.get_field('name').max_length
        self.assertEqual(max_length, 150)

    def test_product_description_max_length(self):
        """Тест максимальной длины поля description"""
        max_length = Product._meta.get_field('description').max_length
        self.assertEqual(max_length, 150)


class ProductCategoryRelationshipTest(TestCase):
    """Тесты отношений между Product и Category"""

    def setUp(self):
        self.category = Category.objects.create(
            name='Категория',
            description='Описание'
        )
        self.user = User.objects.create_user(
            username='testuser2',
            password='testpass123'
        )

    def test_category_products_related_name(self):
        """Тест related_name для связи категория-продукты"""
        product1 = Product.objects.create(
            name='Продукт 1',
            description='Описание 1',
            price='100.00',
            category=self.category,
            owner=self.user
        )
        product2 = Product.objects.create(
            name='Продукт 2',
            description='Описание 2',
            price='200.00',
            category=self.category,
            owner=self.user
        )

        # Проверяем, что продукты доступны через related_name
        category_products = self.category.products.all()
        self.assertEqual(category_products.count(), 2)
        self.assertIn(product1, category_products)
        self.assertIn(product2, category_products)


class ProductImageFieldTest(TestCase):
    """Тесты для поля изображения"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='imageuser',
            password='testpass123'
        )
        self.category = Category.objects.create(
            name='Категория',
            description='Описание'
        )

    def test_product_with_image(self):
        """Тест создания продукта с изображением"""
        # Создаем простое тестовое изображение
        image = SimpleUploadedFile(
            "test_image.jpg",
            b"file_content",
            content_type="image/jpeg"
        )

        product = Product.objects.create(
            name='Продукт с фото',
            description='Описание',
            price='150.00',
            category=self.category,
            owner=self.user,
            foto=image
        )

        self.assertIsNotNone(product.foto)
        self.assertTrue(product.foto.name.startswith('blog/foto/'))


class ProductManagerTest(TestCase):
    """Тесты для менеджера моделей и QuerySet"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='manageruser',
            password='testpass123'
        )
        self.category = Category.objects.create(
            name='Категория',
            description='Описание'
        )

        # Создаем несколько продуктов для тестирования ordering
        self.product_b = Product.objects.create(
            name='B Product',
            description='Описание B',
            price='100.00',
            category=self.category,
            owner=self.user
        )
        self.product_a = Product.objects.create(
            name='A Product',
            description='Описание A',
            price='200.00',
            category=self.category,
            owner=self.user
        )
        self.product_c = Product.objects.create(
            name='C Product',
            description='Описание C',
            price='300.00',
            category=self.category,
            owner=self.user
        )

    def test_product_ordering(self):
        """Тест правильности ordering"""
        products = Product.objects.all()
        self.assertEqual(products[0].name, 'A Product')
        self.assertEqual(products[1].name, 'B Product')
        self.assertEqual(products[2].name, 'C Product')
