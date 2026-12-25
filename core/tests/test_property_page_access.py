"""Only the owner and people a property is shared with can open its analysis pages."""

from __future__ import annotations

import pytest
from django.urls import reverse

from core.models import PropertyShare

pytestmark = pytest.mark.integration

PAGES = ["analyze_property", "report_property"]


@pytest.mark.parametrize("page", PAGES)
def test_owner_can_open(client, user, property_sfr, page):
    client.force_login(user)
    response = client.get(reverse(page, args=[property_sfr.pk]))
    assert response.status_code == 200
    assert property_sfr.address in response.content.decode()


@pytest.mark.parametrize("role", ["client", "team"])
@pytest.mark.parametrize("page", PAGES)
def test_shared_user_can_open(client, second_user, property_sfr, page, role):
    PropertyShare.objects.create(
        property=property_sfr, shared_with=second_user, role=role
    )
    client.force_login(second_user)
    response = client.get(reverse(page, args=[property_sfr.pk]))
    assert response.status_code == 200
    assert property_sfr.address in response.content.decode()


@pytest.mark.parametrize("method", ["get", "post"])
@pytest.mark.parametrize("page", PAGES)
def test_other_user_gets_not_found(client, second_user, property_sfr, page, method):
    client.force_login(second_user)
    response = getattr(client, method)(reverse(page, args=[property_sfr.pk]))
    assert response.status_code == 404
    # Same message as a missing property, so the response doesn't confirm it exists.
    assert "Property not found." in response.content.decode()
    assert property_sfr.address not in response.content.decode()


@pytest.mark.parametrize("page", PAGES)
def test_missing_property_gets_not_found(client, user, page):
    client.force_login(user)
    response = client.get(reverse(page, args=[999999]))
    assert response.status_code == 404
    assert "Property not found." in response.content.decode()


@pytest.mark.parametrize("page", PAGES)
def test_anonymous_user_is_sent_to_login(client, property_sfr, page):
    response = client.get(reverse(page, args=[property_sfr.pk]))
    assert response.status_code == 302
    assert "/accounts/login/" in response.url
