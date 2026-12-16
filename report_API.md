# AgriEdgeMENA API Report

## Scope (scanned files)
API-related files scanned in this repository:

- `backend/main.py` — FastAPI app (actual runnable/mounted endpoints)
- `backend/watering_api.py` — APIRouter for watering assessments (**defined but not mounted by `main.py`**)
- `backend/agriedge/__init__.py` — exports `assess_watering`, `WateringResult`
- `backend/agriedge/watering.py` — deterministic watering assessment logic
- `backend/agriedge/questionnaires.py` — questionnaire codes/choices, parsing, validation
- `backend/agriedge/knowledge.py` — KB loader/validator (`rules.json` / `references.json`)
- `backend/data/knowledge/rules.json` — watering KB (checked: `rule_version` 2.0.0, tomato/soil scope)
- `tests/watering_integration_tests/test_watering_api.py` — confirms watering router contract
- `requirements.txt`, `README.md`, `docs/vision_training.md` — context

No other HTTP API server was found. The frontend is Streamlit (`frontend/app.py`), and `vision/` contains training/evaluation code.

## Base / runtime
- **Framework:** FastAPI
- **App (actual):** `backend/main.py` (`Agri-Edge MENA Vision + Knowledge API`, version `1.1.0`)
- **Default local base URL:** `http://localhost:8000`
- **Model loaded at startup:** YOLO26n-cls weights from `artifacts/yolo/run_02/best.pt` (fails startup if missing)
- **Device:** CUDA if available, else CPU

## Mounted endpoints (`backend/main.py`)

| Method | Path | Description |
|---|---|---|
| GET | `/` | API info |
| GET | `/health` | Health/status |
| POST | `/predict` | Tomato leaf disease image classification |
| POST | `/assessments/watering` | Deterministic tomato watering assessment (KB rules) |

---

### `GET /`
Returns basic API information.

**Response 200 (example):**
```json
{
  "message": "Agri-Edge MENA Vision + Knowledge API",
  "model": "YOLO26n-cls",
  "run": "run_02",
  "endpoints": ["/health", "/predict", "/assessments/watering"]
}
```

---

### `GET /health`
Health check.

**Response 200 (example):**
```json
{
  "status": "ok",
  "model_loaded": true,
  "device": "cpu"
}
```

---

### `POST /predict`
Classifies a tomato leaf image using the trained YOLO26n-cls model (`run_02`).

**Request**
- Content-Type: `multipart/form-data`
- Field: `file` (required) — image file

**Validation rules (from code):**
- File must not be empty (`400`)
- Max size: 10 MB (`413`)
- Allowed formats: `JPEG`, `PNG`, `WEBP` (`415`)
- Max pixel count: `20,000,000` (`413`)
- Must be a readable/valid image (`400`)

**Preprocessing/inference notes:**
- Image is decoded in memory (not saved to disk), converted to RGB.
- Uses deterministic evaluation transform (`build_transforms(mean=(0,0,0), std=(1,1,1))`).
- Inference runs under a lock with `torch.inference_mode()`; probabilities via softmax.

**Response 200 (example shape):**
```json
{
  "model": "YOLO26n-cls",
  "run": "run_02",
  "class_id": 0,
  "class_name": "Tomato___healthy",
  "confidence": 0.998765,
  "probabilities": {
    "Tomato___healthy": 0.998765,
    "Tomato___Late_blight": 0.000812,
    "Tomato___Leaf_Mold": 0.000423
  }
}
```

**Error responses:**
- `400` — empty/invalid/unreadable image
- `413` — image too large (bytes or dimensions)
- `415` — unsupported image format

---

### `POST /assessments/watering` (main app)
Runs the deterministic tomato watering knowledge-base rules against questionnaire answers.

**Request**
- Content-Type: `application/json`
- Body:
```json
{
  "answers": {
    "C01": "tomato",
    "C02": "open_field",
    "W01": "dry",
    "W02": "below_surface_near_roots",
    "W03": "normal",
    "W04": "no"
  }
}
```

**Request schema (main.py):**
- `answers` (object, required by model default `{}`): map of stable question codes to answer values.

**Behavior (from code):**
- Deterministic rule evaluation (no I/O/clock/randomness in assessment).
- Missing/invalid/contradictory answers are **not guessed**; they are represented in validation/gap fields (`validation_issues`, `missing_or_conflicting_fields`) and may affect the selected rule.
- The KB does not invent irrigation quantities/schedules.
- If the knowledge base cannot be loaded: `500` with `"Watering knowledge base could not be loaded."`

