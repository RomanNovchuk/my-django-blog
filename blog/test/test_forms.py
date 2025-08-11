from django.test import TestCase
from blog.forms import PostForm
from blog.models import Author
from django.contrib.auth.models import User

class PostFormTest(TestCase):
    def setUp(self):
        user = User.objects.create_user(username='testuser', password='12345')
        self.author = Author.objects.create(user=user)

    def test_post_form_valid_data(self):
        form_data = {
            'author': self.author.id,
            'title': 'New Post',
            'slug': 'new-post',
            'content': 'This is new post content',
            'published': True,
        }
        form = PostForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_post_form_no_title(self):
        form_data = {
            'author': self.author.id,
            'title': '',
            'slug': 'new-post',
            'content': 'This is new post content',
            'published': True,
        }
        form = PostForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)