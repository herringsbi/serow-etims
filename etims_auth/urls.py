from django.urls import path
from dj_rest_auth.views import (
    LoginView,
    PasswordChangeView,
    PasswordResetView,
    PasswordResetConfirmView,
    LogoutView,
)
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
# from .adapter import respond_email_verification_sent
from dj_rest_auth.registration.views import RegisterView
from etims_auth.views import (
    RegisterNonAdminUSerView,
    UsersListView,
    UserDetailView,
    create_auth_token,
    admin_reset_password,
    get_permissions_list,
    load_more_permissions,
    load_more_permissions_later,
)

app_name = "etims_auth"
urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path(
        "invite-user/", RegisterNonAdminUSerView.as_view(), name="invite_user"
    ),
    path("login/", LoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("password/reset/", PasswordResetView.as_view(), name="password_reset"),
    path(
        "password/reset/confirm/",
        PasswordResetConfirmView.as_view(),
        name="password_reset_confirm",
    ),
    path('token/create/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path("password/change/", PasswordChangeView.as_view(), name="change"),
    path("users/", UsersListView.as_view(), name="users"),
    path("users/<uuid:pk>/", UserDetailView.as_view(), name="user_details"),
    path("users/details/", UserDetailView.as_view(), name="own_details"),
    path("admin/password/reset/", admin_reset_password, name="admin_password"),
    path("permissions/", get_permissions_list, name="get_permissions_list"),
    path("loadmore/permissions/", load_more_permissions, name="load_more_permissions"),
    path("admin/password/reset/", admin_reset_password, name="admin_password"),
    path("loadmore/permissions/later/", load_more_permissions_later, name="load_more_permissions_later"),
]
