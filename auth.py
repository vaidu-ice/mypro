"""auth.py - admin username + password (stored as a salted hash, never as text)."""
import hashlib
import hmac
import os
from datetime import datetime, timedelta

import database

MAX_ATTEMPTS = 5
LOCK_MINUTES = 5
MIN_PASSWORD = 6
_ITER = 200_000


def _hash(password, salt_hex):
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"),
                               bytes.fromhex(salt_hex), _ITER).hex()


def create_admin(username, password):
    """First-time setup, or change of password. Returns an error text or None."""
    username = username.strip()
    if not username:
        return "Please enter a username."
    if len(password) < MIN_PASSWORD:
        return f"Password must be at least {MIN_PASSWORD} characters."
    salt = os.urandom(16).hex()
    database.save_admin(username, salt, _hash(password, salt))
    return None


def check_login(username, password):
    """Return (ok, message). Locks the account for a while after 5 wrong tries."""
    row = database.get_admin(username.strip())
    if row is None:
        return False, "Wrong username or password."
    name, salt, pw_hash, failed, locked_until = row

    if locked_until:
        until = datetime.fromisoformat(locked_until)
        if datetime.now() < until:
            mins = int((until - datetime.now()).total_seconds() // 60) + 1
            return False, f"Too many wrong tries. Please wait about {mins} minute(s)."

    if hmac.compare_digest(_hash(password, salt), pw_hash):
        database.set_admin_attempts(name, 0, None)
        return True, "OK"

    failed = (failed or 0) + 1
    if failed >= MAX_ATTEMPTS:
        until = (datetime.now() + timedelta(minutes=LOCK_MINUTES)).isoformat()
        database.set_admin_attempts(name, 0, until)
        return False, f"Too many wrong tries. Locked for {LOCK_MINUTES} minutes."
    database.set_admin_attempts(name, failed, None)
    return False, f"Wrong username or password. ({MAX_ATTEMPTS - failed} tries left)"


def sync_from_secrets(username, password):
    """Online deployment: the admin comes from the host's secret settings, so no stranger
    can create the account. Returns an error text or None."""
    username = username.strip()
    row = database.get_admin(username)
    if row is None or not hmac.compare_digest(_hash(password, row[1]), row[2]):
        err = create_admin(username, password)
        if err:
            return err
    database.delete_other_admins(username)
    return None
