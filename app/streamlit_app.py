import os
import sys
from pathlib import Path

import requests
import streamlit as st

PROJECT_ROOT = Path(__file__).parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from schemas.features import (
    FEATURE_CONSTRAINTS,
    NEIGHBORHOOD_VALUES,
    QUALITY_VALUES,
)


API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

FIELD_ORDER = [
    "Neighborhood",
    "ExterQual",
    "KitchenQual",
    "BsmtQual",
    "OverallQual",
    "GrLivArea",
    "GarageCars",
    "FirstFlrSF",
    "YearBuilt",
    "FullBath",
    "TotRmsAbvGrd",
    "YearRemodAdd",
]

FIELD_LABELS = {
    "Neighborhood": "Neighborhood",
    "ExterQual": "Exterior Quality",
    "KitchenQual": "Kitchen Quality",
    "BsmtQual": "Basement Quality",
    "OverallQual": "Overall Quality",
    "GrLivArea": "Living Area (sq ft)",
    "GarageCars": "Garage Capacity (cars)",
    "FirstFlrSF": "First Floor Area (sq ft)",
    "YearBuilt": "Year Built",
    "FullBath": "Full Bathrooms",
    "TotRmsAbvGrd": "Rooms Above Grade",
    "YearRemodAdd": "Year Remodeled",
}

FEATURE_SOURCES = {
    field_name: "default"
    for field_name in FIELD_ORDER
}

NEIGHBORHOOD_OPTIONS = sorted(NEIGHBORHOOD_VALUES)
QUALITY_OPTIONS = sorted(QUALITY_VALUES)

DEFAULT_FORM_DATA = {
    "Neighborhood": None,
    "ExterQual": None,
    "KitchenQual": None,
    "BsmtQual": None,
    "OverallQual": None,
    "GrLivArea": None,
    "GarageCars": None,
    "FirstFlrSF": None,
    "YearBuilt": None,
    "FullBath": None,
    "TotRmsAbvGrd": None,
    "YearRemodAdd": None,
}

NUMERIC_FIELDS = {
    "OverallQual": FEATURE_CONSTRAINTS["OverallQual"],
    "GrLivArea": FEATURE_CONSTRAINTS["GrLivArea"],
    "GarageCars": FEATURE_CONSTRAINTS["GarageCars"],
    "FirstFlrSF": FEATURE_CONSTRAINTS["1stFlrSF"],
    "YearBuilt": FEATURE_CONSTRAINTS["YearBuilt"],
    "FullBath": FEATURE_CONSTRAINTS["FullBath"],
    "TotRmsAbvGrd": FEATURE_CONSTRAINTS["TotRmsAbvGrd"],
    "YearRemodAdd": FEATURE_CONSTRAINTS["YearRemodAdd"],
}


def init_state() -> None:
    if "description" not in st.session_state:
        st.session_state.description = ""
    if "form_data" not in st.session_state:
        st.session_state.form_data = DEFAULT_FORM_DATA.copy()
    if "field_sources" not in st.session_state:
        st.session_state.field_sources = FEATURE_SOURCES.copy()
    if "extracted_features" not in st.session_state:
        st.session_state.extracted_features = {}
    if "predicted_price" not in st.session_state:
        st.session_state.predicted_price = None
    if "interpretation" not in st.session_state:
        st.session_state.interpretation = ""
    if "status" not in st.session_state:
        st.session_state.status = ""
    if "message" not in st.session_state:
        st.session_state.message = ""
    if "missing_fields" not in st.session_state:
        st.session_state.missing_fields = []
    if "pending_widget_sync" not in st.session_state:
        st.session_state.pending_widget_sync = True


def reset_state() -> None:
    st.session_state.form_data = DEFAULT_FORM_DATA.copy()
    st.session_state.field_sources = FEATURE_SOURCES.copy()
    st.session_state.extracted_features = {}
    st.session_state.predicted_price = None
    st.session_state.interpretation = ""
    st.session_state.status = ""
    st.session_state.message = ""
    st.session_state.missing_fields = []
    st.session_state.pending_widget_sync = True
    for field_name in FIELD_ORDER:
        widget_key = f"widget_{field_name}"
        if widget_key in st.session_state:
            del st.session_state[widget_key]


def post_json(endpoint: str, payload: dict) -> dict:
    response = requests.post(f"{API_BASE_URL}{endpoint}", json=payload, timeout=60)
    response.raise_for_status()
    return response.json()


