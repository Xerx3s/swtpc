import pytest
from django.core.cache import cache

from tests.test_api import BSF, post, ranges


@pytest.fixture
def rate_limit(settings):
    settings.RATE_LIMIT = True
    cache.clear()
    yield
    cache.clear()


def attempts(client, url, count, address="1.2.3.4"):
    headers = {"CF-Connecting-IP": address}
    return [
        client.post(url, {"username": "a", "password": "b"}, headers=headers).status_code
        for _ in range(count)
    ]


@pytest.mark.parametrize("url", ["/admin/login/", "/api-auth/login/"])
def test_passwords_cannot_be_guessed_quickly(client, db, rate_limit, monkeypatch, url):
    monkeypatch.setattr("backend.rate_limit.time.time", lambda: 1000)
    assert attempts(client, url, 7) == [200] * 5 + [429] * 2
    assert attempts(client, url, 1, address="5.6.7.8") == [200], "others can still log in"


def test_expensive_calculations_are_limited(client, rate_limit, monkeypatch):
    monkeypatch.setattr("backend.rate_limit.time.time", lambda: 1000)
    monkeypatch.setattr("bsf_concept.views.minimize", lambda *args: (0.0, {}))
    codes = [post(client, "/opt_bsf/", ranges(BSF)).status_code for _ in range(11)]
    assert codes == [200] * 10 + [429]
    assert post(client, "/bsf/", BSF).status_code == 200


def test_cookies_need_https(settings):
    assert settings.SESSION_COOKIE_SECURE
    assert settings.CSRF_COOKIE_SECURE
