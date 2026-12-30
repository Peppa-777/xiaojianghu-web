# 墨痕录 — Django 课程作业（19-1 & 19-5）

一个使用 **Django 5.2** 实现的**黑白水墨、蓝绿点染的网文博客**（品牌名“墨痕录 / INK SCROLLS”），完整覆盖作业 **19-1 Blog** 与 **19-5 Protected Blog** 的要求：

- 博客文章公开可读，首页按发布时间从早到晚展示全部文章；
- 注册用户登录后可以发布新文章、编辑自己的文章；
- 每篇文章通过 `owner` 字段关联到发布者，**只有作者本人**可以编辑，视图在处理表单前进行校验；
- 提供注册、登录、退出、Django Admin 后台和文章详情页；
- 全站采用黑白纸纹、墨色正文与蓝绿印章的水墨视觉，导航、表单、提示与示例文章均使用网文小说风格文案；
- 自带 26 个自动化测试与演示数据命令。

项目名为 **小江湖web**；GitHub 仓库 URL 使用 ASCII 名称 `xiaojianghu-web`（提交前请把“你的用户名”替换为真实 GitHub 用户名）：`https://github.com/你的用户名/xiaojianghu-web`

---

## 功能一览

| 作业要求 | 实现情况 |
| --- | --- |
| 新建名为 `Blog` 的 Django 项目，应用名为 `blogs` | `Blog/` 项目 + `blogs/` 应用 |
| `BlogPost` 模型包含 `title`、`text`、`date_added` | `blogs/models.py`；`date_added` 使用 `auto_now_add=True` |
| 创建超级用户并用 Admin 后台发布文章 | 已有 `admin` 超级用户；Admin 已注册 `BlogPost`，支持列表、筛选、搜索与新增文章 |
| 首页按时间顺序显示全部文章 | `/` 使用 `order_by("date_added")`，从早到晚展示 |
| 新建文章表单 | `/posts/new/`，需登录，作者由后端设为 `request.user` |
| 编辑已有文章表单 | `/posts/<id>/edit/`，需登录且仅作者本人可编辑 |
| 每篇文章关联一个用户 | `owner = ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)` |
| 所有文章可公开访问 | 首页与详情页不需要登录 |
| 只有注册用户能新增文章 | `@login_required` 保护新建视图 |
| 编辑前确认是本人文章 | `edit_post` 在构造表单前比较 `post.owner` 与 `request.user`，否则返回 403 |

### 权限规则

- **公开**：`/`（首页）、`/posts/<id>/`（详情）、`/register/`、`/login/`。
- **需登录**：`/posts/new/`、`/posts/<id>/edit/`、`/logout/`（仅 POST）。
- **仅作者**：编辑文章。非作者访问编辑地址（GET 或 POST）会得到自定义的 403 页面，文章内容不会改变。
- **表单白名单**：`BlogPostForm.Meta.fields = ["title", "text"]`，`owner` 和 `date_added` 不在表单中，客户端无法伪造作者或发布时间。
- **新建作者**：视图使用 `form.save(commit=False)`，设置 `post.owner = request.user` 后再保存。
- **退出**：Django 5 的 `LogoutView` 只接受 POST，因此导航栏使用带 CSRF 令牌的表单提交。

---

## 视觉与文案

- **配色与质感**：黑白纸纹底色（`#f2f2ef`）、墨色正文（`#171717`），仅用蓝绿印章（`#2f6b66`）、浅蓝绿（`#5b8f8a`）与远山做局部点染；用 CSS 渐变与细纹模拟纸纤维，卡片边框模拟卷轴装裱。
- **首屏**：左侧为台词式标题“落笔成章，字里有江湖。”与入卷按钮，右侧为内联 SVG 水墨月夜、远山、孤舟与“墨”字蓝绿印章（不依赖外部图片）。
- **字体**：标题与按钮使用楷体，正文使用宋体；不加载外部字体或 CDN，离线也能正常显示。
- **网文化文案**：导航为“卷首 / 登卷 / 入卷 / 执笔 / 合卷”，登录为“登卷”，注册为“入卷”，文章为“卷”，新建与编辑为“落笔开新卷 / 修订旧章节”，403 为“此卷已有执笔人”。
- **示例文章**：演示库只保留三篇测试帖：《第一章　雨落青石巷》《第二章　灯下旧剑鸣》《外传　她寄来的第一封信》，正文由 AI 生成，仅用于课程功能演示，并非本人原创。
- **权限不变**：视觉改造没有改变原有权限逻辑；`edit_post` 仍先校验作者，再处理表单，测试中强断言的提示语保持原样。
- **后台**：教师验收用的 Django Admin 保持框架默认样式，方便直接查看 `BlogPost` 数据。

---

## 快速开始

环境要求：Python 3.11+（已在 Python 3.11.9 上验证）。

Windows 下也可以直接双击项目根目录的 `启动博客.bat`：脚本会启动开发服务器并自动打开浏览器；如果还没有数据库，会先自动执行迁移和演示数据初始化。

