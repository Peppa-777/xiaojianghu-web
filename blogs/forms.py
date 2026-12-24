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
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "placeholder": "给文章起一个标题",
                    "autocomplete": "off",
                    "maxlength": 200,
                }
            ),
            "text": forms.Textarea(
                attrs={
                    "placeholder": "写下你的想法……",
                    "rows": 12,
                }
            ),
        }
