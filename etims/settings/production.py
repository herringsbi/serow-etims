from decouple import config, Csv
from .base import *
import dj_database_url


DATABASES = {
    "default": dj_database_url.config(default=config("DATABASE_URL"))
}

ALLOWED_HOSTS = config("ALLOWED_HOSTS", cast=Csv())