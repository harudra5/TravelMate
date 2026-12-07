
import streamlit as st
import asyncio
import traceback
from langchain_groq import ChatGroq
from graph.workflow import travel_graph


# ==================================================
# PAGE CONFIG
# ==================================================

st.set_page_config(
    page_title="TravelMate",
    page_icon="✈️",
    layout="wide"
)


# ==================================================
# GROQ CHATBOT
# ==================================================

@st.cache_resource
def get_chat_model():
    return ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0.4
    )


# ==================================================
# SESSION STATE
# ==================================================

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []

if "travel_result" not in st.session_state:
    st.session_state.travel_result = None

if "chat_open" not in st.session_state:
    st.session_state.chat_open = False


# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>

/* ===== TRAVEL BACKGROUND ===== */

.stApp {
    background:
        linear-gradient(
            rgba(10, 25, 45, 0.65),
            rgba(10, 25, 45, 0.75)
        ),
        url("https://images.unsplash.com/photo-1470770841072-f978cf4d019e");

    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}

/* ===== MAIN PAGE ===== */

.block-container {
    max-width: 1400px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* ===== HERO BANNER ===== */

.hero {
    background:
        linear-gradient(
            90deg,
            rgba(0, 0, 0, 0.70),
            rgba(0, 0, 0, 0.40)
        ),
        url("https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1");

    background-size: cover;
    background-position: center;
    padding: 65px 45px;
    border-radius: 20px;
    margin-bottom: 30px;
    border: 1px solid rgba(255,255,255,0.4);
}

.hero h1 {
    color: #ffffff !important;
    font-size: 48px;
    font-weight: 900;
    text-shadow: 2px 3px 8px #000000;
}

.hero p {
    color: #ffffff !important;
    font-size: 19px;
    font-weight: 800;
    text-shadow: 1px 2px 6px #000000;
}

/* ===== ALL HEADINGS ===== */

h1, h2, h3, h4, h5, h6 {
    color: #ffffff !important;
    font-weight: 900 !important;
    text-shadow: 2px 2px 6px #000000;
}

/* ===== ALL GENERAL TEXT ===== */

.stApp p,
.stApp span,
.stApp label,
.stApp li,
.stApp small,
.stApp [data-testid="stMarkdownContainer"] {
    color: #ffffff !important;
}

/* ===== CONTENT CARDS ===== */

[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(0, 0, 0, 0.72) !important;
    border: 2px solid rgba(255,255,255,0.65) !important;
    border-radius: 16px;
    padding: 15px;
    box-shadow: 0 5px 18px rgba(0,0,0,0.35);
}

/* CARD TEXT */

[data-testid="stVerticalBlockBorderWrapper"] p,
[data-testid="stVerticalBlockBorderWrapper"] label,
[data-testid="stVerticalBlockBorderWrapper"] span {
    color: #ffffff !important;
    font-weight: 700 !important;
}

/* ===== CARD HEADINGS ===== */

.card-heading {
    color: #ffffff !important;
    font-size: 22px;
    font-weight: 900;
    margin-bottom: 15px;
    text-shadow: 2px 2px 6px #000000;
}

/* ===== INPUT BOXES ===== */

[data-testid="stTextInput"] [data-baseweb="input"],
[data-testid="stNumberInput"] [data-baseweb="input"],
[data-testid="stDateInput"] [data-baseweb="input"] {
    background-color: #000000 !important;
    border: 2px solid #ffffff !important;
    border-radius: 10px !important;
    box-shadow: none !important;
}

[data-testid="stTextInput"] [data-baseweb="input"]:hover,
[data-testid="stTextInput"] [data-baseweb="input"]:focus-within,
[data-testid="stNumberInput"] [data-baseweb="input"]:hover,
[data-testid="stNumberInput"] [data-baseweb="input"]:focus-within,
[data-testid="stDateInput"] [data-baseweb="input"]:hover,
[data-testid="stDateInput"] [data-baseweb="input"]:focus-within {
    background-color: #000000 !important;
    border: 2px solid #ffffff !important;
    box-shadow: none !important;
}

/* INPUT TEXT */

[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input {
    background-color: #000000 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #ffffff !important;
    border: none !important;
    box-shadow: none !important;
    font-weight: 700 !important;
    color-scheme: dark !important;
}

/* ===== DATE TEXT ORANGE ===== */

[data-testid="stDateInput"] input {
    color: #f97316 !important;
    -webkit-text-fill-color: #f97316 !important;
    caret-color: #f97316 !important;
    font-weight: 800 !important;
}

/* DATE FOCUS */

[data-testid="stDateInput"] input:focus {
    color: #f97316 !important;
    -webkit-text-fill-color: #f97316 !important;
    outline: none !important;
    box-shadow: none !important;
}

[data-testid="stTextInput"] input:focus,
[data-testid="stNumberInput"] input:focus {
    background-color: #000000 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    outline: none !important;
    box-shadow: none !important;
}

/* INNER INPUT BACKGROUNDS */

[data-testid="stTextInput"] [data-baseweb="input"] div,
[data-testid="stNumberInput"] [data-baseweb="input"] div,
[data-testid="stDateInput"] [data-baseweb="input"] div {
    background-color: #000000 !important;
}

/* NUMBER INPUT BUTTONS */

[data-testid="stNumberInput"] button {
    background-color: #000000 !important;
    color: #ffffff !important;
    border: none !important;
}

[data-testid="stNumberInput"] button svg {
    color: #ffffff !important;
    fill: #ffffff !important;
}

/* DATE BUTTON */

[data-testid="stDateInput"] button {
    background-color: #000000 !important;
    color: #f97316 !important;
    border: none !important;
}

[data-testid="stDateInput"] button svg {
    color: #f97316 !important;
    fill: #f97316 !important;
}

/* PLACEHOLDERS */

[data-testid="stTextInput"] input::placeholder,
[data-testid="stNumberInput"] input::placeholder,
[data-testid="stDateInput"] input::placeholder {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    opacity: 0.8 !important;
}

/* BROWSER AUTOFILL */

[data-testid="stTextInput"] input:-webkit-autofill,
[data-testid="stNumberInput"] input:-webkit-autofill,
[data-testid="stDateInput"] input:-webkit-autofill {
    -webkit-box-shadow: 0 0 0 1000px #000000 inset !important;
    -webkit-text-fill-color: #ffffff !important;
}

/* DATE AUTOFILL ORANGE */

[data-testid="stDateInput"] input:-webkit-autofill {
    -webkit-text-fill-color: #f97316 !important;
}

/* CALENDAR POPUP */

[data-baseweb="calendar"] {
    background-color: #000000 !important;
}

[data-baseweb="calendar"] * {
    color: #ffffff !important;
}

[data-baseweb="calendar"] button {
    background-color: #000000 !important;
    color: #ffffff !important;
}

/* SELECT BOX */

.stSelectbox div,
.stSelectbox span {
    color: #ffffff !important;
}

/* ===== MAIN BUTTONS - BLACK & WHITE ===== */

.stButton button {
    width: 100%;
    background: #000000 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border: 2px solid #ffffff !important;
    border-radius: 10px;
    padding: 13px;
    font-size: 18px;
    font-weight: 900;
}

.stButton button:hover {
    background: #222222 !important;
    color: #ffffff !important;
    border: 2px solid #ffffff !important;
}

/* ===== FLOATING CHAT ICON ===== */

.st-key-chat_launcher {
    position: fixed !important;
    right: 28px !important;
    bottom: 25px !important;
    width: 65px !important;
    z-index: 999999 !important;
}

.st-key-chat_launcher button {
    width: 60px !important;
    height: 60px !important;
    min-height: 60px !important;
    padding: 0 !important;
    border-radius: 50% !important;
    background: #000000 !important;
    color: #ffffff !important;
    border: 2px solid #ffffff !important;
    font-size: 27px !important;
    box-shadow: 0 4px 18px rgba(0,0,0,0.65) !important;
}

.st-key-chat_launcher button:hover {
    background: #222222 !important;
    transform: scale(1.05);
}

/* ===== FLOATING CHAT POPUP ===== */

.st-key-chat_popup {
    position: fixed !important;
    right: 28px !important;
    bottom: 100px !important;
    width: 380px !important;
    max-width: calc(100vw - 30px) !important;
    z-index: 999998 !important;
    background: #000000 !important;
    border: 2px solid #ffffff !important;
    border-radius: 16px !important;
    padding: 15px !important;
    box-shadow: 0 8px 30px rgba(0,0,0,0.75) !important;
}

/* POPUP TEXT */

.st-key-chat_popup p,
.st-key-chat_popup span,
.st-key-chat_popup label {
    color: #ffffff !important;
}

/* CHAT HEADER */

.chat-header {
    color: #ffffff !important;
    font-size: 21px;
    font-weight: 900;
    text-shadow: 2px 2px 5px #000000;
    padding-top: 5px;
}

/* CHAT MESSAGES */

[data-testid="stChatMessage"] {
    background: #000000 !important;
    border: 1px solid rgba(255,255,255,0.65) !important;
    border-radius: 12px !important;
    padding: 10px !important;
}

[data-testid="stChatMessage"] * {
    color: #ffffff !important;
}

/* CHAT INPUT */

.st-key-chat_popup [data-baseweb="input"] {
    background: #000000 !important;
    border: 2px solid #ffffff !important;
    border-radius: 10px !important;
}

.st-key-chat_popup input {
    background: #000000 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}

/* CHAT FORM BUTTON */

.st-key-chat_popup [data-testid="stFormSubmitButton"] button {
    background: #000000 !important;
    color: #ffffff !important;
    border: 2px solid #ffffff !important;
    border-radius: 10px !important;
    font-weight: 800 !important;
}

/* CHAT POPUP BUTTONS */

.st-key-chat_popup .stButton button {
    background: #000000 !important;
    color: #ffffff !important;
    border: 2px solid #ffffff !important;
}

/* ===== COST METRIC CARDS ===== */

[data-testid="stMetric"] {
    background: rgba(0,0,0,0.75) !important;
    padding: 22px;
    border-radius: 15px;
    border: 2px solid #ffffff;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"],
[data-testid="stMetricDelta"] {
    color: #ffffff !important;
}

/* ===== ITINERARY ===== */

.itinerary {
    background: rgba(0,0,0,0.75) !important;
    color: #ffffff !important;
    padding: 25px;
    border-radius: 15px;
    line-height: 1.8;
}

.itinerary p,
.itinerary li,
.itinerary strong,
.itinerary h1,
.itinerary h2,
.itinerary h3 {
    color: #ffffff !important;
}

/* ===== ALERTS ===== */

[data-testid="stAlert"],
[data-testid="stAlert"] > div {
    background-color: #000000 !important;
    border: 1px solid #ffffff !important;
    border-radius: 10px !important;
}

[data-testid="stAlert"] * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    font-weight: 800 !important;
}

/* ===== MOBILE ===== */

@media (max-width: 768px) {

    .hero {
        padding: 35px 20px;
    }

    .hero h1 {
        font-size: 32px;
    }

    .hero p {
        font-size: 16px;
    }

    .st-key-chat_launcher {
        right: 15px !important;
        bottom: 15px !important;
    }

    .st-key-chat_popup {
        right: 15px !important;
        bottom: 85px !important;
        width: calc(100vw - 30px) !important;
    }

}

</style>
""", unsafe_allow_html=True)


# ==================================================
# HERO SECTION
# ==================================================

st.markdown("""
<div class="hero">
    <h1>✈️ TravelMate</h1>
    <p>Your AI-Powered Travel Planner</p>
    <p>Discover places. Explore experiences. Plan smarter.</p>
</div>
""", unsafe_allow_html=True)


# ==================================================
# TRAVEL PLANNER
# ==================================================

with st.container(border=True):

    st.markdown(
        '<div class="card-heading">🌍 Plan Your Next Adventure</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:

        destination = st.text_input(
            "Destination",
            placeholder="e.g. Goa, Manali, Switzerland",
            key="destination_input"
        )

        budget = st.number_input(
            "Your Budget (₹)",
            min_value=1000,
            value=50000,
            step=1000,
            key="budget_input"
        )

        origin_airport = st.text_input(
            "Origin Airport Code",
            value="HYD",
            key="origin_input"
        )

    with col2:

        days = st.number_input(
            "Trip Duration (Days)",
            min_value=1,
            max_value=30,
            value=5,
            key="days_input"
        )

        departure_date = st.date_input(
            "Departure Date",
            key="departure_input"
        )

    generate = st.button(
        "✈️ Generate My Travel Plan",
        use_container_width=True,
        key="generate_travel"
    )


# ==================================================
# FLOATING CHAT ICON
# ==================================================

if st.button("💬", key="chat_launcher"):

    st.session_state.chat_open = not st.session_state.chat_open


# ==================================================
# FLOATING CHAT POPUP
# ==================================================

if st.session_state.chat_open:

    with st.container(key="chat_popup"):

        # ===== CHAT HEADER =====

        header_col, close_col = st.columns([5, 1])

        with header_col:

            st.markdown(
                '<div class="chat-header">💬 Travel Assistant</div>',
                unsafe_allow_html=True
            )

        with close_col:

            if st.button("✕", key="close_chat"):
                st.session_state.chat_open = False
                st.rerun()

        st.caption(
            "Ask me about destinations, hotels, food, "
            "activities and travel tips."
        )

        # ===== SCROLLABLE CHAT HISTORY =====

        with st.container(height=300, border=True):

            if not st.session_state.chat_messages:

                st.markdown(
                    "👋 Hello! I'm your TravelMate assistant. "
                    "How can I help you plan your trip?"
                )

            for message in st.session_state.chat_messages:

                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

        # ===== CHAT INPUT =====

        with st.form("travel_assistant_form", clear_on_submit=True):

            chat_message = st.text_input(
                "Ask your travel question",
                placeholder="e.g. Best places to visit in Goa?"
            )

            send_chat = st.form_submit_button(
                "Send",
                use_container_width=True
            )

        # ===== PROCESS CHATBOT QUERY =====

        if send_chat and chat_message.strip():

            st.session_state.chat_messages.append({
                "role": "user",
                "content": chat_message
            })

            try:

                current_trip = {
                    "destination": destination,
                    "days": days,
                    "budget": budget,
                    "origin_airport": origin_airport,
                    "departure_date": str(departure_date)
                }

                prompt = f"""
You are TravelMate, a friendly and knowledgeable AI Travel Assistant.

Your job is to answer general travel-related questions.

You can help with:
- Destination suggestions
- Places to visit
- Tourist attractions
- Best time to travel
- Travel budgets and expense estimates
- Hotels and accommodation advice
- Local food and restaurants
- Activities and sightseeing
- Packing lists
- Transportation advice
- Travel safety
- Visa and travel document guidance
- Travel itineraries and trip duration suggestions

CURRENT TRIP PLANNER DETAILS:
{current_trip}

USER QUESTION:
{chat_message}

Instructions:

1. Answer naturally and conversationally.
2. Give clear and practical travel suggestions.
3. Use headings and bullet points when useful.
4. Keep answers concise but helpful.
5. Use the current trip details when relevant.
6. If the user asks about a different destination, answer about that destination.
7. Never pretend to have checked live hotel availability, flight prices or weather.
8. For visa and entry rules, mention that requirements should be verified
   through official government sources before travel.
9. Do not modify the travel planner fields.
10. You are a travel assistant, not a flight-booking system.
"""

                with st.spinner("TravelMate is thinking..."):

                    chat_model = get_chat_model()

                    response = chat_model.invoke(prompt)

                    answer = response.content

                    if isinstance(answer, list):

                        answer = "".join(
                            item.get("text", "")
                            if isinstance(item, dict)
                            else str(item)
                            for item in answer
                        )

                st.session_state.chat_messages.append({
                    "role": "assistant",
                    "content": str(answer)
                })

            except Exception as e:

                st.session_state.chat_messages.append({
                    "role": "assistant",
                    "content": f"Sorry, I couldn't answer that right now. Error: {e}"
                })

            st.rerun()

        # ===== CLEAR CONVERSATION =====

        if st.session_state.chat_messages:

            if st.button(
                "🗑️ Clear Chat",
                use_container_width=True,
                key="clear_chat"
            ):

                st.session_state.chat_messages = []
                st.rerun()


# ==================================================
# GENERATE TRAVEL PLAN
# ==================================================

if generate:

    if not destination.strip():

        st.warning("Please enter a destination.")

    else:

        initial_state = {
            "destination": destination,
            "budget": budget,
            "days": days,
            "origin_airport": origin_airport,
            "departure_date": str(departure_date),
            "alternative_attempts": 0
        }

        with st.spinner(
            "✈️ TravelMate is planning your adventure..."
        ):

            try:

                result = asyncio.run(
                    travel_graph.ainvoke(initial_state)
                )

                st.session_state.travel_result = result

            except Exception as e:

                st.error(f"Something went wrong: {e}")
                st.code(traceback.format_exc())


# ==================================================
# TRAVEL RESULTS - FULL WIDTH
# ==================================================

result = st.session_state.travel_result

if result:

    st.markdown("---")

    st.success("Your travel plan has been generated!")

    # ================= COST SUMMARY =================

    st.markdown("## 💰 Your Travel Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "✈️ Flight Cost",
        f"₹{result['flight_cost']:,.2f}"
    )

    col2.metric(
        "🏨 Hotel Cost",
        f"₹{result['hotel_cost']:,.2f}"
    )

    col3.metric(
        "💰 Total Cost",
        f"₹{result['total_cost']:,.2f}"
    )

    # ================= WEATHER & HOTEL =================

    st.markdown("## 🌤️ Travel Information")

    col1, col2 = st.columns(2)

    with col1:

        with st.container(border=True):

            st.markdown(
                '<div class="card-heading">🌤️ Weather Information</div>',
                unsafe_allow_html=True
            )

            st.write(result["weather_info"])

    with col2:

        with st.container(border=True):

            st.markdown(
                '<div class="card-heading">🏨 Hotel Information</div>',
                unsafe_allow_html=True
            )

            st.write(result["hotel_info"])

    # ================= BUDGET STATUS =================

    with st.container(border=True):

        st.markdown(
            '<div class="card-heading">📊 Budget Status</div>',
            unsafe_allow_html=True
        )

        if result["budget_status"] == "within_budget":

            st.success("✅ Your trip is within budget!")

        else:

            st.warning("⚠️ Your trip is over budget.")

        st.write(
            f"Your Budget: ₹{st.session_state.budget_input:,.2f}"
        )

        st.write(
            f"Estimated Total: ₹{result['total_cost']:,.2f}"
        )

    # ================= ITINERARY =================

    st.markdown("## 🗺️ Your AI-Generated Itinerary")

    with st.container(border=True):

        st.markdown(
            '<div class="card-heading">✈️ Your Personalized Travel Experience</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="itinerary">',
            unsafe_allow_html=True
        )

        st.markdown(result["itinerary"])

        st.markdown("</div>", unsafe_allow_html=True)

    st.balloons()


# ==================================================
# START NEW TRIP
# ==================================================

st.markdown("---")

if st.button(
    "🔄 Start a New Trip",
    use_container_width=True,
    key="new_trip"
):

    st.session_state.travel_result = None
    st.session_state.chat_messages = []
    st.session_state.chat_open = False

    st.rerun()
