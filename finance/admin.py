from django.contrib import admin
from .models import (
    Family, FamilyMembership, Account, Category, Transaction, RecurringBill,
    Financing, FinancingBalanceSnapshot, Amortization, Goal, MonthlyBudget,
)

@admin.register(Family)
class FamilyAdmin(admin.ModelAdmin):
    list_display = ("name", "currency", "created_at")

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("description", "family", "kind", "amount", "transaction_date", "status", "created_by")
    list_filter = ("family", "kind", "status", "transaction_date")
    search_fields = ("description", "notes")

admin.site.register([
    FamilyMembership, Account, Category, RecurringBill, Financing,
    FinancingBalanceSnapshot, Amortization, Goal, MonthlyBudget,
])
