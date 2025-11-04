from django.urls import path

from testingApp import views


urlpatterns = [
    path("register/", views.RegisterView.as_view(), name="register"),
    path("login/", views.CustomLoginView.as_view(), name="login"),
    path("logout/", views.LogoutView.as_view(), name="logout"),

    path("tests/", views.TestListView.as_view(), name="test_list"),
    path("test/<int:pk>/", views.TestDetailView.as_view(), name="test_detail"),
    path("test/<int:pk>/question/<int:question_pk>/", views.QuestionView.as_view(), name="question_view"),
    path("test/<int:pk>/results/", views.ResultsView.as_view(), name="results_view"),
    path("attempts/", views.AttemptsView.as_view(), name="attempts"),

    path("", views.TestListView.as_view(), name="home"),
]
