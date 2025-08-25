from django.db import models
from uuid import uuid4 as uuid
from common.models import FlaggedModelMixin, TimeStampedModelMixin
from django.db.models import DO_NOTHING


class Country(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid)
    name = models.CharField(blank=True, max_length=255)
    currency_name = models.CharField(blank=True, max_length=255)
    currency_code = models.CharField(blank=True, max_length=20)

    def __str__(self):
        return str(self.name)

    class Meta:
        verbose_name_plural = "Country"
        ordering = ["name"]
        db_table = "countries"
        
        
class TimeZone(TimeStampedModelMixin, FlaggedModelMixin):
    name = models.CharField(max_length=255, null=True)

    class Meta:
        db_table = "timezones"
        ordering = ["-created_at"]


class Currency(FlaggedModelMixin, TimeStampedModelMixin):
    country = models.ForeignKey("Country", on_delete=DO_NOTHING, null=True)
    currency_name = models.CharField(blank=True, max_length=100)
    currency_code = models.CharField(blank=True, max_length=5)
    rate = models.DecimalField(max_digits=24, decimal_places=6, default=1)
    default = models.BooleanField(default=False)
    company = models.ForeignKey("Company", on_delete=models.DO_NOTHING)

    class Meta:
        verbose_name_plural = "Currencies"
        unique_together = ["currency_code", "company"]
        ordering = ["-created_at"]
        db_table = "currencies"
        

class Company(TimeStampedModelMixin, FlaggedModelMixin):
    name = models.CharField(max_length=255, null=True)
    country = models.ForeignKey("Country", on_delete=models.CASCADE, null=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=250, blank=True)
    phone = models.CharField(blank=True, max_length=20)
    organization_number = models.CharField(max_length=100, null=True, blank=True)
    timezone = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return str(self.name)

    class Meta:
        db_table = "companies"
        ordering = ["-created_at"]


class AccessToken(FlaggedModelMixin, TimeStampedModelMixin):
    app = models.CharField(blank=True, max_length=250)
    access_token = models.CharField(blank=True, max_length=250)
    company = models.ForeignKey("Company", on_delete=models.DO_NOTHING)

    def __str__(self):
        return str(self.app)

    class Meta:
        unique_together = ["app", "company"]
        ordering = ["-created_at"]
        db_table = "access_tokens"