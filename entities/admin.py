from django.contrib import admin
from entities.models import Company

@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    readonly_fields = (
        "id",
    )
    search_fields = ['id', 'name']