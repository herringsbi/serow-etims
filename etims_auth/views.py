from etims_auth.decorators import permission_required
from etims_auth.tasks import update_admin_permissions_task
from rest_framework import status
from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.generics import GenericAPIView
from rest_framework.decorators import api_view
# from rest_framework.permissions import IsAuthenticated
from dj_rest_auth.registration.views import VerifyEmailView, RegisterView
from dj_rest_auth.views import LoginView
# from dj_rest_auth.app_settings import create_token
from etims_auth.serializers import (
    ListRoleSerializer, ListUserSerializer, PermissionsSerializer, ReadRoleSerializer, ReadUserSerializer, RoleSerializer, UserSerializer, RegisterNonAdminUserSerializer
)
from common.jwt import get_jwt
# from common.permissions import IsOpsAdmin
from etims_auth.models import Role, RolePermission, User
from django.utils import timezone
from rest_framework.authtoken.models import Token
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.utils.decorators import method_decorator

def delete(self, request, *args, **kwargs):
    item = self.get_object()
    item.deleted_at = timezone.now().astimezone(datetime.UTC)
    item.save()
    return Response(status=status.HTTP_204_NO_CONTENT)

from common.views import BaseDetailView, BaseListView, GlobalListView
# email resend verification
from allauth.account.signals import email_confirmed
from django.dispatch import receiver
from allauth.account.utils import send_email_confirmation
from rest_framework.views import APIView

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from allauth.account.models import EmailAddress
import datetime
from django.utils import timezone
from uuid import uuid4 as uuid
from etims_auth.models import Profile


# Create your views here.
@api_view()
def null_view(request):
    return Response(status=status.HTTP_400_BAD_REQUEST)

class RegisterNonAdminUSerView(RegisterView):
    serializer_class = RegisterNonAdminUserSerializer


class UsersListView(GenericAPIView):
    """
    Users list view
    """

    model = User
    serializer_class = UserSerializer
    read_serializer_class = ListUserSerializer
    permission_classes = (IsAuthenticated,)

    def get_read_serializer_class(self):
        if self.read_serializer_class is not None:
            return self.read_serializer_class
        return self.serializer_class

    def get_queryset(self, request):
        queryset = []
        role = request.GET.get("role", None)
        if role is not None:
           queryset = self.model.objects.filter(role=role, is_deleted=False)
        else:
           queryset = self.model.objects.filter(is_deleted=False) 
        return queryset
    def get(self, request):
        all_status = request.GET.get("all", None)
        if all_status is not None:
            queryset = self.get_queryset(request)
            serializer = self.get_read_serializer_class()(queryset, many=True)
            return Response(serializer.data) 
        else:  
            queryset = self.get_queryset(request)
            page = self.paginate_queryset(queryset)
            serializer = self.get_read_serializer_class()(page, many=True)
            return self.get_paginated_response(serializer.data)


class UserDetailView(BaseDetailView):
    """
    Update, Delete, or View a User
    """

    model = User
    serializer_class = UserSerializer
    read_serializer_class = ReadUserSerializer
    permission_classes = (IsAuthenticated,)

    def get_object(self, request, pk):
        if pk is not None:
            return get_object_or_404(User, pk=pk)
        return request.user

    def get(self, request, pk=None):
        return super().get(request, pk)

    def put(self, request, pk=None):
        return super().put(request, pk)

    def delete(self, request, pk=None):
        item = self.get_object(request, pk)
        if hasattr(item, "is_deleted"):
            item.is_deleted = True
            item.deleted_at = datetime.datetime.now(tz=timezone.utc)
            item.modified_by = request.user
            new_email = str(item.id)+"@deleted.com"
            item.email = new_email
            email_address = EmailAddress.objects.get(user__exact=item.id)
            email_address.email = new_email
            item.is_active = False
            email_address.save()
            item.save()
        else:
            item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# @api_view(["GET"])
# def migrate_stuff(request):
#     for item in Product.objects.all():
#         item.base_uuid_id = item.user.uuid 

#     return Response({'item':"item"}, status=status.HTTP_200_OK)  

@api_view(["GET"])
# @permission_required([IsAuthenticated])
def create_auth_token(request):
    token, created = Token.objects.get_or_create(user=request.user)
    return Response(token.key, status=status.HTTP_201_CREATED)


