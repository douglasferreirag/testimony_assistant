from django.db import models


class MonthlyReport(models.Model):

    date = models.DateField()

    participated = models.BooleanField(
        default=False
    )

    hours_worked = models.DurationField(
        null=True,
        blank=True
    )

    studies = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return self.date.strftime('%d/%m/%Y')