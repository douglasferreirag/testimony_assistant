from django.db import models


class HoursAnalyze(models.Model):

    month = models.PositiveSmallIntegerField()

    year = models.PositiveIntegerField()

    hours_goal = models.DecimalField(
        max_digits=6,
        decimal_places=1,
        default=0
    )

    monthly_hours = models.DecimalField(
        max_digits=6,
        decimal_places=1,
        default=0
    )

    annual_hours = models.DecimalField(
        max_digits=7,
        decimal_places=1,
        default=0
    )

    monthly_studies = models.PositiveIntegerField(default=0)

    annual_studies = models.PositiveIntegerField(default=0)

    ai_analysis = models.TextField()

    ai_suggestions = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:

        db_table = 'hours_analysis'

        ordering = ['-year', '-month']

        verbose_name = 'Análise de Horas'

        verbose_name_plural = 'Análises de Horas'

    def __str__(self):

        return f'Análise de {self.month}/{self.year}'
    