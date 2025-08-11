from django.test import TestCase
from django.urls import reverse
from blog.models import Post, Author
from django.contrib.auth.models import User

class PostListViewTest(TestCase):
    def setUp(self):
        user = User.objects.create_user(username='testuser', password='12345')
        author = Author.objects.create(user=user)
        Post.objects.create(author=author, title='Test Post', slug='test-post', content='Test content')

    def test_post_list_status_code(self):
        url = reverse('post_list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_post_list_contains_post(self):
        url = reverse('post_list')
        response = self.client.get(url)
        self.assertContains(response, 'Test Post')