```powershell
cd django-blog

# 1. 创建并激活虚拟环境
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. 安装依赖
pip install -r requirements.txt

# 3. 初始化数据库
python manage.py migrate

# 4. 生成演示用户和文章（幂等，可重复执行）
python manage.py seed_demo

# 5. 启动开发服务器
python manage.py runserver
```

打开 <http://127.0.0.1:8000/> 即可访问博客；后台地址为 <http://127.0.0.1:8000/admin/>。

### 演示账号

| 用户名 | 密码 | 权限 |
| --- | --- | --- |
| `admin` | `admin123456` | 超级用户，可进入 Admin 后台 |
| `alice` | `alice123456` | 普通用户，可发布文章并编辑自己的文章 |
| `bob` | `bob123456` | 普通用户，用于演示越权编辑被拒绝 |

> 以上账号仅用于课程演示，请勿用于真实环境。

### 演示数据

`python manage.py seed_demo` 会创建上述三个用户，以及 3 篇文章：

- `第一章　雨落青石巷`（作者 admin）
- `第二章　灯下旧剑鸣`（作者 admin）
- `外传　她寄来的第一封信`（作者 alice）

数据库文件 `db.sqlite3` 不提交到 Git，因为以上数据都可以用 `migrate + seed_demo` 重新生成。需要额外文章时，登录 `admin` 后可在 Admin 后台的 `/admin/blogs/blogpost/add/` 页面点击“增加文章”；自动化测试也覆盖了管理员通过后台新增文章。

`seed_demo` 对旧版数据做了兼容：如果数据库里还是旧标题（如 `开张第一篇`、`为什么选择 Django`、`Alice 的第一篇文章`），命令会就地改成新的网文章节标题，不会重复创建文章，也不会覆盖已经手改过的正文。

---

## 项目结构

```text
django-blog/
├── Blog/                         # Django 项目配置
│   ├── settings.py               # 应用、模板、静态文件、SQLite、登录跳转
│   ├── urls.py                   # 根路由：/admin/ 与 blogs.urls
│   ├── asgi.py / wsgi.py
│   └── __init__.py
├── blogs/                        # 博客应用
│   ├── models.py                 # BlogPost 模型
│   ├── forms.py                  # BlogPostForm（字段白名单）
│   ├── views.py                  # 首页/详情/新建/编辑/注册
│   ├── urls.py                   # 应用路由与登录退出路由
│   ├── admin.py                  # Admin 注册与配置
│   ├── tests.py                  # 26 个自动化测试
│   ├── migrations/
│   │   └── 0001_initial.py
│   └── management/commands/
│       └── seed_demo.py          # 演示数据命令
├── templates/                    # 模板
│   ├── blogs/
│   │   ├── base.html
│   │   ├── home.html
│   │   ├── post_detail.html
│   │   └── post_form.html
│   ├── registration/
│   │   ├── login.html
│   │   └── register.html
│   ├── 403.html
│   └── 404.html
├── static/blogs/css/style.css    # 响应式页面样式
├── docs/
│   ├── images/                   # 运行截图
│   ├── overleaf-report/
│   │   ├── main.tex              # SZU 实验报告模板（Overleaf，XeLaTeX）
│   │   ├── main.pdf              # 模板编译后的最新版报告
│   │   └── figs/                 # 报告用截图
│   ├── 实验报告-Django博客系统.docx
│   └── 实验报告-Django博客系统.pdf
├── requirements.txt              # 依赖清单
├── 启动博客.bat                   # Windows 一键启动脚本
├── .gitignore
├── manage.py
└── README.md
```

---

## 数据模型

```python
class BlogPost(models.Model):
    title = models.CharField("标题", max_length=200)
    text = models.TextField("正文")
    date_added = models.DateTimeField("发布时间", auto_now_add=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="blog_posts",
        verbose_name="作者",
    )

    class Meta:
        ordering = ["date_added"]

    def get_absolute_url(self):
        return reverse("blogs:post_detail", args=[self.pk])
```

- 用户删除时，其文章通过 `CASCADE` 一并删除。
- `date_added` 在创建时自动写入，不出现在新建/编辑表单中。
- `Meta.ordering = ["date_added"]` 保证默认按发布时间从早到晚排序。

## 路由

| URL | 视图 | 访问要求 | 说明 |
| --- | --- | --- | --- |
| `/` | `home` | 公开 | 按 `date_added` 升序显示全部文章 |
| `/posts/<int:post_id>/` | `post_detail` | 公开 | 文章详情；不存在时 404 |
| `/posts/new/` | `new_post` | 需登录 | 新建文章，作者为当前用户 |
| `/posts/<int:post_id>/edit/` | `edit_post` | 需登录且仅作者 | 先校验所有权，再处理表单 |
| `/register/` | `register` | 公开 | 注册成功后自动登录 |
| `/login/` | `LoginView` | 公开 | 登录页 |
| `/logout/` | `LogoutView` | 登录，仅 POST | 导航栏中的退出表单 |
| `/admin/` | Django Admin | 超级用户 | 文章管理 |

