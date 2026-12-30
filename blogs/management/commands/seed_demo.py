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
        "第一章　雨落青石巷",
        "临安城的雨，向来不与人商量。\n\n"
        "沈青梧推门而出时，檐下那盏旧灯笼正被风吹得忽明忽暗。她撑开油纸伞，踩过积水里的半轮月亮，"
        "沿着青石巷一直往南。\n\n"
        "巷口卖馄饨的老翁收了摊，只留下一句没头没尾的话：“今夜子时，听雨楼有人等你。”\n\n"
        "她笑了笑，没有回头。腰间的短刀却已轻轻出鞘三寸。\n\n"
        "——这一夜，临安城注定无眠。",
        "admin",
    ),
    (
        "第二章　灯下旧剑鸣",
        "听雨楼在城西，三层木阁，风一吹，檐角铜铃便响成一片细碎的雨。\n\n"
        "沈青梧推门进去时，楼中只剩下最后一盏灯。灯下坐着个青衫男子，手边横着一柄无鞘长剑，"
        "剑身映着火光，仿佛有流水在其中缓缓游动。\n\n"
        "“你迟了七年。”他说。\n\n"
        "沈青梧在对面坐下，给自己倒了杯冷茶：“七年，足够一座城忘掉一个人。”\n\n"
        "“可我没忘。”",
        "admin",
    ),
    (
        "第三章　山雨欲来时",
        "子时过后，云压得更低。\n\n"
        "城北的钟楼无风自鸣，惊起满城宿鸟。沈青梧立于檐上，望见远处山脊线伏着一道黑影，"
        "像一柄被夜色磨亮的刀。\n\n"
        "她终于想起师父临终前的那句话——“若有一日山雨欲来，便去长安，找那个不肯留名的人。”\n\n"
        "“师父，您到底还瞒了我多少事？”她低声问。\n\n"
        "夜色沉默。唯有雨声，越来越近。",
        "admin",
    ),
    (
        "外传　她寄来的第一封信",
        "阿青：\n\n"
        "见字如面。\n\n"
        "你走后第三日，临安便落了雪。巷口的老槐树被压弯了枝，像极了你当年赌气时皱起的眉。\n\n"
        "我在城南开了一间小书肆，卖书，也替人写信。有人问起你，我只说，故人远行，归期未定。\n\n"
        "其实我知道，你一直就在城的另一头，只是不肯回来。\n\n"
        "没关系。你且去算你的旧账，我替你守着这半盏灯。\n\n"
        "若哪一日倦了，便推门进来。茶温着。",
        "alice",
    ),
]

# Titles used by the very first demo dataset.  When seed_demo is run on an
# older local database, rename those posts in place instead of adding a second
# copy of every story.
LEGACY_TITLES = {
    "第一章　雨落青石巷": "开张第一篇",
    "第二章　灯下旧剑鸣": "为什么选择 Django",
    "第三章　山雨欲来时": "周末读书笔记",
    "外传　她寄来的第一封信": "Alice 的第一篇文章",
}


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
            post = BlogPost.objects.filter(title=title).first()
            if post is None:
                legacy_title = LEGACY_TITLES.get(title)
                if legacy_title:
                    post = BlogPost.objects.filter(title=legacy_title).first()
            if post is not None:
                if post.title != title:
                    post.title = title
                    post.text = text
                    post.owner = users[author]
                    post.save(update_fields=["title", "text", "owner"])
                    self.stdout.write(self.style.SUCCESS(f"已更新文章《{title}》"))
                continue
            BlogPost.objects.create(title=title, text=text, owner=users[author])
            created_posts += 1
            self.stdout.write(self.style.SUCCESS(f"已创建文章《{title}》"))

        self.stdout.write(
            self.style.SUCCESS(
                f"演示数据准备完成：新增 {created_posts} 篇文章。\n"
                "初始账号（若密码未被修改）：admin/admin123456（超级用户）、"
                "alice/alice123456、bob/bob123456"
            )
        )
