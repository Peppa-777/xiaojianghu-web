from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from blogs.models import BlogPost

DEMO_USERS = [
    # username, email, initial password, is_superuser
    ("admin", "admin@example.com", "admin123456", True),
    ("alice", "alice@example.com", "alice123456", False),
    ("bob", "bob@example.com", "bob123456", False),
]

DEMO_POSTS = [
    (
        "开张第一篇",
        "欢迎来到我的博客。这里会记录学习 Django 的过程，也会分享一些日常的思考。\n\n"
        "如果你也正在学习 Web 开发，希望这些文字能给你一点帮助。",
        "admin",
    ),
    (
        "为什么选择 Django",
        "Django 自带后台、认证和表单，能帮助我们把想法快速变成可以使用的网站。\n\n"
        "接下来我会继续完善这个小博客，并把自己的学习笔记放进来。",
        "admin",
    ),
    (
        "周末读书笔记",
        "周末读了一本关于习惯养成的小书，印象最深的一点是：先让事情变得容易开始。\n\n"
        "下周打算从每天写两百字开始练习，也欢迎大家在评论区交流。",
        "admin",
    ),
    (
        "Alice 的第一篇文章",
        "这是 alice 发布的一篇示例文章，用来验证“只有作者本人可以编辑”的权限规则。\n\n"
        "bob 登录后尝试编辑这篇文章时，会被服务器以 403 拒绝。",
        "alice",
    ),
]


class Command(BaseCommand):
    help = "创建演示用超级用户、普通用户和示例文章（可重复执行，不覆盖已有数据）。"

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        users = {}

        for username, email, password, is_superuser in DEMO_USERS:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"email": email},
            )
            if created:
                user.email = email
                user.is_staff = is_superuser
                user.is_superuser = is_superuser
                user.set_password(password)
                user.save()
                self.stdout.write(self.style.SUCCESS(f"已创建用户 {username}"))
            else:
                # Make sure the demo superuser can really enter the admin site,
                # without touching a password the owner may already have changed.
                if is_superuser and (not user.is_staff or not user.is_superuser):
                    user.is_staff = True
                    user.is_superuser = True
                    user.save(update_fields=["is_staff", "is_superuser"])
                self.stdout.write(f"用户 {username} 已存在，跳过创建")
            users[username] = user

        created_posts = 0
        for title, text, author in DEMO_POSTS:
            _, created = BlogPost.objects.get_or_create(
                title=title,
                defaults={"text": text, "owner": users[author]},
            )
            if created:
                created_posts += 1
                self.stdout.write(self.style.SUCCESS(f"已创建文章《{title}》"))

        self.stdout.write(
            self.style.SUCCESS(
                f"演示数据准备完成：新增 {created_posts} 篇文章。\n"
                "初始账号（若密码未被修改）：admin/admin123456（超级用户）、"
                "alice/alice123456、bob/bob123456"
            )
        )
