import pytest


async def _register_and_login(client, email: str) -> dict[str, str]:
    await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "a-strong-password-123", "name": "Artifact User"},
    )
    login = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "a-strong-password-123"},
    )
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


@pytest.mark.asyncio
async def test_artifact_requires_owned_conversation(client):
    owner_headers = await _register_and_login(client, "artifact-owner@example.com")
    stranger_headers = await _register_and_login(client, "artifact-stranger@example.com")

    created = await client.post(
        "/api/v1/conversations",
        headers=owner_headers,
        json={"title": "Owner conversation"},
    )
    assert created.status_code == 201
    conversation_id = created.json()["id"]

    payload = {
        "conversation_id": conversation_id,
        "title": "notes.txt",
        "kind": "document",
        "mime_type": "text/plain",
        "content": "private notes",
        "metadata": {"source": "chat_attachment"},
    }

    outsider = await client.post("/api/v1/artifacts", headers=stranger_headers, json=payload)
    assert outsider.status_code == 404

    missing = await client.post(
        "/api/v1/artifacts",
        headers=owner_headers,
        json={**payload, "conversation_id": "00000000-0000-0000-0000-000000000000"},
    )
    assert missing.status_code == 404

    unknown_run = await client.post(
        "/api/v1/artifacts",
        headers=owner_headers,
        json={**payload, "agent_run_id": "00000000-0000-0000-0000-000000000000"},
    )
    assert unknown_run.status_code == 404

    created_artifact = await client.post("/api/v1/artifacts", headers=owner_headers, json=payload)
    assert created_artifact.status_code == 201
    body = created_artifact.json()
    assert body["content"] == "private notes"
    assert body["metadata"] == {"source": "chat_attachment"}
