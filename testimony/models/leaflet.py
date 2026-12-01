from django.db import models

from .publication import Publication


class Leaflet(Publication):

    LARGE = 'Large'
    SMALL = 'Small'

    SIZE_CHOICES = (
        (LARGE, 'Grande'),
        (SMALL, 'Pequeno')
    )

    size = models.CharField(
        max_length=20,
        choices=SIZE_CHOICES
    )

    class Meta:
        db_table = 'leaflet'
        verbose_name = 'Leaflet'
        verbose_name_plural = 'Leaflets'