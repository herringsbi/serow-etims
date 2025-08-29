from django.db import models


class Item(FlaggedModelMixin, TimeStampedModelMixin):
    serow_id = models.CharField(blank=True, null=True, max_length=250)
    integrator_id = models.CharField(blank=True, null=True, max_length=250)
    name = models.CharField(max_length=255)
    class_code = models.CharField(blank=True, null=True, max_length=250)
    type_code = models.CharField(blank=True, null=True, max_length=250)
    origin_nation_code = models.CharField(blank=True, null=True, max_length=250)
    package_unit_code = models.CharField(blank=True, null=True, max_length=250)
    quantity_unit_code = models.CharField(blank=True, null=True, max_length=250)
    tax_type_code = models.CharField(blank=True, null=True, max_length=250)
    default_unit_price = models.DecimalField(blank=True, null=True, max_digits=12, decimal_places=2)
    stock_quantity = models.DecimalField(blank=True, null=True, max_digits=15, decimal_places=6)
    company = models.ForeignKey("Company", on_delete=models.DO_NOTHING)

    def __str__(self):
        return str(self.name)

    class Meta:
        ordering = ["-created_at"]
        db_table = "items"