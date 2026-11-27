import uuid
from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone


class UUIDModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    class Meta:
        abstract = True


class Family(UUIDModel):
    name = models.CharField("nome", max_length=120, default="Nossa Conquista")
    currency = models.CharField("moeda", max_length=3, default="BRL")
    created_at = models.DateTimeField("criada em", auto_now_add=True)

    def __str__(self):
        return self.name


class FamilyMembership(UUIDModel):
    class Role(models.TextChoices):
        OWNER = "OWNER", "Administrador"
        MEMBER = "MEMBER", "Membro"

    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="family_memberships")
    role = models.CharField("papel", max_length=10, choices=Role.choices, default=Role.MEMBER)
    created_at = models.DateTimeField("adicionado em", auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["family", "user"], name="uq_family_user"),
        ]

    def __str__(self):
        return f"{self.user} — {self.family}"


class Account(UUIDModel):
    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name="accounts")
    name = models.CharField("nome", max_length=100)
    account_type = models.CharField("tipo", max_length=30, default="BANK")
    opening_balance = models.DecimalField("saldo inicial", max_digits=14, decimal_places=2, default=0)
    active = models.BooleanField("ativa", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        constraints = [models.UniqueConstraint(fields=["family", "name"], name="uq_account_family_name")]

    def __str__(self):
        return self.name


class Category(UUIDModel):
    class Kind(models.TextChoices):
        INCOME = "INCOME", "Receita"
        EXPENSE = "EXPENSE", "Despesa"
        BOTH = "BOTH", "Ambas"

    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name="categories")
    name = models.CharField("nome", max_length=80)
    kind = models.CharField("tipo", max_length=10, choices=Kind.choices, default=Kind.BOTH)
    active = models.BooleanField("ativa", default=True)

    class Meta:
        ordering = ["name"]
        constraints = [models.UniqueConstraint(fields=["family", "name"], name="uq_category_family_name")]

    def __str__(self):
        return self.name


class Transaction(UUIDModel):
    class Kind(models.TextChoices):
        INCOME = "INCOME", "Receita"
        EXPENSE = "EXPENSE", "Despesa"
        TRANSFER = "TRANSFER", "Transferência"
        AMORTIZATION = "AMORTIZATION", "Amortização extra"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pendente"
        PAID = "PAID", "Pago"
        CANCELLED = "CANCELLED", "Cancelado"

    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name="transactions")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_transactions")
    account = models.ForeignKey(Account, on_delete=models.PROTECT, related_name="transactions")
    destination_account = models.ForeignKey(Account, on_delete=models.PROTECT, null=True, blank=True, related_name="incoming_transfers")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, null=True, blank=True, related_name="transactions")
    description = models.CharField("descrição", max_length=180)
    kind = models.CharField("tipo", max_length=15, choices=Kind.choices)
    amount = models.DecimalField("valor (R$)", max_digits=14, decimal_places=2, validators=[MinValueValidator(0.01)])
    transaction_date = models.DateField("data")
    due_date = models.DateField("vencimento", null=True, blank=True)
    paid_at = models.DateField("data do pagamento", null=True, blank=True)
    status = models.CharField("situação", max_length=12, choices=Status.choices, default=Status.PENDING)
    notes = models.TextField("observações", blank=True)
    created_at = models.DateTimeField("criado em", auto_now_add=True)
    updated_at = models.DateTimeField("atualizado em", auto_now=True)

    class Meta:
        ordering = ["-transaction_date", "-created_at"]
        indexes = [
            models.Index(fields=["family", "transaction_date"]),
            models.Index(fields=["family", "kind", "status"]),
        ]

    def __str__(self):
        return f"{self.description} — R$ {self.amount}"


class RecurringBill(UUIDModel):
    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name="recurring_bills")
    account = models.ForeignKey(Account, on_delete=models.PROTECT)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, null=True, blank=True)
    description = models.CharField("descrição", max_length=180)
    expected_amount = models.DecimalField("valor previsto", max_digits=14, decimal_places=2, validators=[MinValueValidator(0)])
    frequency = models.CharField("frequência", max_length=20, default="MONTHLY")
    due_day = models.PositiveSmallIntegerField("dia do vencimento", null=True, blank=True)
    active = models.BooleanField("ativa", default=True)
    notes = models.TextField("observações", blank=True)

    def __str__(self):
        return self.description


