"""
FastAPI Application for ML Model Inference
Provides REST API endpoints for trained ML models
"""

import os
import sys
import pickle
import logging
import pandas as pd
from typing import Optional, List, Dict, Any
from contextlib import asynccontextmanager

from pydantic import BaseModel, field_validator
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# ---------------- LOGGING ---------------- #

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------- PATH CONFIGURATION ---------------- #

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)

sys.path.insert(0, project_root)

src_path = os.path.join(project_root, "src")
sys.path.insert(0, src_path)

# ---------------- GLOBAL VARIABLES ---------------- #

shopping_model = None
intelligent_system = None
data_df = None

# ---------------- MODEL PATHS ---------------- #

MODELS_DIR = os.path.join(project_root, "models")

SHOPPING_MODEL_PATH = os.path.join(
    MODELS_DIR,
    "shopping_preference_model.pkl"
)

INTELLIGENT_SYSTEM_PATH = os.path.join(
    MODELS_DIR,
    "intelligent_query_system.pkl"
)

DATA_PATH = os.path.join(
    project_root,
    "data",
    "cleaned_data.csv"
)

# ==================== MODEL LOADERS ====================

def load_shopping_model():
    global shopping_model

    if shopping_model is None:
        if os.path.exists(SHOPPING_MODEL_PATH):
            with open(SHOPPING_MODEL_PATH, "rb") as f:
                shopping_model = pickle.load(f)
            logger.info("Shopping preference model loaded")
        else:
            logger.warning("Shopping model not found")

    return shopping_model


def load_intelligent_system():
    global intelligent_system, data_df

    if intelligent_system is None:
        # Strategy A: Try to load from pickle (requires train_intelligent_system module)
        if os.path.exists(INTELLIGENT_SYSTEM_PATH):
            try:
                from train_intelligent_system import IntelligentQuerySystem
                intelligent_system = IntelligentQuerySystem.load(
                    INTELLIGENT_SYSTEM_PATH,
                    DATA_PATH
                )
                logger.info("Intelligent query system loaded from pickle")
            except ImportError:
                logger.warning("train_intelligent_system.py not found. Falling back to UnifiedPipeline.")
                from src.unified_pipeline import UnifiedPipeline
                intelligent_system = UnifiedPipeline(DATA_PATH)
                logger.info("UnifiedPipeline initialized as fallback")
            except Exception as e:
                logger.error(f"Error loading intelligent system: {e}")
                # Fallback to UnifiedPipeline anyway if pickle load fails
                try:
                    from src.unified_pipeline import UnifiedPipeline
                    intelligent_system = UnifiedPipeline(DATA_PATH)
                    logger.info("UnifiedPipeline initialized after failure")
                except Exception as e2:
                    logger.error(f"Ultimate failure: {e2}")

        # Strategy B: If no pickle exists, use UnifiedPipeline directly
        else:
            try:
                from src.unified_pipeline import UnifiedPipeline
                intelligent_system = UnifiedPipeline(DATA_PATH)
                logger.info("UnifiedPipeline initialized (no pickle found)")
            except Exception as e:
                logger.error(f"Error initializing UnifiedPipeline: {e}")

        # Load data for global reference if needed
        if data_df is None and os.path.exists(DATA_PATH):
            data_df = pd.read_csv(DATA_PATH)

    return intelligent_system


# ==================== LIFESPAN (Modern FastAPI) ====================

@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("=" * 40)
    logger.info("Starting Intelligent Query API")
    logger.info("=" * 40)

    load_shopping_model()
    load_intelligent_system()

    logger.info("API Ready")

    yield

    logger.info("Shutting down API")


# ---------------- FASTAPI APP ---------------- #

app = FastAPI(
    title="Intelligent Query System API",
    description="REST API for Shopping Preference Model & Intelligent Query System",
    version="1.0.0",
    lifespan=lifespan
)

# ---------------- CORS ---------------- #

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- STATIC FILES ---------------- #

static_dir = os.path.join(current_dir, "static")

if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

# ==================== PYDANTIC MODELS ====================

class ShoppingPreferenceInput(BaseModel):
    age: int
    monthly_income: int
    daily_internet_hours: float
    smartphone_usage_years: int
    social_media_hours: float
    online_payment_trust_score: int
    tech_savvy_score: int
    monthly_online_orders: int
    monthly_store_visits: int
    avg_online_spend: float
    avg_store_spend: float
    discount_sensitivity: int
    return_frequency: int
    avg_delivery_days: float
    delivery_fee_sensitivity: int
    free_return_importance: int
    product_availability_online: int
    impulse_buying_score: int
    need_touch_feel_score: int
    brand_loyalty_score: int
    environmental_awareness: int
    time_pressure_level: int
    gender: str    # Accepted values: "Male", "Female", "Other"
    city_tier: str # Accepted values: "Tier 1", "Tier 2", "Tier 3"

    # Fix: validate gender and city_tier at schema level so invalid values
    # are rejected with HTTP 422 before reaching model.predict(), preventing
    # a NaN crash caused by unknown keys in the encoding map.

    @field_validator("gender")
    @classmethod
    def check_gender(cls, v: str) -> str:
        valid = {"Male", "Female", "Other"}
        if v not in valid:
            raise ValueError(f"gender must be one of {sorted(valid)}, got '{v}'")
        return v

    @field_validator("city_tier")
    @classmethod
    def check_city_tier(cls, v: str) -> str:
        valid = {"Tier 1", "Tier 2", "Tier 3"}
        if v not in valid:
            raise ValueError(f"city_tier must be one of {sorted(valid)}, got '{v}'")
        return v


