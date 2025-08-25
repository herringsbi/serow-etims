from django.db import models
from django.contrib.auth.models import PermissionsMixin, Permission
from django.contrib.auth.base_user import BaseUserManager, AbstractBaseUser
from django.utils import timezone
from django.core.mail import send_mail
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from common.models import FlaggedModelMixin, TimeStampedModelMixin
from uuid import uuid4 as uuid
from entities.models import Company
from django.contrib.postgres.fields import ArrayField


class MyUserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, username, email, password, **extra_fields):
        """
        Creates and saves a user with the given username, email, and password.
        """
        if not email:
            raise ValueError("The given email must be set")
        if not username:
            raise ValueError("The given username must be set")
        email = self.normalize_email(email)
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, username, email=None, password=None, **extra_fields):
        return self._create_user(username, email, password, **extra_fields)

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self._create_user(username, email, password, **extra_fields)



class User(AbstractBaseUser, PermissionsMixin):
    id = models.UUIDField(default=uuid, primary_key=True)
    first_name = models.CharField(_("first name"), max_length=30, blank=True)
    last_name = models.CharField(_("last name"), max_length=150, blank=True)
    email = models.EmailField(_("email address"), blank=True, unique=True)
    username = models.CharField(_("username"), max_length=150, blank=True, unique=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    role = models.ForeignKey("Role", on_delete=models.DO_NOTHING, null=True)
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True)
    modified_by = models.ForeignKey(
        "User",
        on_delete=models.SET_NULL,
        null=True,
        related_name="deleted_%(class)s",
    )
    is_staff = models.BooleanField(
        _("staff status"),
        default=False,
        help_text=_(
            "Designates whether the user can log into this admin site."
        ),
    )
    is_active = models.BooleanField(
        _("active"),
        default=True,
        help_text=_(
            "Designates whether this user should be treated as active. "
        ),
    )
    date_joined = models.DateTimeField(_("date joined"), default=timezone.now)

    objects = MyUserManager()

    MAIL_FIELD = "email"
    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ['email', 'first_name', 'last_name']

    def _usable(self):
        return self.has_usable_password()

    _usable.boolean = True
    usable = property(_usable)

    @property
    def full_name(self):
        return "{0} {1}".format(self.first_name, self.last_name)

    def get_full_name(self):
        """
        Return the first_name plus the last_name, with a space in between.
        """
        full_name = "%s %s" % (self.first_name, self.last_name)
        return full_name.strip()

    def get_short_name(self):
        """Return the short name for the user."""
        return self.first_name

    def email_user(self, subject, message, from_email=None, **kwargs):
        """Send an email to this user."""
        send_mail(subject, message, from_email, [self.email], **kwargs)

    class Meta:
        db_table = "users"
        ordering = ["-date_joined"]


class Profile(TimeStampedModelMixin):
    """
    A user profile instance - stores extra information about a user instance
    - user: The user object to which this profile belongs
    - picture: URL to the user's profile picture
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        related_name="profile",
        on_delete=models.CASCADE,
    )
    picture = models.URLField(blank=True)
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE, null=True
    )

    def __str__(self):
        return self.user.get_username()


class RolePermission(models.Model):
    id = models.AutoField(primary_key=True)
    role = models.ForeignKey("Role", on_delete=models.CASCADE, related_name='roles')
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE)
    company = models.ForeignKey(Company, on_delete=models.DO_NOTHING, null=True)
    
    class Meta:
        db_table = "role_permissions"
        ordering = ["id"]


class Role(TimeStampedModelMixin, FlaggedModelMixin):
    name = models.CharField(_('name'), max_length=150)
    permissions = models.ManyToManyField(
        Permission,
        verbose_name=_('permissions'),
        related_name='permissions',
        blank=True,
        through="RolePermission"
    )
    permission_list = ArrayField(
        models.CharField(max_length=100, blank=True, null=True), null=True, blank=True
    )
    company = models.ForeignKey(Company, on_delete=models.DO_NOTHING)
    
    def __str__(self):
        return f'{self.name} - {self.company.name}'

    class Meta:
        db_table = "roles"
        ordering = ["-created_at"]
        unique_together = ["name", "company"]
