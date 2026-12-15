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
            response, f"{reverse('login')}?next={new_post_url}"
        )

    def test_logged_in_user_can_save_a_draft(self):
        self.client.force_login(self.author)
        response = self.client.post(
            reverse("post_new"),
            {"title": "My first post", "text": "Hello, blog!"},
        )

        post = Post.objects.get(title="My first post")
        self.assertEqual(post.author, self.author)
        self.assertIsNone(post.published_date)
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

    def test_draft_edit_publish_and_delete(self):
        self.client.force_login(self.author)
        pk = self.draft.pk
        self.assertContains(self.client.get(reverse("post_draft_list")), self.draft.title)
        edit = reverse("post_edit", args=[pk])
        self.assertContains(self.client.get(edit), self.draft.text)
        self.client.post(edit, {"title": "Revised", "text": "New version"})
        self.draft.refresh_from_db()
        self.assertIsNone(self.draft.published_date)
        publish = reverse("post_publish", args=[pk])
        self.assertEqual(self.client.get(publish).status_code, 405)
        self.client.post(publish)
        self.assertContains(self.client.get("/"), "Revised")
        self.client.post(reverse("post_remove", args=[pk]))
        self.assertFalse(Post.objects.filter(pk=pk).exists())

    def test_comment_moderation(self):
        pk = self.published.pk
        url = reverse("add_comment_to_post", args=[pk])
        detail = reverse("post_detail", args=[pk])
        self.assertContains(self.client.get(url), "Your name")
        self.client.post(url, {"author": "Reader", "text": "Nice post!", "approved_comment": True})
        comment = self.published.comments.get()
        self.assertFalse(comment.approved_comment)
        self.assertNotContains(self.client.get(detail), comment.text)
        self.assertContains(self.client.get("/"), "Comments: 0")
        approve = reverse("comment_approve", args=[comment.pk])
        self.assertEqual(self.client.post(approve).status_code, 302)
        self.client.force_login(self.author)
        self.assertContains(self.client.get(detail), "Pending approval")
        self.client.post(approve)
        self.client.logout()
        self.assertContains(self.client.get(detail), comment.text)
        self.assertContains(self.client.get("/"), "Comments: 1")
        self.client.force_login(self.author)
        self.client.post(reverse("comment_remove", args=[comment.pk]))
        self.assertFalse(self.published.comments.exists())

    def test_other_writer_cannot_manage_posts(self):
        self.client.force_login(get_user_model().objects.create_user(username="other"))
        for name in ("post_detail", "post_edit", "post_remove", "post_publish", "add_comment_to_post"):
            response = self.client.post(reverse(name, args=[self.draft.pk]))
            self.assertEqual(response.status_code, 404)
        self.assertNotContains(self.client.get(reverse("post_draft_list")), self.draft.title)
        comment = self.published.comments.create(author="Reader", text="Private")
        for name in ("comment_approve", "comment_remove"):
            self.assertEqual(self.client.post(reverse(name, args=[comment.pk])).status_code, 404)

    def test_login_and_logout(self):
        self.author.set_password("test-only-pass")
        self.author.save()
        response = self.client.post(reverse("login"), {
            "username": self.author.username, "password": "test-only-pass"
        }, follow=True)
        self.assertContains(response, "Log out")
        self.assertContains(self.client.post(reverse("logout"), follow=True), "Log in")