**Response 200 (shape / key fields):**
```json
{
  "status_id": "WR05",
  "status": "possible_watering_need",
  "matched_rule_ids": ["WR05"],
  "observed_evidence": [
    {"field": "C01", "value": "tomato", "text": "Crop: Tomato"}
  ],
  "missing_or_conflicting_fields": [
    {"field": "W03", "kind": "missing", "detail": "W03 was not answered."}
  ],
  "context_warnings": [],
  "next_steps": [
    {"id": "WR05.S1", "text": "Confirm the dryness by checking the root zone at another point."}
  ],
  "source_ids": ["..."],
  "rule_version": "2.0.0",
  "title": "Possible watering need",
  "reason": "...",
  "caution": "...",
  "validation_issues": [
    {"field": "W03", "code": "MISSING", "severity": "missing", "message": "W03 was not answered."}
  ]
}
```
*(Field values depend on answers; example shows structure.)*

**Error responses:**
- `500` — watering knowledge base unavailable/invalid (main app maps to 500)

## Watering questionnaire model (from `backend/agriedge/questionnaires.py`)

Stable field codes (19 total):

| Code | Field | Type / notes |
|---|---|---|
| C01 | `crop` | required; enum (`tomato`, `other_crop`, `not_sure`) |
| C02 | `growing_system` | required; enum (`open_field`, `soil_greenhouse`, `soil_container`, `hydroponic_soilless`, `not_sure`) |
| C03 | `growth_stage` | optional enum |
| C04 | `soil_type` | optional enum |
| W01 | `root_zone_moisture` | required; enum (`dry`, `slightly_moist`, `adequately_moist`, `very_wet_saturated`, `not_sure`) |
| W02 | `moisture_check` | required; enum (`below_surface_near_roots`, `surface_only`, `not_sure`) |
| W03 | `drainage` | required |
| W04 | `wilting` | required |
| W05 | `wilting_timing` | conditional (relevant when wilting is mild/severe) |
| W06 | `last_irrigation` | optional |
| W07 | `rain_reached_soil` | conditional (open field / soil container context) |
| W08 | `irrigation_method` | optional |
| W09 | `air_temperature` | optional (context) |
| W10 | `humidity` | optional (context) |
| W11 | `sunlight` | optional (context) |
| W12 | `wind` | optional (context) |
| W13 | `mulch` | optional (context) |
| W14 | `irrigation_problem` | optional |
| W15 | `warning_signs` | multi-select enum |

Notes:
- `not_sure` / unknown is an explicit supported value; unanswered is treated as missing/unknown depending on field.
- Parsing accepts stable codes, enum members, and accepted labels/aliases; invalid values become validation issues.
- Hidden dependent answers are ignored (reported as info).
- Contradictions are detected (e.g., moisture not checked vs checked below surface; `none` + warning sign in W15).

## Additional router (defined, not mounted): `backend/watering_api.py`

`backend/watering_api.py` defines `APIRouter(prefix="/assessments", tags=["Assessments"])` with a richer contract. It is **not** included by `backend/main.py`.

To mount it:
```python
from backend.watering_api import router as watering_router
app.include_router(watering_router)
```

### Router endpoints (when mounted)

| Method | Path | Description |
|---|---|---|
| GET | `/assessments/watering/questions` | Returns watering questionnaire schema/metadata for frontend |
| POST | `/assessments/watering` | Evaluates watering assessment (richer request/response) |

#### `GET /assessments/watering/questions`
**Response 200 includes:**
- `module`, `rule_version`, `scope`, `review_status`, `requires_expert_review`
- `questions[]`: 19 fields with `code`, `field`, `title`, `required`, `multiple`, `options[{value,label}]`
- `conditional_visibility` (e.g. `W05` depends on `W04`; `W07` depends on `C02`; `W14` depends on `W01`/`W06`)

**Errors:** `503` if KB unavailable/invalid.

#### `POST /assessments/watering` (router version)
**Request body:**
```json
{
  "answers": { "C01": "tomato", "C02": "open_field", "W01": "dry", "W02": "below_surface_near_roots", "W03": "normal", "W04": "no" },
  "strict": false
}
```
- `answers` (object): question-code keyed answers
- `strict` (bool, default `false`):
  - `false`: invalid/contradictory answers treated as "not sure" (reported in result)
  - `true`: invalid/contradictory answers return `422` with issue details

**Response 200:** metadata (`module`, `rule_version`, `scope`, `review_status`, `requires_expert_review`) + `result` (same `WateringResult` structure).

**Errors:**
- `422` when `strict=true` and answers are invalid/contradictory (includes `detail.issues`)
- `503` when KB unavailable/invalid

## Postman collection
A ready-to-import Postman Collection (v2.1) was generated at:

- `docs/AgriEdgeMENA_API.postman_collection.json`

It contains:
- `baseUrl` variable (`http://localhost:8000`)
- Main app endpoints (`/`, `/health`, `/predict`, `/assessments/watering`) with examples
- Watering router endpoints (marked as not mounted by `main.py`) with schema/examples
- Notes on validation, request formats, and the main-vs-router difference

**Import:** Postman → Import → select `docs/AgriEdgeMENA_API.postman_collection.json`. For `/predict`, set form-data `file` to a local image.