class Financing(UUIDModel):
    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name="financings")
    institution = models.CharField("instituição", max_length=100)
    description = models.CharField("descrição", max_length=180)
    original_amount = models.DecimalField("valor original", max_digits=14, decimal_places=2, null=True, blank=True)
    current_balance = models.DecimalField("saldo devedor atual", max_digits=14, decimal_places=2)
    current_installment = models.DecimalField("parcela atual", max_digits=14, decimal_places=2, null=True, blank=True)
    annual_effective_rate = models.DecimalField("taxa efetiva anual (%)", max_digits=8, decimal_places=5, null=True, blank=True)
    amortization_system = models.CharField("sistema de amortização", max_length=30, blank=True)
    indexer = models.CharField("indexador", max_length=30, blank=True)
    remaining_installments = models.PositiveIntegerField("parcelas restantes", null=True, blank=True)
    next_due_date = models.DateField("próximo vencimento", null=True, blank=True)
    updated_on = models.DateField("saldo atualizado em", default=timezone.localdate)
    notes = models.TextField("observações", blank=True)

    def __str__(self):
        return self.description


class FinancingBalanceSnapshot(UUIDModel):
    financing = models.ForeignKey(Financing, on_delete=models.CASCADE, related_name="balance_history")
    recorded_on = models.DateField("data de referência")
    balance = models.DecimalField("saldo devedor", max_digits=14, decimal_places=2)
    source = models.CharField("origem", max_length=100, blank=True)
    notes = models.TextField("observações", blank=True)

    class Meta:
        ordering = ["recorded_on"]
        constraints = [models.UniqueConstraint(fields=["financing", "recorded_on"], name="uq_financing_balance_date")]


class Amortization(UUIDModel):
    financing = models.ForeignKey(Financing, on_delete=models.PROTECT, related_name="amortizations")
    transaction = models.OneToOneField(Transaction, on_delete=models.PROTECT, related_name="amortization")
    date = models.DateField("data")
    amount = models.DecimalField("valor amortizado", max_digits=14, decimal_places=2, validators=[MinValueValidator(0.01)])
    choice = models.CharField("opção", max_length=20, blank=True, help_text="Ex.: reduzir prazo ou prestação")
    balance_before = models.DecimalField("saldo antes", max_digits=14, decimal_places=2, null=True, blank=True)
    balance_after = models.DecimalField("saldo depois", max_digits=14, decimal_places=2, null=True, blank=True)
    notes = models.TextField("observações", blank=True)


class Goal(UUIDModel):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Ativa"
        COMPLETED = "COMPLETED", "Concluída"
        PAUSED = "PAUSED", "Pausada"

    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name="goals")
    name = models.CharField("meta", max_length=140)
    target_amount = models.DecimalField("valor objetivo", max_digits=14, decimal_places=2, null=True, blank=True)
    current_amount = models.DecimalField("valor acumulado", max_digits=14, decimal_places=2, default=0)
    target_date = models.DateField("data objetivo", null=True, blank=True)
    status = models.CharField("situação", max_length=12, choices=Status.choices, default=Status.ACTIVE)
    notes = models.TextField("observações", blank=True)


class MonthlyBudget(UUIDModel):
    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name="monthly_budgets")
    month = models.DateField("mês de referência", help_text="Use o primeiro dia do mês.")
    expected_income = models.DecimalField("receita planejada", max_digits=14, decimal_places=2, default=0)
    expected_expenses = models.DecimalField("despesas planejadas", max_digits=14, decimal_places=2, default=0)
    planned_reserve = models.DecimalField("reserva planejada", max_digits=14, decimal_places=2, default=0)
    planned_amortization = models.DecimalField("amortização planejada", max_digits=14, decimal_places=2, default=0)
    notes = models.TextField("observações", blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["family", "month"], name="uq_budget_family_month")]
        ordering = ["-month"]
