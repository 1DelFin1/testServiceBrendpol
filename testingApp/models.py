from django.db import models
from django.contrib.auth.models import AbstractUser


class UserModel(AbstractUser):
    pass


class TestModel(models.Model):
    title = models.CharField(max_length=255, verbose_name="Название теста")
    description = models.CharField(max_length=255, verbose_name="Описание теста")
    is_active = models.BooleanField(default=True, verbose_name="Активен")

    class Meta:
        verbose_name = "Тест"
        verbose_name_plural = "Тесты"

    def __str__(self):
        return self.title


class QuestionModel(models.Model):
    text = models.CharField(max_length=255, verbose_name="Вопрос")
    test = models.ForeignKey(TestModel, on_delete=models.CASCADE, verbose_name="Тест", related_name="questions")

    class Meta:
        verbose_name = "Вопрос"
        verbose_name_plural = "Вопросы"

    def __str__(self):
        return self.text


class AnswerModel(models.Model):
    text = models.CharField(max_length=255, verbose_name="Ответ")
    is_correct = models.BooleanField(default=False, verbose_name="Правильный ответ")
    question = models.ForeignKey(QuestionModel, on_delete=models.CASCADE, verbose_name="Вопрос", related_name="answers")

    class Meta:
        verbose_name = "Ответ"
        verbose_name_plural = "Ответы"

    def __str__(self):
        return self.text


class SolutionAttemptModel(models.Model):
    score = models.FloatField(verbose_name="Результат попытки", null=True, blank=True)
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    user = models.ForeignKey(UserModel, on_delete=models.CASCADE, related_name="attempts")
    test = models.ForeignKey(TestModel, on_delete=models.CASCADE)

    class Meta:
        verbose_name = "Попытка решения"
        verbose_name_plural = "Попытки решения"

    def __str__(self):
        return f"{self.user.username} -- {self.test.title} с реузультатом: {self.score}"


class UserAnswerModel(models.Model):
    answers = models.ManyToManyField(AnswerModel, verbose_name="Ответы")
    attempt = models.ForeignKey(SolutionAttemptModel, on_delete=models.CASCADE, related_name="user_answers")
    question = models.ForeignKey(QuestionModel, on_delete=models.CASCADE)

    class Meta:
        verbose_name = "Ответ пользователя"
        verbose_name_plural = "Ответы пользователей"
