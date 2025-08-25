from datetime import datetime
from django.shortcuts import get_object_or_404
from common.views import BaseDetailView, BaseListView, GlobalListView
from entities.models import AccessToken, Company, Country, Currency
from entities.serializers import (
    AccessTokenSerializer, CompanySerializer, CountrySerializer,
    CurrencySerializer, ReadCompanySerializer, ReadCurrencySerializer
)
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status
from rest_framework.response import Response
from rest_framework.generics import GenericAPIView
from django.db.models import Q


class CountryListView(GlobalListView):
    """
    """

    model = Country
    serializer_class = CountrySerializer
    read_serializer_class = CountrySerializer
    permission_classes = (AllowAny,)

    def get_queryset(self):
        queryset = super().get_queryset()
        q = self.request.GET.get("q", None)
        if q is not None:
            self.filter_object = self.filter_object & (
                Q(name__icontains=q)
            )
            queryset = self.model.objects.filter(self.filter_object)
        return queryset

    def get(self, request):
        all_status = request.GET.get("all", None)
        if all_status is not None:
            queryset = self.get_queryset()
            serializer = self.get_read_serializer_class()(queryset, many=True)
            return Response(serializer.data)
        else:
            queryset = self.get_queryset()
            page = self.paginate_queryset(queryset)
            serializer = self.get_read_serializer_class()(page, many=True)
            return self.get_paginated_response(serializer.data)

    def post(self, request):
        return Response(
            {"error": "Operation not allowed"}, status=status.HTTP_423_LOCKED
        )


class CountryDetailView(BaseDetailView):
    """
    """

    model = Country
    serializer_class = CountrySerializer
    read_serializer_class = CountrySerializer
    permission_classes = (AllowAny,)

    def get(self, request, pk=None):
        return super().get(request, pk)

    def put(self, request, pk=None):
        return Response(
            {"error": "Operation not allowed"}, status=status.HTTP_423_LOCKED
        )

    def delete(self, request, pk=None):
        return Response(
            {"error": "Operation not allowed"}, status=status.HTTP_423_LOCKED
        )


class CompanyListView(GenericAPIView):
    """
    Implement views for retrieving, updating and deleting a single Company
    get:
    Return an existing Company.
    """

    model = Company
    serializer_class = CompanySerializer
    read_serializer_class = ReadCompanySerializer
    permission_classes = (IsAuthenticated,)

    def get_object(self, request):
        return request.user.profile.company

    def get(self, request):
        item = self.get_object(request)
        serializer = self.get_serializer_class()(item, context={'request':request})
        return Response(serializer.data)


class CompanyDetailView(GenericAPIView):
    """
    Implement views for retrieving, updating and deleting a single Company
    get:
    Return an existing Company.

    put:
    Edit an existing Company.
    Only a company admin can update company details

    delete:
    Delete a Company.
    Only a company admin can delete a company
    """

    model = Company
    serializer_class = CompanySerializer
    read_serializer_class = ReadCompanySerializer
    permission_classes = (IsAuthenticated,)

    def get_read_serializer_class(self):
        if self.read_serializer_class is not None:
            return self.read_serializer_class
        return self.serializer_class

    def get_queryset(self, request):
        queryset = self.model
        return queryset

    def get_object(self, request, pk):
        queryset = self.get_queryset(request)
        return get_object_or_404(queryset, pk=pk)

    def get(self, request, pk):
        item = self.get_object(request, pk)
        serializer = self.get_read_serializer_class()(item, context={'request':request})
        return Response(serializer.data)

    def put(self, request, pk):
        item = self.get_object(request, pk)
        serializer = self.get_serializer_class()(
            item, data=request.data, partial=True
        )
        if serializer.is_valid():
            serializer.save(modified_by=request.user)
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request):
        item = self.get_object(request)
        item.is_deleted = True
        item.deleted_at = datetime.now()
        item.modified_by = request.user
        item.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


class AccessTokenListView(BaseListView):
    """
    """
    model = AccessToken
    serializer_class = AccessTokenSerializer
    read_serializer_class = AccessTokenSerializer
    permission_classes = (IsAuthenticated,)
    

class AccessTokenDetailView(BaseDetailView):
    """
    """
    model = AccessToken
    serializer_class = AccessTokenSerializer
    read_serializer_class = AccessTokenSerializer
    permission_classes = (IsAuthenticated,)


class CurrencyListView(BaseListView):
    """
    """
    model = Currency
    serializer_class = CurrencySerializer
    read_serializer_class = ReadCurrencySerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        queryset = super().get_queryset()
        q = self.request.GET.get("q", None)
        default = self.request.GET.get("default", False)
        if q is not None:
            self.filter_object = self.filter_object & (
                Q(currency_name__icontains=q) | Q(
                    currency_code__icontains=q) | Q(country__name__icontains=q)
            )
            queryset = self.model.objects.filter(self.filter_object)
        if default:
            self.filter_object = self.filter_object & (
                Q(default=default)
            )
            queryset = self.model.objects.filter(self.filter_object)

        return queryset

    # @method_decorator(permission_required('entities.view_currency', raise_exception=True))
    def get(self, request):
        return super().get(request)


class CurrencyDetailView(BaseDetailView):
    """
    """
    model = Currency
    serializer_class = CurrencySerializer
    read_serializer_class = ReadCurrencySerializer
    permission_classes = (IsAuthenticated,)
