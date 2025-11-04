from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


User = get_user_model()


class Command(BaseCommand):
    def add_arguments(self, parser):
        parser.add_argument('--username', required=True)
        parser.add_argument('--password', required=True)
        parser.add_argument('--email', default='user@mail.ru')
        parser.add_argument('--noinput', action='store_true')

    def handle(self, *args, **kwargs):
        if not User.objects.filter(username=kwargs['username']).exists():
            User.objects.create_superuser(
                username=kwargs['username'],
                email=kwargs['email'],
                password=kwargs['password']
            )
            self.stdout.write(self.style.SUCCESS(f'Суперпользователь создан'))
        else:
            self.stdout.write(self.style.SUCCESS(f'Суперпользователь уже создан'))
