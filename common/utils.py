import os
import uuid
from decouple import config
from argon2 import PasswordHasher


def check_if_saved(model=None, id=None):
    try:
        model.objects.get(pk=id)
        return True
    except:
        check_if_saved(model=model, id=id)


def hash_argon2_str(str):
    ph = PasswordHasher()
    hash = ph.hash(str)
    return hash


def verify_hash_argon2_str(hash, str):
    ph = PasswordHasher()
    try:
        result = ph.verify(hash, str)
    except:
        result = False
    return result


def to_bool(value):
    """
       Converts 'something' to boolean. Raises exception for invalid formats
           Possible True  values: 1, True, "1", "TRue", "yes", "y", "t"
           Possible False values: 0, False, None, [], {}, "", "0", "faLse", "no", "n", "f", 0.0, ...
    """
    if str(value).lower() in ("yes", "y", "true",  "t", "1"): return True
    if str(value).lower() in ("no",  "n", "false", "f", "0", "0.0", "", "none", "[]", "{}"): return False
    raise Exception('Invalid value for boolean conversion: ' + str(value))


def generate_uuid():
    return str(uuid.uuid4())