def apply_extracted_features(extracted_features: dict) -> None:
    extracted_fields = set(extracted_features.get("extracted_fields", []))

    for key, value in extracted_features.items():
        if key in {"extracted_fields", "missing_fields"} or value is None:
            continue
        if key in st.session_state.form_data:
            st.session_state.form_data[key] = value
            st.session_state.field_sources[key] = "llm" if key in extracted_fields else "default"


def apply_query_result(result: dict) -> None:
    extracted = result.get("extracted_features", {})
    st.session_state.status = result.get("status", "")
    st.session_state.message = result.get("message", "")
    st.session_state.extracted_features = extracted
    st.session_state.missing_fields = extracted.get("missing_fields", [])
    apply_extracted_features(extracted)
    st.session_state.predicted_price = result.get("predicted_price")
    st.session_state.interpretation = result.get("interpretation") or ""
    st.session_state.pending_widget_sync = True


def sync_widget_state_from_form_data() -> None:
    if not st.session_state.pending_widget_sync:
        return

    for field_name in FIELD_ORDER:
        widget_key = f"widget_{field_name}"
        value = st.session_state.form_data[field_name]

        if field_name in NUMERIC_FIELDS:
            st.session_state[widget_key] = "" if value is None else str(value)
        else:
            st.session_state[widget_key] = "Select an option" if value is None else value

    st.session_state.pending_widget_sync = False


def mark_field_as_user_entered(field_name: str) -> None:
    st.session_state.field_sources[field_name] = "user"


def field_help_text(field_name: str) -> str:
    source = st.session_state.field_sources.get(field_name, "default")

    if field_name in st.session_state.missing_fields:
        return "Missing from extraction. Please review or fill this field."
    if source == "llm":
        return "Prefilled from the AI extraction. Review before running prediction."
    if source == "user":
        return "Edited by you."
    return "Default value. Replace it if it does not match the property."


def render_selectbox(field_name: str, options: list[str]) -> None:
    label = FIELD_LABELS[field_name]
    widget_key = f"widget_{field_name}"
    current_value = st.session_state.form_data[field_name]
    selectable_options = ["Select an option"] + options

    if widget_key not in st.session_state:
        st.session_state[widget_key] = "Select an option" if current_value is None else current_value

    selected_value = st.selectbox(
        label,
        selectable_options,
        key=widget_key,
        help=field_help_text(field_name),
    )
    normalized_value = None if selected_value == "Select an option" else selected_value
    st.session_state.form_data[field_name] = normalized_value
    if normalized_value != current_value:
        mark_field_as_user_entered(field_name)


def render_number_input(field_name: str) -> None:
    label = FIELD_LABELS[field_name]
    widget_key = f"widget_{field_name}"
    limits = NUMERIC_FIELDS[field_name]
    min_value = int(limits["min"])
    max_value = int(limits["max"])
    current_value = st.session_state.form_data[field_name]
    if widget_key not in st.session_state:
        st.session_state[widget_key] = "" if current_value is None else str(current_value)

    selected_text = st.text_input(
        label,
        key=widget_key,
        help=f"{field_help_text(field_name)} Allowed range: {min_value} to {max_value}.",
        placeholder=f"Enter a value from {min_value} to {max_value}",
    )

    normalized_text = selected_text.strip()
    if normalized_text == "":
        selected_value = None
    else:
        try:
            parsed_value = int(normalized_text)
            if parsed_value < min_value or parsed_value > max_value:
                st.warning(f"{label} must be between {min_value} and {max_value}.")
                selected_value = current_value
            else:
                selected_value = parsed_value
        except ValueError:
            st.warning(f"{label} must be a whole number.")
            selected_value = current_value

    st.session_state.form_data[field_name] = selected_value
    if selected_value != current_value:
        mark_field_as_user_entered(field_name)


def status_message() -> None:
    if not st.session_state.status:
        return

    if st.session_state.status == "completed":
        st.success(st.session_state.message or "Prediction completed successfully.")
    elif st.session_state.status == "needs_user_input":
        st.warning(st.session_state.message or "More feature values are needed.")
    else:
        st.error(st.session_state.message or "The request failed.")


def render_status_pills() -> None:
    extracted_count = len(st.session_state.extracted_features.get("extracted_fields", []))
    missing_count = len(st.session_state.missing_fields)
    user_edited_count = sum(1 for source in st.session_state.field_sources.values() if source == "user")

    pill_col1, pill_col2, pill_col3 = st.columns(3)
    pill_col1.metric("Extracted by AI", extracted_count)
    pill_col2.metric("Still Missing", missing_count)
    pill_col3.metric("Edited by You", user_edited_count)


