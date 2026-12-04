"""Tests for specimen endpoints."""

from unittest.mock import AsyncMock, patch

import pytest

SPECIMEN_PAYLOAD = {
    "common_name": "Honeybee",
    "scientific_name": "Apis mellifera",
    "category": "insect",
    "description": "A flying insect known for producing honey and pollinating plants.",
    "habitat": "Meadows, gardens, forests",
    "diet": "Nectar, pollen",
    "region": "Worldwide",
    "danger_level": "mildly-dangerous",
    "source": "https://en.wikipedia.org/wiki/Honey_bee",
}


@pytest.mark.asyncio
async def test_create_specimen(client):
    response = await client.post("/api/v1/specimens", json=SPECIMEN_PAYLOAD)
    assert response.status_code == 201
    data = response.json()
    assert data["common_name"] == "Honeybee"
    assert data["scientific_name"] == "Apis mellifera"
    assert data["category"] == "insect"
    assert data["danger_level"] == "mildly-dangerous"
    assert "id" in data


@pytest.mark.asyncio
async def test_create_specimen_minimal(client):
    """Only required fields — common_name and description."""
    payload = {"common_name": "Mystery Bug", "description": "Found in the garden."}
    response = await client.post("/api/v1/specimens", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["common_name"] == "Mystery Bug"
    assert data["category"] == "insect"       # default
    assert data["danger_level"] == "unknown"   # default


@pytest.mark.asyncio
async def test_list_specimens_empty(client):
    response = await client.get("/api/v1/specimens")
    assert response.status_code == 200
    data = response.json()
    assert data["items"] == []
    assert data["total"] == 0


@pytest.mark.asyncio
async def test_get_specimen_not_found(client):
    response = await client.get("/api/v1/specimens/nonexistent-id")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_and_get_specimen(client):
    # Create
    create_resp = await client.post("/api/v1/specimens", json=SPECIMEN_PAYLOAD)
    specimen_id = create_resp.json()["id"]

    # Retrieve
    get_resp = await client.get(f"/api/v1/specimens/{specimen_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["common_name"] == "Honeybee"


@pytest.mark.asyncio
async def test_query_specimens(client):
    # Add a specimen first
    await client.post("/api/v1/specimens", json=SPECIMEN_PAYLOAD)

    # Mock LLM so test never calls Gemini
    with patch("app.services.llm_service.ask_llm", new=AsyncMock(return_value="Honeybees are fascinating pollinators.")):
        response = await client.post("/api/v1/query", json={"question": "honey"})
    assert response.status_code == 200
    data = response.json()
    assert data["question"] == "honey"
    assert len(data["sources"]) >= 1
    assert data["sources"][0]["common_name"] == "Honeybee"


@pytest.mark.asyncio
async def test_query_no_results(client):
    with patch("app.services.llm_service.ask_llm", new=AsyncMock(return_value="Dinosaurs are not bugs.")):
        response = await client.post("/api/v1/query", json={"question": "dinosaur"})
    assert response.status_code == 200
    data = response.json()
    assert len(data["sources"]) == 0   # no DB matches
    assert len(data["answer"]) > 0     # Gemini still answers


@pytest.mark.asyncio
async def test_smart_add_does_not_expose_ai_error(client):
    with patch(
        "app.services.specimen_service.validate_bug",
        new=AsyncMock(side_effect=RuntimeError("provider-secret-detail")),
    ):
        response = await client.post("/api/v1/specimens/smart", json={"common_name": "Honeybee"})

    assert response.status_code == 503
    assert "provider-secret-detail" not in response.text
    assert response.json()["detail"] == "AI service unavailable. Please try again in a moment."


@pytest.mark.asyncio
async def test_query_rejects_overlong_question(client):
    response = await client.post("/api/v1/query", json={"question": "x" * 2001})
    assert response.status_code == 422