class ShoppingPreferenceResponse(BaseModel):
    prediction: str
    prediction_code: int
    forecast_statement: str
    confidence: Optional[float] = None


class QueryInput(BaseModel):
    query: str
    generate_visualization: bool = True
    save_outputs: bool = False


class QueryResponse(BaseModel):
    intent: str
    entities: Dict[str, Any]
    visualization_type: Optional[str]
    chart_columns: List[str]
    summary: str
    json_output: Dict[str, Any]
    image_base64: Optional[str] = None
    query: str


class HealthResponse(BaseModel):
    status: str
    models_loaded: Dict[str, bool]
    data_loaded: bool


# ==================== PYDANTIC MODELS FOR INTENT ENDPOINTS ====================

# Input models for each intent type - with query support
class PredictInput(BaseModel):
    query: str
    generate_visualization: bool = True
    save_outputs: bool = False


class TrendInput(BaseModel):
    query: str
    generate_visualization: bool = True
    save_outputs: bool = False


class CompareInput(BaseModel):
    query: str
    generate_visualization: bool = True
    save_outputs: bool = False


class SummariseInput(BaseModel):
    query: str
    generate_visualization: bool = True
    save_outputs: bool = False


# Response models for each intent
class IntentResponse(BaseModel):
    intent: str
    entities: Dict[str, Any]
    visualization_type: Optional[str]
    chart_columns: List[str]
    summary: str
    json_output: Dict[str, Any]
    image_base64: Optional[str] = None
    query: str


# ==================== BASIC ENDPOINTS ====================

