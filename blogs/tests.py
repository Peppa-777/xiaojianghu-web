from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import BlogPost

User = get_user_model()


class BlogPostModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.alice = User.objects.create_user(username="alice", password="alice-pass-123")
        cls.post = BlogPost.objects.create(
            title="第一篇", text="文章正文", owner=cls.alice
        )

    def test_str_returns_title(self):
        self.assertEqual(str(self.post), "第一篇")

    def test_get_absolute_url_points_to_detail(self):
        self.assertEqual(
            self.post.get_absolute_url(),
            reverse("blogs:post_detail", args=[self.post.pk]),
        )

    def test_post_has_owner(self):
        self.assertEqual(self.post.owner, self.alice)
        self.assertIn(self.post, self.alice.blog_posts.all())

    def test_deleting_owner_deletes_posts(self):
        self.alice.delete()
        self.assertFalse(BlogPost.objects.filter(pk=self.post.pk).exists())

    def test_model_ordering_is_chronological(self):
        later = BlogPost.objects.create(title="第二篇", text="正文", owner=self.alice)
        now = timezone.now()
        BlogPost.objects.filter(pk=self.post.pk).update(
            date_added=now - timedelta(days=1)
        )
        BlogPost.objects.filter(pk=later.pk).update(date_added=now)
        self.assertEqual(
            list(BlogPost.objects.values_list("title", flat=True)),
            ["第一篇", "第二篇"],
        )


class BlogPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.alice = User.objects.create_user(username="alice", password="alice-pass-123")
        cls.bob = User.objects.create_user(username="bob", password="bob-pass-123")
        cls.alice_post = BlogPost.objects.create(
            title="Alice 的文章", text="这是 alice 写的正文。", owner=cls.alice
        )
        cls.bob_post = BlogPost.objects.create(
            title="Bob 的文章", text="这是 bob 写的正文。", owner=cls.bob
        )
        now = timezone.now()
        BlogPost.objects.filter(pk=cls.alice_post.pk).update(
            date_added=now - timedelta(days=2)
        )
        BlogPost.objects.filter(pk=cls.bob_post.pk).update(
            date_added=now - timedelta(days=1)
        )

    # ----- public reading -----
    def test_home_page_is_public(self):
        response = self.client.get(reverse("blogs:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Alice 的文章")
        self.assertContains(response, "Bob 的文章")

    def test_home_lists_posts_in_chronological_order(self):
        response = self.client.get(reverse("blogs:home"))
        posts = list(response.context["posts"])
        self.assertEqual(posts, [self.alice_post, self.bob_post])
        self.assertLess(
            response.content.index("Alice 的文章".encode()),
            response.content.index("Bob 的文章".encode()),
        )

    def test_detail_page_is_public(self):
        response = self.client.get(
            reverse("blogs:post_detail", args=[self.alice_post.pk])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "这是 alice 写的正文。")
        self.assertContains(response, "alice")

    def test_missing_detail_returns_404(self):
        response = self.client.get(reverse("blogs:post_detail", args=[99999]))
        self.assertEqual(response.status_code, 404)

    # ----- creating posts -----
    def test_anonymous_user_is_redirected_from_new_post(self):
        url = reverse("blogs:new_post")
        get_response = self.client.get(url)
        post_response = self.client.post(url, {"title": "匿名", "text": "不应保存"})
        self.assertEqual(get_response.status_code, 302)
        self.assertTrue(get_response.url.startswith(reverse("blogs:login")))
        self.assertEqual(post_response.status_code, 302)
        self.assertFalse(BlogPost.objects.filter(title="匿名").exists())

    def test_logged_in_user_can_create_post(self):
        self.client.force_login(self.alice)
        response = self.client.post(
            reverse("blogs:new_post"),
            {"title": "新文章", "text": "新文章正文"},
        )
        post = BlogPost.objects.get(title="新文章")
        self.assertRedirects(response, post.get_absolute_url())
        self.assertEqual(post.owner, self.alice)
        self.assertEqual(post.text, "新文章正文")
        self.assertIsNotNone(post.date_added)

    def test_create_post_ignores_forged_owner(self):
        self.client.force_login(self.alice)
        self.client.post(
            reverse("blogs:new_post"),
            {"title": "伪造作者", "text": "正文", "owner": self.bob.pk},
        )
        post = BlogPost.objects.get(title="伪造作者")
        self.assertEqual(post.owner, self.alice)

    def test_create_post_requires_title_and_text(self):
        self.client.force_login(self.alice)
        response = self.client.post(
            reverse("blogs:new_post"), {"title": "", "text": ""}
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.assertFalse(BlogPost.objects.filter(title="").exists())

    # ----- editing posts and ownership protection -----
    def test_anonymous_user_cannot_edit(self):
        url = reverse("blogs:edit_post", args=[self.alice_post.pk])
        get_response = self.client.get(url)
        post_response = self.client.post(url, {"title": "篡改", "text": "篡改"})
        self.assertEqual(get_response.status_code, 302)
        self.assertEqual(post_response.status_code, 302)
        self.alice_post.refresh_from_db()
        self.assertEqual(self.alice_post.title, "Alice 的文章")

    def test_owner_can_open_and_submit_edit_form(self):
        self.client.force_login(self.alice)
        url = reverse("blogs:edit_post", args=[self.alice_post.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        response = self.client.post(url, {"title": "修改后的标题", "text": "修改后的正文"})
        self.assertRedirects(
            response, reverse("blogs:post_detail", args=[self.alice_post.pk])
        )
        self.alice_post.refresh_from_db()
        self.assertEqual(self.alice_post.title, "修改后的标题")
        self.assertEqual(self.alice_post.text, "修改后的正文")
        self.assertEqual(self.alice_post.owner, self.alice)

    def test_edit_form_cannot_change_owner(self):
        self.client.force_login(self.alice)
        url = reverse("blogs:edit_post", args=[self.alice_post.pk])
        self.client.post(
            url,
            {"title": "仍属于 alice", "text": "正文", "owner": self.bob.pk},
        )
        self.alice_post.refresh_from_db()
        self.assertEqual(self.alice_post.owner, self.alice)

    def test_non_owner_cannot_open_edit_page(self):
        self.client.force_login(self.bob)
        response = self.client.get(
            reverse("blogs:edit_post", args=[self.alice_post.pk])
        )
        self.assertEqual(response.status_code, 403)
        self.assertContains(response, "你只能编辑自己发布的文章。", status_code=403)

    def test_non_owner_cannot_submit_edit(self):
        self.client.force_login(self.bob)
        response = self.client.post(
            reverse("blogs:edit_post", args=[self.alice_post.pk]),
            {"title": "被 bob 篡改", "text": "不应生效"},
        )
        self.assertEqual(response.status_code, 403)
        self.alice_post.refresh_from_db()
        self.assertEqual(self.alice_post.title, "Alice 的文章")
        self.assertEqual(self.alice_post.text, "这是 alice 写的正文。")

    def test_edit_missing_post_returns_404(self):
        self.client.force_login(self.alice)
        response = self.client.get(reverse("blogs:edit_post", args=[99999]))
        self.assertEqual(response.status_code, 404)

    def test_edit_invalid_form_keeps_original_content(self):
        self.client.force_login(self.alice)
        response = self.client.post(
            reverse("blogs:edit_post", args=[self.alice_post.pk]),
            {"title": "", "text": ""},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.alice_post.refresh_from_db()
        self.assertEqual(self.alice_post.title, "Alice 的文章")


class AuthTests(TestCase):
    def test_register_creates_user_and_logs_in(self):
        response = self.client.post(
            reverse("blogs:register"),
            {
                "username": "newuser",
                "password1": "Safe-pass-2026",
                "password2": "Safe-pass-2026",
            },
        )
        self.assertRedirects(response, reverse("blogs:home"))
        user = User.objects.get(username="newuser")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_register_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse("blogs:register"),
            {
                "username": "newuser",
                "password1": "Safe-pass-2026",
                "password2": "Different-pass-2026",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.assertFalse(User.objects.filter(username="newuser").exists())

    def test_login_and_logout_flow(self):
        User.objects.create_user(username="carol", password="carol-pass-123")
        login_response = self.client.post(
            reverse("blogs:login"),
            {"username": "carol", "password": "carol-pass-123"},
        )
        self.assertRedirects(login_response, reverse("blogs:home"))
        self.assertEqual(self.client.get(reverse("blogs:new_post")).status_code, 200)
        logout_response = self.client.post(reverse("blogs:logout"))
        self.assertRedirects(logout_response, reverse("blogs:home"))
        self.assertEqual(self.client.get(reverse("blogs:new_post")).status_code, 302)


class AdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser(
            username="admin", email="admin@example.com", password="admin-pass-123"
        )
        cls.alice = User.objects.create_user(username="alice", password="alice-pass-123")

    def test_admin_changelist_requires_staff(self):
        self.client.force_login(self.alice)
        response = self.client.get(reverse("admin:blogs_blogpost_changelist"))
        self.assertEqual(response.status_code, 302)

    def test_admin_can_add_post_from_admin_site(self):
        self.client.force_login(self.admin)
        response = self.client.post(
            reverse("admin:blogs_blogpost_add"),
            {"title": "后台发布的文章", "text": "通过 Admin 录入。", "owner": self.alice.pk},
        )
        self.assertEqual(response.status_code, 302)
        post = BlogPost.objects.get(title="后台发布的文章")
        self.assertEqual(post.owner, self.alice)

    def test_admin_change_list_shows_posts(self):
        post = BlogPost.objects.create(
            title="后台可见的文章", text="正文", owner=self.alice
        )
        self.client.force_login(self.admin)
        response = self.client.get(reverse("admin:blogs_blogpost_changelist"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, post.title)
