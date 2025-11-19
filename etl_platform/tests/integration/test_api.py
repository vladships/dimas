"""Integration tests for API endpoints."""
import pytest


class TestHealthEndpoint:
    """Tests for health check endpoint."""

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "etl-platform"
        assert "components" in data


class TestPipelinesEndpoint:
    """Tests for pipelines endpoints."""

    def test_list_pipelines(self, client):
        """Test listing pipelines."""
        response = client.get("/pipelines")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

        # Check pipeline structure
        pipeline = data[0]
        assert "name" in pipeline
        assert "source_type" in pipeline
        assert "sink_table" in pipeline
        assert "mode" in pipeline

    def test_get_pipeline(self, client):
        """Test getting a specific pipeline."""
        response = client.get("/pipelines/netsuite_transactions_full")

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "netsuite_transactions_full"
        assert data["source_type"] == "netsuite"
        assert data["mode"] == "full"

    def test_get_nonexistent_pipeline(self, client):
        """Test getting a nonexistent pipeline."""
        response = client.get("/pipelines/nonexistent")

        assert response.status_code == 404
