from django import forms

from .models import BlogPost


class BlogPostForm(forms.ModelForm):
    """Form used for both creating and editing posts.

    The author and the publication date are deliberately excluded so a user
    cannot forge another author by adding fields to the POST data.
    """

    class Meta:
        model = BlogPost
        fields = ["title", "text"]
        labels = {
            "title": "卷名",
            "text": "正文",
        }
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "placeholder": "为这一卷起个名字……",
                    "autocomplete": "off",
                    "maxlength": 200,
                }
            ),
            "text": forms.Textarea(
                attrs={
                    "placeholder": "此处落墨：写你的江湖、故人，或一场未完的梦……",
                    "rows": 12,
                }
            ),
        }