`edit_post` 的关键校验：

```python
@login_required
def edit_post(request, post_id):
    post = get_object_or_404(BlogPost, pk=post_id)
    if post.owner != request.user:
        raise PermissionDenied("你只能编辑自己发布的文章。")
    if request.method == "POST":
        form = BlogPostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect(post)
    else:
        form = BlogPostForm(instance=post)
    # 渲染 blogs/post_form.html
```

---

## 自动化测试

在 `django-blog/` 目录执行：

```powershell
python manage.py test blogs
```

当前结果：**26 个测试全部通过**。

测试分组：

- **模型（5 个）**：字符串表示、`get_absolute_url`、作者归属、删除用户级联删除文章、默认排序。
- **页面与权限（15 个）**：首页公开与时间顺序、详情公开与 404、匿名访问新建/编辑跳转登录、新建作者正确、伪造 `owner` 无效、标题必填、作者编辑成功、编辑表单不暴露 `owner`、非作者 GET/POST 均 403 且原文不变、无效表单、缺失文章 404。
- **认证（3 个）**：注册自动登录、注册时密码不一致校验、登录与退出流程。
- **后台（3 个）**：Admin 列表、通过 Admin 新增文章、非超级用户无后台修改权限。

---

## 运行截图

### 公开首页（按时间顺序展示文章）

![首页](docs/images/home_guest.png)

### 登录 / 注册（网文化文案）

| 登卷（登录） | 入卷（注册） |
| --- | --- |
| ![登录](docs/images/login.png) | ![注册](docs/images/register.png) |

### 文章详情（水墨正文排版）

![文章详情](docs/images/post_detail.png)

### 作者发布文章 / 非作者编辑被拒绝

| 新建文章（alice） | 越权编辑（bob 编辑 alice 的文章） |
| --- | --- |
| ![新建文章](docs/images/new_post_alice.png) | ![403](docs/images/forbidden_403.png) |

### Django Admin 文章列表

![Admin 文章列表](docs/images/admin_posts.png)

### 手机端首页

![手机端首页](docs/images/home_mobile.png)

---

## 实验报告

- 按 SZU 模板排版的 Overleaf 报告（推荐）：[`docs/overleaf-report/main.tex`](docs/overleaf-report/main.tex)，编译后的 PDF：[`docs/overleaf-report/main.pdf`](docs/overleaf-report/main.pdf)
- Word 版备份：[`docs/实验报告-Django博客系统.docx`](docs/实验报告-Django博客系统.docx)
- Word 版 PDF：[`docs/实验报告-Django博客系统.pdf`](docs/实验报告-Django博客系统.pdf)

Overleaf 版正文共 **4 页**（要求不超过 5 页），含封面与批阅页共 6 页；编译方式为 XeLaTeX（Overleaf 中选择 XeLaTeX，中文字体使用 Noto Serif CJK SC，本地会自动回退到 SimSun）。Word 版共 5 页（含 AI 使用声明，仍不超过 5 页）。报告中已填写姓名“陈沛杰”、学号“2025681107”；提交前仍需把 GitHub 仓库地址补充到报告和本 README 中。

---

## 提交前检查清单

1. 在 GitHub 新建仓库 **小江湖web**（仓库 URL 使用 `xiaojianghu-web`，描述可写“小江湖web——Django 博客系统”），推送 `django-blog/` 目录下的源码、模板、静态文件、测试、README、截图和报告。
2. 把仓库权限开放给助教和老师（可加为 Collaborator，或确认老师要求的公开/私有设置）。
3. 将本 README 中的仓库地址占位符替换为真实地址，并在实验报告中补充 GitHub 地址。
4. 重新执行一次 `python manage.py test blogs`，确认全部通过。
5. 确认 `git log --oneline` 能看到按功能拆分的真实提交记录。

---

## 已知限制与后续改进

- 当前使用 SQLite、`DEBUG=True`，`SECRET_KEY` 位于源码中，仅适合课程演示；部署前应改为环境变量、关闭 DEBUG、使用 PostgreSQL 并启用 HTTPS。
- 文章目前为纯文本，可继续增加分页、Markdown 渲染、搜索、文章删除与编辑历史。
- 页面仅对作者展示“编辑”入口，这是界面优化；真正的权限控制始终在后端视图，后续改动也应保留自动化测试覆盖越权场景。
- 水墨视觉只覆盖用户可见的博客页面；Django Admin 仍为框架默认样式。若需要后台也统一风格，可再覆盖 `templates/admin/base_site.html`，但不影响作业功能。

---

## AI 使用声明

- 演示数据中的三篇测试帖（《第一章　雨落青石巷》《第二章　灯下旧剑鸣》《外传　她寄来的第一封信》）正文由 AI 生成，仅用于课程功能测试与页面展示，并非本人原创。
- 项目代码、测试、运行截图与实验报告由本人在 AI 编程助手辅助下整理、运行核验并提交。
