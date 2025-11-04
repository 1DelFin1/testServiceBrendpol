from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.http import Http404
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, ListView, DetailView, TemplateView, View

from testingApp.forms import CustomUserCreationForm
from testingApp.models import TestModel, QuestionModel, SolutionAttemptModel


class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    template_name = "register.html"
    success_url = reverse_lazy("home")

    def form_valid(self, form):
        response = super().form_valid(form)
        user = form.save()
        login(self.request, user)
        return response


class CustomLoginView(LoginView):
    form_class = AuthenticationForm
    template_name = "auth.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse_lazy("home")


class LogoutView(View):
    def get(self, request):
        logout(request)
        return redirect("login")


class TestListView(LoginRequiredMixin, ListView):
    model = TestModel
    template_name = "test_list.html"
    context_object_name = "tests"

    def get_queryset(self):
        return TestModel.objects.filter(is_active=True)


class TestDetailView(LoginRequiredMixin, DetailView):
    model = TestModel
    template_name = "test_list.html"
    context_object_name = "test"

    def get_queryset(self):
        return TestModel.objects.filter(is_active=True)

    def get(self, request, *args, **kwargs):
        test = self.get_object()

        attempt = SolutionAttemptModel.objects.create(user=request.user, test=test)
        request.session["attempt_id"] = attempt.id
        request.session["user_answers"] = {}

        first_question = test.questions.order_by("id").first()
        if first_question:
            return redirect("question_view", pk=test.pk, question_pk=first_question.pk)
        else:
            attempt.delete()
            return redirect("test_list")


class QuestionView(LoginRequiredMixin, TemplateView):
    template_name = "question.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        pk, question_pk, test, question, all_questions, current_question_index = self.get_test_data()

        saved_answers = self.request.session.get("user_answers", {}).get(str(question_pk), [])

        context.update({
            "test": test,
            "question": question,
            "saved_answers": [int(a_id) for a_id in saved_answers],
            "question_number": current_question_index + 1,
            "total_questions": len(all_questions),
            "all_questions": all_questions,
        })
        return context

    def post(self, request, *args, **kwargs):
        pk, question_pk, test, question, all_questions, current_question_index = self.get_test_data()

        answer_ids = request.POST.getlist("answer")

        request.session.setdefault("user_answers", {})
        request.session["user_answers"][str(question_pk)] = answer_ids
        request.session.modified = True

        if current_question_index + 1 < len(all_questions):
            next_question = all_questions[current_question_index + 1]
            return redirect("question_view", pk=test.pk, question_pk=next_question.pk)
        else:
            return redirect("results_view", pk=test.pk)

    def get_test_data(self) -> tuple:
        pk = self.kwargs.get("pk")
        question_pk = self.kwargs.get("question_pk")

        test = get_object_or_404(TestModel, pk=pk, is_active=True)
        question = get_object_or_404(QuestionModel, pk=question_pk, test=test)
        if question.test != test:
            raise Http404("Вопрос не из этого теста")

        all_questions = list(test.questions.order_by("id"))
        if question not in all_questions:
            raise Http404("Вопрос не найден в тесте")

        current_question_index = all_questions.index(question)
        return pk, question_pk, test, question, all_questions, current_question_index


class ResultsView(LoginRequiredMixin, TemplateView):
    template_name = "result.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        pk = self.kwargs.get("pk")
        test = get_object_or_404(TestModel, pk=pk)

        attempt_id = self.request.session.get("attempt_id")
        attempt = get_object_or_404(SolutionAttemptModel, id=attempt_id, user=self.request.user)
        if not attempt_id:
            return redirect("test_list")

        questions_in_test = test.questions.all()
        questions_count = questions_in_test.count()
        user_answers = self.request.session.get("user_answers", {})
        right_answers = 0

        for question in questions_in_test:
            correct_answer_ids = set(question.answers.filter(is_correct=True).values_list("id", flat=True))
            user_answer_ids = set(int(id) for id in user_answers.get(str(question.id), []))
            if correct_answer_ids == user_answer_ids:
                right_answers += 1

        score = (right_answers / questions_count) * 100 if questions_count > 0 else 0
        attempt.score = score
        attempt.end_time = timezone.now()
        attempt.save()

        if "attempt_id" in self.request.session:
            del self.request.session["attempt_id"]
        if "user_answers" in self.request.session:
            del self.request.session["user_answers"]

        context.update({
            "test": test,
            "score": score,
            "right_answers": right_answers,
            "questions_count": questions_count,
        })
        return context


class AttemptsView(LoginRequiredMixin, ListView):
    model = SolutionAttemptModel
    template_name = "attempts.html"
    context_object_name = "attempts"
    paginate_by = 10

    def get_queryset(self):
        return SolutionAttemptModel.objects.filter(
            user=self.request.user,
            end_time__isnull=False
        ).order_by("-end_time")
