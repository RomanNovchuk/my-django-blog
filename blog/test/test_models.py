from django.test import TestCase
from django.contrib.auth.models import User
from blog.models import Author, Post, Comment

class TestModels(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(username='testuser', password='12345')
        self.author = Author.objects.create(user=self.user, bio="Test bio")


        self.post = Post.objects.create(
            author=self.author,
            title='Test Post',
            slug='test-post',
            content='Test content',
            published=True
        )

    def test_author_str(self):
        self.assertEqual(str(self.author), 'testuser')

    def test_post_str(self):
        self.assertEqual(str(self.post), 'Test Post')

    def test_comment_creation(self):
        comment = Comment.objects.create(
            post=self.post,
            user=self.user,
            content='Test comment'
        )
        self.assertEqual(str(comment), 'Коментар від testuser')
        self.assertTrue(comment.is_parent())