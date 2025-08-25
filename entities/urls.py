from django.urls import path

from entities.views import AccessTokenDetailView, AccessTokenListView, CompanyDetailView, CompanyListView, CountryDetailView, CountryListView, CurrencyDetailView, CurrencyListView

app_name = "entities"
urlpatterns = [
    path("company/", CompanyListView.as_view(), name="company_detail"),
    path("company/<uuid:pk>/", CompanyDetailView.as_view(), name="company_detail"),
    path("countries/", CountryListView.as_view(), name="country_list"),
    path(
        "countries/<uuid:pk>/", CountryDetailView.as_view(), name="country_detail"
    ),
    path("access/tokens/", AccessTokenListView.as_view(), name="acess_token_list"),
    path(
        "access/tokens/<uuid:pk>/", AccessTokenDetailView.as_view(), name="acess_token_detail"
    ),
    path("currencies/", CurrencyListView.as_view(), name="currencies"),
    path("currencies/<uuid:pk>/", CurrencyDetailView.as_view(), name="currency_detail"),
]