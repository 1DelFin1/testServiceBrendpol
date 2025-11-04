from django.contrib import admin
from nested_admin.nested import NestedModelAdmin, NestedTabularInline


from testingApp.models import TestModel, SolutionAttemptModel, UserModel, AnswerModel, UserAnswerModel, QuestionModel


admin.site.register(UserModel)


class AnswerInline(NestedTabularInline):
    model = AnswerModel
    extra = 1


class QuestionInline(NestedTabularInline):
    model = QuestionModel
    extra = 1
    inlines = [AnswerInline]


@admin.register(TestModel)
class TestAdmin(NestedModelAdmin):
    list_display = ("title", "is_active")
    list_filter = ("is_active",)
    inlines = [QuestionInline]


@admin.register(SolutionAttemptModel)
class SolutionAttemptAdmin(admin.ModelAdmin):
    list_display = ("user", "test", "score", "start_time", "end_time")


@admin.register(UserAnswerModel)
class UserAnswerAdmin(admin.ModelAdmin):
    list_display = ("attempt", "question")
