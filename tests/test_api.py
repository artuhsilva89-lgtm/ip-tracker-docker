import pytest
from rest_framework.test import APIClient

LIST_URL = "/api/v1/ips/"


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def payload():
    return {
        "address": "10.0.0.1",
        "vlan": "VLAN 100",
        "device": "Roteador de borda",
        "status": "active",
    }


@pytest.mark.django_db
def test_list_starts_empty(client):
    response = client.get(LIST_URL)
    assert response.status_code == 200


@pytest.mark.django_db
def test_create_ip(client, payload):
    response = client.post(LIST_URL, payload, format="json")
    assert response.status_code == 201
    assert response.json()["address"] == payload["address"]


@pytest.mark.django_db
def test_duplicate_ip_is_rejected(client, payload):
    client.post(LIST_URL, payload, format="json")
    response = client.post(LIST_URL, payload, format="json")
    assert response.status_code == 400


@pytest.mark.django_db
def test_invalid_ip_is_rejected(client, payload):
    payload["address"] = "999.999.999.999"
    response = client.post(LIST_URL, payload, format="json")
    assert response.status_code == 400


@pytest.mark.django_db
def test_retrieve_update_delete(client, payload):
    created = client.post(LIST_URL, payload, format="json").json()
    detail = f"{LIST_URL}{created['id']}/"

    assert client.get(detail).status_code == 200

    payload["status"] = "reservado"
    updated = client.put(detail, payload, format="json")
    assert updated.status_code == 200
    assert updated.json()["status"] == "reservado"

    assert client.delete(detail).status_code == 204
    assert client.get(detail).status_code == 404
