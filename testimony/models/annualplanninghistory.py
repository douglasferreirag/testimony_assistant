import uuid

from django.db import models


class AnnualPlanningHistory(models.Model):

    """
    Armazena o histórico de estratégias
    geradas pelo planejamento anual.
    """

    generation_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    service_year = models.PositiveIntegerField(
        verbose_name="Ano de serviço"
    )

    strategic_approach = models.CharField(
        max_length=150,
        verbose_name="Abordagem estratégica"
    )

    strategy_data = models.JSONField(
        verbose_name="Dados da estratégia"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        ordering = ["-created_at"]

        verbose_name = "Histórico de planejamento anual"

        verbose_name_plural = "Históricos de planejamento anual"

    def __str__(self):

        return (
            f"Planejamento {self.service_year} - "
            f"{self.strategic_approach}"
        )