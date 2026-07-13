from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from schemas import IncidentRequest, IncidentResponse
from services.factory import get_provider
import json

app = FastAPI(
    title="Ref Call API",
    description="Football rules explainer — IFAB Laws + Claude/Ollama",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instantiate provider once at startup, not on every request
provider = get_provider()


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "provider": type(provider).__name__   # tells you which provider is active
    }

@app.get("/retrieve")
def retrieve(query: str, top_k: int = 3):
    from services.vector_store import get_vector_store
    store = get_vector_store()
    chunks = store.search(query, top_k=top_k)
    return {
        "query": query,
        "chunks_retrieved": len(chunks),
        "chunks": chunks
    }


@app.post("/analyze", response_model=IncidentResponse)
def analyze(request: IncidentRequest):
    if not request.description and not request.image_base64:
        raise HTTPException(
            status_code=422,
            detail="Provide at least a description or an image"
        )
    try:
        return provider.analyze_incident(request)
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=502, detail=f"Model returned invalid JSON: {e}")
    except ValueError as e:
        raise HTTPException(status_code=502, detail=f"Schema validation failed: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/controversy-types")
def get_controversy_types():
    from schemas import ControversyType
    return {"types": [t.value for t in ControversyType]}

@app.get("/classify")
def classify(query: str, match_name: str = ""):
    """
    Debug endpoint — shows what controversy type gets
    classified for any query before retrieval runs.

    Use this to verify the classifier is routing correctly.
    
    Examples to test:
    /classify?query=player+looked+offside+when+goal+was+scored
    /classify?query=goalkeeper+moved+before+penalty+was+taken
    /classify?query=player+dived+in+the+penalty+area
    """
    from services.classifier import get_classifier
    classifier = get_classifier()
    controversy_type, confidence = classifier.classify(query, match_name)
    return {
        "query": query,
        "controversy_type": controversy_type.value,
        "confidence": confidence
    }