"""
Tests for restocking API endpoints and the extended demand forecast data.
"""
from datetime import date, timedelta

import pytest

import main


@pytest.fixture(autouse=True)
def clear_restocking_orders():
    """Keep tests independent: submitted orders live in module-level memory."""
    main.restocking_orders.clear()
    yield
    main.restocking_orders.clear()


@pytest.fixture
def forecasts(client):
    return {f["item_sku"]: f for f in client.get("/api/demand").json()}


class TestDemandForecastPricing:
    """Demand forecasts must carry the cost and lead time data used for restocking."""

    def test_demand_forecast_has_restocking_fields(self, client):
        data = client.get("/api/demand").json()
        assert len(data) > 0

        for item in data:
            assert isinstance(item["unit_cost"], (int, float))
            assert item["unit_cost"] > 0
            assert isinstance(item["lead_time_days"], int)
            assert item["lead_time_days"] > 0
            assert item["category"]


class TestRestockingOrders:
    """Test suite for restocking order endpoints."""

    def test_get_restocking_orders_initially_empty(self, client):
        response = client.get("/api/restocking/orders")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_restocking_order(self, client, forecasts):
        payload = {
            "budget": 5000,
            "items": [
                {"item_sku": "GSK-203", "quantity": 100},
                {"item_sku": "WDG-001", "quantity": 50},
            ],
        }
        response = client.post("/api/restocking/orders", json=payload)
        assert response.status_code == 201

        order = response.json()
        assert order["status"] == "Submitted"
        assert order["budget"] == 5000
        assert len(order["items"]) == 2

        expected_total = 100 * forecasts["GSK-203"]["unit_cost"] + 50 * forecasts["WDG-001"]["unit_cost"]
        assert abs(order["total_cost"] - expected_total) < 0.01

    def test_order_lead_time_is_longest_line(self, client, forecasts):
        payload = {
            "budget": 100000,
            "items": [
                {"item_sku": "GSK-203", "quantity": 1},
                {"item_sku": "MTR-304", "quantity": 1},
            ],
        }
        order = client.post("/api/restocking/orders", json=payload).json()

        expected = max(forecasts["GSK-203"]["lead_time_days"], forecasts["MTR-304"]["lead_time_days"])
        assert order["lead_time_days"] == expected

        delivery = date.fromisoformat(order["expected_delivery_date"])
        created = date.fromisoformat(order["created_date"])
        assert delivery - created == timedelta(days=expected)

    def test_server_ignores_client_prices(self, client, forecasts):
        """Unit cost is taken from forecast data, never from the request."""
        payload = {
            "budget": 1000,
            "items": [{"item_sku": "GSK-203", "quantity": 10, "unit_cost": 0.01}],
        }
        order = client.post("/api/restocking/orders", json=payload).json()
        assert order["items"][0]["unit_cost"] == forecasts["GSK-203"]["unit_cost"]

    def test_submitted_order_appears_in_list_newest_first(self, client):
        first = client.post(
            "/api/restocking/orders",
            json={"budget": 1000, "items": [{"item_sku": "GSK-203", "quantity": 1}]},
        ).json()
        second = client.post(
            "/api/restocking/orders",
            json={"budget": 1000, "items": [{"item_sku": "GSK-203", "quantity": 2}]},
        ).json()
        assert first["id"] != second["id"]

        listed = client.get("/api/restocking/orders").json()
        assert [o["id"] for o in listed] == [second["id"], first["id"]]

    def test_order_exceeding_budget_rejected(self, client):
        response = client.post(
            "/api/restocking/orders",
            json={"budget": 10, "items": [{"item_sku": "MTR-304", "quantity": 5}]},
        )
        assert response.status_code == 400
        assert "budget" in response.json()["detail"].lower()
        assert client.get("/api/restocking/orders").json() == []

    def test_empty_order_rejected(self, client):
        response = client.post("/api/restocking/orders", json={"budget": 1000, "items": []})
        assert response.status_code == 400
        assert "detail" in response.json()

    def test_unknown_sku_rejected(self, client):
        response = client.post(
            "/api/restocking/orders",
            json={"budget": 1000, "items": [{"item_sku": "NOPE-000", "quantity": 1}]},
        )
        assert response.status_code == 400
        assert "unknown" in response.json()["detail"].lower()

    def test_duplicate_sku_rejected(self, client):
        response = client.post(
            "/api/restocking/orders",
            json={
                "budget": 1000,
                "items": [
                    {"item_sku": "GSK-203", "quantity": 1},
                    {"item_sku": "GSK-203", "quantity": 1},
                ],
            },
        )
        assert response.status_code == 400

    @pytest.mark.parametrize("quantity", [0, -5])
    def test_non_positive_quantity_rejected(self, client, quantity):
        response = client.post(
            "/api/restocking/orders",
            json={"budget": 1000, "items": [{"item_sku": "GSK-203", "quantity": quantity}]},
        )
        assert response.status_code == 400

    def test_negative_budget_rejected(self, client):
        response = client.post(
            "/api/restocking/orders",
            json={"budget": -1, "items": [{"item_sku": "GSK-203", "quantity": 1}]},
        )
        assert response.status_code == 400

    def test_missing_fields_return_validation_error(self, client):
        response = client.post("/api/restocking/orders", json={"items": []})
        assert response.status_code == 422