class RoleListView(BaseListView):
    """
    """
    model = Role
    serializer_class = RoleSerializer
    read_serializer_class = ListRoleSerializer
    permission_classes = (IsAuthenticated,)

    @method_decorator(permission_required('etims_auth.view_role', raise_exception=True))
    def get(self, request):
        return super().get(request)

    @method_decorator(permission_required('etims_auth.add_role', raise_exception=True))
    def post(self, request):
        serializer = self.get_serializer_class()(
            data=request.data, context={"user": request.user}
        )
        if serializer.is_valid():
            company = request.user.profile.company
            # permissions = request.data["permissions"]
            role = serializer.save(
                created_by=request.user, company=company
            )
            for permission in request.data.get('permissions'):
                role_permission = RolePermission.objects.create(
                    role=role,
                    permission_id=permission,
                    company=role.company,
                )
            role_permissions = role.permissions.all()
            role.permission_list = [str(p.content_type.app_label) + "." + str(p.codename) for p in role_permissions]
            role.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RoleDetailView(BaseDetailView):
    """
    """
    model = Role
    serializer_class = RoleSerializer
    read_serializer_class = ReadRoleSerializer
    permission_classes = (IsAuthenticated,)

    @method_decorator(permission_required('etims_auth.view_role', raise_exception=True))
    def get(self, request, pk=None):
        return super().get(request, pk)

    @method_decorator(permission_required('etims_auth.change_role', raise_exception=True))
    def put(self, request, pk=None):
        item = self.get_object(request, pk)
        serializer = self.get_serializer_class()(
            item, data=request.data, partial=True
        )
        if serializer.is_valid():
            role = serializer.save(modified_by=request.user)
            for permission in request.data.get('permissions'):
                role_permission = RolePermission.objects.create(
                    role=role,
                    permission_id=permission
                )

            role_permissions = role.permissions.all()
            role.permission_list = [str(p.content_type.app_label) + "." + str(p.codename) for p in role_permissions]
            role.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @method_decorator(permission_required('etims_auth.delete_role', raise_exception=True))
    def delete(self, request, pk=None):
        role = self.get_object(request, pk)
        RolePermission.objects.filter(role=role).delete()
        role.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class PermissionListView(GlobalListView):
    """
    """
    model = Permission
    serializer_class = PermissionsSerializer
    read_serializer_class = PermissionsSerializer
    permission_classes = (IsAuthenticated,)

    @method_decorator(permission_required('etims_auth.view_permission', raise_exception=True))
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
        

    @method_decorator(permission_required('etims_auth.add_permission', raise_exception=True))
    def post(self, request):
        return super().post(request)


class PermissionDetailView(BaseDetailView):
    """
    """
    model = Permission
    serializer_class = PermissionsSerializer
    read_serializer_class = PermissionsSerializer
    permission_classes = (IsAuthenticated,)

    @method_decorator(permission_required('etims_auth.view_permission', raise_exception=True))
    def get(self, request, pk=None):
        return super().get(request, pk)

    @method_decorator(permission_required('etims_auth.change_permission', raise_exception=True))
    def put(self, request, pk=None):
        return super().put(request, pk)

    @method_decorator(permission_required('etims_auth.delete_permission', raise_exception=True))
    def delete(self, request, pk=None):
        return super().delete(request, pk)


@api_view(["GET"])
def get_permissions_list(request):
    important = request.GET.get("important", None)
    if important is not None:
        important = to_bool(important)
    role = request.GET.get("role", None)
    if role is not None:
        role = Role.objects.get(pk=role)
        permissions = role.permissions.all()
    elif important:
        important_list = [
            "user", "role", "permission",
        ]
        permissions1 = Permission.objects.filter(
            content_type__model__in=important_list
        )
        # print(permissions1)
        codename_important_list = [
            'initiate_stk_push',
        ]
        permissions2 = Permission.objects.filter(
            codename__in=codename_important_list
        )
        permissions = permissions1.union(permissions2)
    else:
        permissions = Permission.objects.all()
    permission_obj = []
    for permission in permissions:
        content_type = ContentType.objects.get(pk=permission.content_type.id)
        temp = {
            "id": permission.id,
            "name": permission.name,
            "codename": permission.codename,
            "content_type_id": permission.content_type_id,
            "content_type_name": content_type.model,
            "content_type_app": content_type.app_label,
        }
        permission_obj.append(temp)
    
    return Response(permission_obj, status=status.HTTP_200_OK)


@api_view(["POST"])
# @permission_required('serow_auth.change_user', raise_exception=True)
def admin_reset_password(request):
    user = request.data.get("user", None)
    new_password = request.data.get("new_password", None)
    confirm_new_password = request.data.get("confirm_new_password", None)
    error_message = None
    if user is not None and new_password is not None and confirm_new_password is not None:
        if new_password == confirm_new_password:
            user = User.objects.get(pk=user)
            user.set_password(new_password)
            user.save()
        else:
            error_message = "Password Not Matching!"
    else:
        error_message = "Bad Request!"
    
    if error_message is None:
        return Response(status=status.HTTP_200_OK)
    else:
        return Response(error_message, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def load_more_permissions(request):
    content_type = ContentType.objects.get(app_label='mpesa', model='stk')
    Permission.objects.get_or_create(
        name="initiate_stk_push",
        codename="initiate_stk_push",
        content_type=content_type
    )
    return Response(status=status.HTTP_201_CREATED)


@api_view(['POST'])
def load_more_permissions_later(request):
    content_type = ContentType.objects.get(app_label='mpesa', model='stk')
    Permission.objects.get_or_create(
        name="initiate_stk_push",
        codename="initiate_stk_push",
        content_type=content_type
    )
    update_admin_permissions_task()
    return Response(status=status.HTTP_201_CREATED)



@api_view(["POST"])
# @permission_required('serow_auth.change_user', raise_exception=True)
def admin_reset_password(request):
    user = request.data.get("user", None)
    new_password = request.data.get("new_password", None)
    confirm_new_password = request.data.get("confirm_new_password", None)
    error_message = None
    if user is not None and new_password is not None and confirm_new_password is not None:
        if new_password == confirm_new_password:
            user = User.objects.get(pk=user)
            user.set_password(new_password)
            user.save()
        else:
            error_message = "Password Not Matching!"
    else:
        error_message = "Bad Request!"
    
    if error_message is None:
        return Response(status=status.HTTP_200_OK)
    else:
        return Response(error_message, status=status.HTTP_400_BAD_REQUEST)