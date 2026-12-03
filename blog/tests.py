from django.test import TestCase

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Post


class BlogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = get_user_model().objects.create_user(username="writer")
        now = timezone.now()
        cls.published = Post.objects.create(
            author=cls.author,
            title="Published post",
            text="Hello, readers!",
            published_date=now - timedelta(days=1),
        )
        cls.draft = Post.objects.create(
            author=cls.author, title="Draft post", text="Work in progress."
        )
        cls.future = Post.objects.create(
            author=cls.author,
            title="Scheduled post",
            text="Coming tomorrow.",
            published_date=now + timedelta(days=1),
        )

    def test_homepage_shows_only_published_posts(self):
        response = self.client.get(reverse("post_list"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["posts"]), [self.published])

    def test_detail_page_shows_published_post(self):
        response = self.client.get(reverse("post_detail", args=[self.published.pk]))

        self.assertContains(response, self.published.title)
        self.assertContains(response, self.published.text)

    def test_draft_and_scheduled_detail_pages_return_404(self):
        for post in (self.draft, self.future):
            with self.subTest(title=post.title):
                response = self.client.get(reverse("post_detail", args=[post.pk]))
                self.assertEqual(response.status_code, 404)

    def test_anonymous_visitor_is_redirected_to_login(self):
        new_post_url = reverse("post_new")
        response = self.client.get(new_post_url)

        self.assertRedirects(
            response, f"{reverse('admin:login')}?next={new_post_url}"
        )

    def test_logged_in_user_can_publish_a_post(self):
        self.client.force_login(self.author)
        response = self.client.post(
            reverse("post_new"),
            {"title": "My first post", "text": "Hello, blog!"},
        )

        post = Post.objects.get(title="My first post")
        self.assertEqual(post.author, self.author)
        self.assertIsNotNone(post.published_date)
        self.assertRedirects(response, reverse("post_detail", args=[post.pk]))

    def test_new_post_requires_a_title(self):
        self.client.force_login(self.author)
        post_count = Post.objects.count()

        response = self.client.post(
            reverse("post_new"),
            {"title": "", "text": "A post with no title."},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("title", response.context["form"].errors)
        self.assertEqual(Post.objects.count(), post_count)
