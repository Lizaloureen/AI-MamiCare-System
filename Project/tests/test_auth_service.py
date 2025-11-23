import pyotp

from backend.app.services import auth_service


def test_generate_and_verify_totp_secret():
    secret = auth_service.generate_2fa_secret()
    assert len(secret) >= 16

    totp = pyotp.TOTP(secret)
    code = totp.now()
    assert auth_service.verify_totp_code(secret, code) is True


def test_verify_totp_code_rejects_invalid():
    secret = auth_service.generate_2fa_secret()
    assert not auth_service.verify_totp_code(secret, "000000")
