from django.db import models


class Batch(models.Model):
    medicine = models.CharField(max_length=100)
    lot = models.CharField(max_length=40)
    expiry = models.DateField()
    quantity = models.PositiveIntegerField()
    low_stock_level = models.PositiveIntegerField(default=10)

    class Meta:
        ordering = ['expiry', 'medicine']
        constraints = [models.UniqueConstraint(fields=['medicine', 'lot'], name='unique_medicine_lot')]
