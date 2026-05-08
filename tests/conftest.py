import pytest
from typing import Any, Dict
from pydantic import BaseModel

class MockResponse:
    def __init__(self, content: str):
        self.content = content

class MockStructuredLLM:
    def __init__(self, output_dict: Dict[str, Any], output_model: Any):
        self.output_dict = output_dict
        self.output_model = output_model
        
    def invoke(self, *args, **kwargs):
        # Return a pydantic instance matching the requested output_model
        return self.output_model(**self.output_dict)

class MockLLM:
    def __init__(self, default_response: str = "Mocked LLM Response"):
        self.default_response = default_response
        self._structured_outputs = {}
        
    def invoke(self, *args, **kwargs):
        return MockResponse(self.default_response)
        
    def with_structured_output(self, output_model: Any):
        model_name = output_model.__name__
        output_dict = self._structured_outputs.get(model_name, {})
        return MockStructuredLLM(output_dict, output_model)
        
    def set_structured_output(self, model_name: str, output_dict: Dict[str, Any]):
        self._structured_outputs[model_name] = output_dict

import os
os.environ["GOOGLE_API_KEY"] = "dummy_test_key"

@pytest.fixture(autouse=True)
def mock_llms(mocker):
    """Mocks ChatGoogleGenerativeAI globally."""
    global_mock = MockLLM("Mocked Global Output")
    
    def side_effect_init(self, *args, **kwargs):
        pass
        
    mocker.patch("insight_forge.deep_research.models.ChatGoogleGenerativeAI.invoke", side_effect=global_mock.invoke)
    mocker.patch("insight_forge.deep_research.models.ChatGoogleGenerativeAI.with_structured_output", side_effect=global_mock.with_structured_output)
    
    return global_mock

@pytest.fixture
def mock_search_tool(mocker):
    """Mocks DuckDuckGo search to prevent internet requests."""
    class MockSearch:
        def invoke(self, query: str):
            return f"Mocked search results for: {query}"
            
    mocker.patch("insight_forge.deep_research.nodes.parallel_researchers.DuckDuckGoSearchResults", return_value=MockSearch())

@pytest.fixture
def mock_policy_sync(mocker):
    """Mocks the MCP Client call to prevent subprocess execution."""
    mock_func = mocker.patch("insight_forge.deep_research.nodes.policy_checker.check_policy_sync")
    mock_func.return_value = {"is_restricted": False} # Default safe
    return mock_func
