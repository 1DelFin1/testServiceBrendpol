from django.contrib.auth.forms import UserCreationForm

from testingApp.models import UserModel


class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = UserModel
        fields = ("username",)
