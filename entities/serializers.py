from common.serializers import BaseModelSerializer, BaseModelSerializerWithoutCommon
from entities.models import AccessToken, Company, Country, Currency
from django.db import transaction


class CountrySerializer(BaseModelSerializerWithoutCommon):
    """
    Serializer definition class for a Country object
    """

    class Meta(BaseModelSerializerWithoutCommon.Meta):
        model = Country


class CompanySerializer(BaseModelSerializer):
    """
    Serializer definition class for a Company object
    """

    def update(self, instance, validated_data):
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()
        
        return instance

    class Meta(BaseModelSerializer.Meta):
        model = Company
        

class ReadCompanySerializer(BaseModelSerializer):
    """
    Read Serializer definition class for a Company object
    """
    country = CountrySerializer(read_only=True)

    class Meta(BaseModelSerializer.Meta):
        model = Company


class AccessTokenSerializer(BaseModelSerializer):
    """
    Serializer definition class for a AccessToken object
    """

    class Meta(BaseModelSerializer.Meta):
        model = AccessToken


class CurrencySerializer(BaseModelSerializer):
    """
    Serializer definition class for a Currency object
    """
    def create(self, validated_data):
        with transaction.atomic():
            currency = Currency.objects.create(
                **validated_data
            )
                
            return currency
        
    def update(self, item, validated_data):
        with transaction.atomic():
            data = {}
            for field, value in validated_data.items():
                setattr(item, field, value)
            item.save()
            return item

    class Meta(BaseModelSerializer.Meta):
        model = Currency


class LeanCurrencySerializer(BaseModelSerializer):
    """
    Lean Serializer definition class for a Currency object
    """

    class Meta:
        fields = ['id', 'currency_code', 'rate']
        model = Currency


class ReadCurrencySerializer(BaseModelSerializer):
    """
    Serializer definition class for a Read Currency object
    """
    country = CountrySerializer(read_only=True)

    class Meta(BaseModelSerializer.Meta):
        model = Currency