@app.get("/")
async def root():
    return {
        "message": "Intelligent Query System API",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():

    return HealthResponse(
        status="healthy",
        models_loaded={
            "shopping_preference": shopping_model is not None,
            "intelligent_query_system": intelligent_system is not None
        },
        data_loaded=data_df is not None
    )


# ==================== SHOPPING PREDICTION ====================

# Encoding mappings (must match training)
GENDER_ENCODING = {"Male": 0, "Female": 1, "Other": 2}
CITY_TIER_ENCODING = {"Tier 1": 1, "Tier 2": 2, "Tier 3": 3}


def encode_input_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Encode categorical columns to match training format
    
    Args:
        df: Input DataFrame with raw values
    
    Returns:
        DataFrame with encoded values
    """
    df_encoded = df.copy()
    
    # Encode gender (accepts both string and int)
    if "gender" in df_encoded.columns:
        if isinstance(df_encoded["gender"].iloc[0], str):
            df_encoded["gender"] = df_encoded["gender"].map(GENDER_ENCODING)
    
    # Encode city_tier (accepts both string and int)  
    if "city_tier" in df_encoded.columns:
        if isinstance(df_encoded["city_tier"].iloc[0], str):
            df_encoded["city_tier"] = df_encoded["city_tier"].map(CITY_TIER_ENCODING)
    
    return df_encoded


@app.post("/predict/shopping-preference", response_model=ShoppingPreferenceResponse)
async def predict_shopping_preference(input_data: ShoppingPreferenceInput):

    model = load_shopping_model()

    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    try:

        df_input = pd.DataFrame([input_data.model_dump()])
        
        # Encode categorical columns
        df_input = encode_input_data(df_input)

        prediction = model.predict(df_input)[0]

        mapping = {
            0: "Online",
            1: "Hybrid",
            2: "Store"
        }

        result = mapping.get(prediction, "Unknown")

        return ShoppingPreferenceResponse(
            prediction=result,
            prediction_code=int(prediction),
            forecast_statement=f"Predicted shopping preference: {result}"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== BATCH PREDICTION ====================

@app.post("/predict/batch")
async def predict_batch(inputs: List[ShoppingPreferenceInput]):

    model = load_shopping_model()

    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    df = pd.DataFrame([i.model_dump() for i in inputs])
    
    # Encode categorical columns
    df = encode_input_data(df)

    predictions = model.predict(df)

    mapping = {0: "Online", 1: "Hybrid", 2: "Store"}

    results = []

    for p in predictions:
        results.append({
            "prediction": mapping.get(p, "Unknown"),
            "prediction_code": int(p)
        })

    return {"predictions": results}


# ==================== INTELLIGENT QUERY ====================

@app.post("/process/query", response_model=QueryResponse)
async def process_query(input_data: QueryInput):

    system = load_intelligent_system()

    if system is None:
        raise HTTPException(
            status_code=503,
            detail="Intelligent query system not loaded"
        )

    try:

        result = system.process_query(
            query=input_data.query,
            generate_visualization=input_data.generate_visualization,
            save_outputs=input_data.save_outputs
        )

        return QueryResponse(
            intent=result.get("intent", "Unknown"),
            entities=result.get("entities", {}),
            visualization_type=result.get("visualization"),
            chart_columns=result.get("visualization_data_columns", result.get("json_output", {}).get("columns", [])),
            summary=result.get("summary", ""),
            json_output=result.get("json_output", {}),
            image_base64=result.get("image_base64"),
            query=input_data.query
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== DEDICATED INTENT ENDPOINTS ====================

# -------------------- PREDICT ENDPOINT --------------------
@app.post("/intent/predict", response_model=IntentResponse)
async def predict_intent(input_data: PredictInput):
    """
    Predict endpoint - for forecasting/prediction queries.
    Example: "Predict monthly income for next year"
    The NLU intent detected from the query is returned (not hardcoded).
    """
    system = load_intelligent_system()

    if system is None:
        raise HTTPException(
            status_code=503,
            detail="Intelligent query system not loaded"
        )

    try:
        query = input_data.query

        result = system.process_query(
            query=query,
            generate_visualization=input_data.generate_visualization,
            save_outputs=input_data.save_outputs
        )

        # Fix: return the actual NLU-detected intent, not a hardcoded string.
        # If the caller wants to force Predict intent they should phrase the
        # query accordingly (e.g. "Predict monthly income for next year").
        return IntentResponse(
            intent=result.get("intent", "Predict"),
            entities=result.get("entities", {}),
            visualization_type=result.get("visualization"),
            chart_columns=result.get("visualization_data_columns", []),
            summary=result.get("summary", ""),
            json_output=result.get("json_output", {}),
            image_base64=result.get("image_base64"),
            query=query
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# -------------------- TREND ENDPOINT --------------------
@app.post("/intent/trend", response_model=IntentResponse)
async def trend_intent(input_data: TrendInput):
    """
    Trend endpoint - for analyzing trends over time.
    Example: "Show the trend of monthly online orders"
    The NLU intent detected from the query is returned (not hardcoded).
    """
    system = load_intelligent_system()

    if system is None:
        raise HTTPException(
            status_code=503,
            detail="Intelligent query system not loaded"
        )

    try:
        query = input_data.query

        result = system.process_query(
            query=query,
            generate_visualization=input_data.generate_visualization,
            save_outputs=input_data.save_outputs
        )

        # Fix: return actual NLU-detected intent instead of hardcoding "Trend"
        return IntentResponse(
            intent=result.get("intent", "Trend"),
            entities=result.get("entities", {}),
            visualization_type=result.get("visualization"),
            chart_columns=result.get("visualization_data_columns", []),
            summary=result.get("summary", ""),
            json_output=result.get("json_output", {}),
            image_base64=result.get("image_base64"),
            query=query
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# -------------------- COMPARE ENDPOINT --------------------
@app.post("/intent/compare", response_model=IntentResponse)
async def compare_intent(input_data: CompareInput):
    """
    Compare endpoint - for comparing categories/groups.
    Example: "Compare discount sensitivity between genders"
    The NLU intent detected from the query is returned (not hardcoded).
    """
    system = load_intelligent_system()

    if system is None:
        raise HTTPException(
            status_code=503,
            detail="Intelligent query system not loaded"
        )

    try:
        query = input_data.query

        result = system.process_query(
            query=query,
            generate_visualization=input_data.generate_visualization,
            save_outputs=input_data.save_outputs
        )

        # Fix: return actual NLU-detected intent instead of hardcoding "Compare"
        return IntentResponse(
            intent=result.get("intent", "Compare"),
            entities=result.get("entities", {}),
            visualization_type=result.get("visualization"),
            chart_columns=result.get("visualization_data_columns", []),
            summary=result.get("summary", ""),
            json_output=result.get("json_output", {}),
            image_base64=result.get("image_base64"),
            query=query
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# -------------------- SUMMARISE ENDPOINT --------------------
@app.post("/intent/summarise", response_model=IntentResponse)
async def summarise_intent(input_data: SummariseInput):
    """
    Summarise endpoint - for generating summaries/overviews.
    Example: "Give an overview of customer income distribution"
    The NLU intent detected from the query is returned (not hardcoded).
    """
    system = load_intelligent_system()

    if system is None:
        raise HTTPException(
            status_code=503,
            detail="Intelligent query system not loaded"
        )

    try:
        query = input_data.query

        result = system.process_query(
            query=query,
            generate_visualization=input_data.generate_visualization,
            save_outputs=input_data.save_outputs
        )

        # Fix: return actual NLU-detected intent instead of hardcoding "Summarise"
        return IntentResponse(
            intent=result.get("intent", "Summarise"),
            entities=result.get("entities", {}),
            visualization_type=result.get("visualization"),
            chart_columns=result.get("visualization_data_columns", []),
            summary=result.get("summary", ""),
            json_output=result.get("json_output", {}),
            image_base64=result.get("image_base64"),
            query=query
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

from nlp.nlp_api_endpoints import nlp_router
app.include_router(nlp_router)

# ==================== RUN SERVER ====================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "api.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )