from abc import ABC, abstractmethod
from schemas import IncidentRequest, IncidentResponse

class BaseProvider(ABC):
    """
    Abstract base class for all LLM providers.
    
    Any provider — Claude, Ollama, GPT-4, Gemini — must implement
    this single method. The rest of the app only ever calls this.
    
    Interview point: This is the Strategy design pattern. The algorithm
    (which LLM to call) is encapsulated behind an interface so the
    caller never needs to know which one it's using.
    """

    @abstractmethod
    def analyze_incident(self, request: IncidentRequest) -> IncidentResponse:
        """
        Takes a validated incident request.
        Returns a validated incident response.
        Always. Regardless of which model is underneath.
        """
        pass