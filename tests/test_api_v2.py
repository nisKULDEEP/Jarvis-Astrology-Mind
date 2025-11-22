import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
from main import app
import os

client = TestClient(app)

def test_daily_prediction_endpoint(mock_gen):
    # Mock successful response
    mock_gen.return_value = {
        "status": "success",
        "summary": {"hindi": "...", "english": "..."},
        "context": {}
    }
    
    api_key = os.getenv("INTERNAL_API_KEY", "default-secret-key")
    headers = {"x-internal-api-key": api_key}
    
    payload = {
        "dob": "1990-01-01",
        "birth_time": "10:00",
        "birth_place": "New Delhi, India"
    }
    
    response = client.post("/v1/prediction/today", json=payload, headers=headers)
    
    if response.status_code != 200:
        print(f"API Error: {response.status_code} - {response.text}")
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "summary" in data
    
    # Verify mock was called
    mock_gen.assert_called_once()
    args = mock_gen.call_args
    assert args[1]["dob"] == "1990-01-01"

if __name__ == "__main__":
    # Manual run for debugging
    with patch("astro.api.prediction.generate_daily_summary_for_user") as mock_gen:
        try:
            test_daily_prediction_endpoint(mock_gen)
            print("Test Passed!")
        except AssertionError as e:
            print(f"Test Failed: {e}")
        except Exception as e:
            print(f"An error occurred: {e}")
