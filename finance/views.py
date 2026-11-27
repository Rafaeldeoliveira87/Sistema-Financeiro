from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.db.models import Sum
from django.utils import timezone
from .models import FamilyMembership, Transaction

def login_view(request):
    error = ""
    if request.method == "POST":
        user = authenticate(request, username=request.POST.get("username"), password=request.POST.get("password"))
        if user is not None:
            login(request, user)
            return redirect("dashboard")
        error = "Usuário ou senha inválidos."
    return render(request, "login.html", {"error": error})

def logout_view(request):
    logout(request)
    return redirect("login")

@login_required
def dashboard(request):
    memberships = FamilyMembership.objects.filter(user=request.user).select_related("family")
    family_ids = memberships.values_list("family_id", flat=True)
    today = timezone.localdate()
    month_start = today.replace(day=1)
    transactions = Transaction.objects.filter(
        family_id__in=family_ids,
        transaction_date__gte=month_start,
        transaction_date__lte=today,
        status=Transaction.Status.PAID,
    )
    income = transactions.filter(kind=Transaction.Kind.INCOME).aggregate(total=Sum("amount"))["total"] or 0
    expenses = transactions.filter(kind=Transaction.Kind.EXPENSE).aggregate(total=Sum("amount"))["total"] or 0
    return render(request, "dashboard.html", {
        "families": memberships,
        "income": income,
        "expenses": expenses,
        "balance": income - expenses,
        "month_start": month_start,
    })
