import pytest
from unittest.mock import patch, MagicMock
from astro.ai.daily_prediction_summary import generate_daily_summary_for_user

def test_summary_generation_flow(mock_call_llm):
    # Mock LLM response
    mock_call_llm.return_value = {
        "text": '{"hindi": {"summary": "Test"}, "english": {"summary": "Test"}}',
        "model": "mock-model"
    }
    
    # Test inputs
    dob = "1990-01-01"
    birth_time = "10:00"
    birth_place = "New Delhi, India"
    
    result = generate_daily_summary_for_user(
        dob=dob,
        birth_time=birth_time,
        birth_place=birth_place
    )
    
    if result["status"] != "success":
        print(f"Error: {result.get('error')}")
    assert result["status"] == "success"
    assert "context" in result
    ctx = result["context"]
    assert "kundali" in ctx
    assert "panchang" in ctx
    assert "transit" in ctx
    assert "rules" in ctx
    assert "rag_hits" in ctx
    
    # Verify rules were generated
    assert "today_do" in ctx["rules"] or "mood" in ctx["rules"]
    
    # Verify RAG was queried (we have dummy data)
    # rag_hits might be empty if no query matched, but the list should exist
    assert isinstance(ctx["rag_hits"], list)
    
    # Verify prompt was constructed (implicitly by call_llm being called)
    mock_call_llm.assert_called_once()
    call_args = mock_call_llm.call_args
    assert "prompt" in call_args[1]["payload"]
    prompt = call_args[1]["payload"]["prompt"]
    assert "Pandit Ji" in prompt
    assert "TOON" in prompt

if __name__ == "__main__":
    with patch("astro.ai.daily_prediction_summary.call_llm") as mock_call_llm:
        try:
            test_summary_generation_flow(mock_call_llm)
            print("Test Passed!")
        except AssertionError as e:
            print(f"Test Failed: {e}")
        except Exception as e:
            print(f"An error occurred: {e}")