def render_extraction_summary() -> None:
    extracted_fields = st.session_state.extracted_features.get("extracted_fields", [])

    if extracted_fields:
        st.markdown("**AI found these fields:**")
        st.write(", ".join(extracted_fields))

    if st.session_state.missing_fields:
        st.markdown("**Please review these missing fields:**")
        st.write(", ".join(st.session_state.missing_fields))


st.set_page_config(page_title="House Price Predictor", page_icon="🏠", layout="wide")
init_state()

st.title("House Price Predictor")
st.caption("Describe the home in natural language, let the AI prefill what it can, then review the final form before generating a price and explanation.")

with st.sidebar:
    st.subheader("How It Works")
    st.write("1. Describe the property.")
    st.write("2. Let the AI extract likely feature values.")
    st.write("3. Review and correct the form.")
    st.write("4. Run the full chain to get a price and explanation.")
    st.divider()
    st.caption("The form options and numeric ranges come directly from your schema constraints.")

hero_col, helper_col = st.columns([2.2, 1])

with hero_col:
    st.session_state.description = st.text_area(
        "Describe the property",
        value=st.session_state.description,
        height=170,
        placeholder="Example: A high-end home in NridgHt built in 2006 and remodeled in 2008 with 2600 square feet of living space, 1300 sqft on the first floor, 2 full baths, garage for 2 cars, a premium kitchen, and an excellent basement.",
    )

with helper_col:
    st.markdown("**Tips for better extraction**")
    st.write("Mention the neighborhood, size, bathrooms, rooms, year built or remodeled, and any strong quality words for the kitchen, basement, or exterior.")

action_col1, action_col2 = st.columns(2)

with action_col1:
    if st.button("Extract Features", use_container_width=True, type="primary"):
        try:
            result = post_json(
                "/llm/query",
                {
                    "prompt": st.session_state.description,
                },
            )
            apply_query_result(result)
            st.rerun()
        except requests.HTTPError as error:
            st.error(f"Extraction failed: {error.response.text}")
        except Exception as error:
            st.error(f"Extraction failed: {error}")

with action_col2:
    if st.button("Reset", use_container_width=True):
        reset_state()
        st.rerun()

status_message()
render_status_pills()
render_extraction_summary()

st.divider()
st.subheader("Review the Feature Form")
st.caption("Fields marked as missing need your attention. You can also overwrite any AI-prefilled value.")

sync_widget_state_from_form_data()

review_col1, review_col2 = st.columns(2)

with review_col1:
    render_selectbox("Neighborhood", NEIGHBORHOOD_OPTIONS)
    render_selectbox("ExterQual", QUALITY_OPTIONS)
    render_selectbox("KitchenQual", QUALITY_OPTIONS)
    render_selectbox("BsmtQual", QUALITY_OPTIONS)
    render_number_input("OverallQual")
    render_number_input("GrLivArea")

with review_col2:
    render_number_input("GarageCars")
    render_number_input("FirstFlrSF")
    render_number_input("YearBuilt")
    render_number_input("FullBath")
    render_number_input("TotRmsAbvGrd")
    render_number_input("YearRemodAdd")

with st.expander("See Current Form Payload"):
    st.json(st.session_state.form_data)

if st.button("Run Full Prediction", use_container_width=True, type="primary"):
    try:
        result = post_json(
            "/llm/query",
            {
                "prompt": st.session_state.description,
                "completed_features": st.session_state.form_data,
            },
        )
        apply_query_result(result)
        st.rerun()
    except requests.HTTPError as error:
        st.error(f"Request failed: {error.response.text}")
    except Exception as error:
        st.error(f"Request failed: {error}")

status_message()

result_col1, result_col2 = st.columns([1, 1.2])

with result_col1:
    st.subheader("Estimated Price")
    if st.session_state.predicted_price is not None:
        st.metric("Predicted Sale Price", f"${st.session_state.predicted_price:,.2f}")
    else:
        st.info("Run the full prediction after reviewing the form.")

with result_col2:
    st.subheader("Interpretation")
    if st.session_state.interpretation:
        st.write(st.session_state.interpretation)
    else:
        st.info("The explanation will appear here after a successful full run.")
