# streamlit_simulation_app.py
import streamlit as st
import random
import json
import openai
import os
from datetime import datetime

# --- OpenAI API Key ---
openai.api_key = st.secrets.get("OPENAI_API_KEY")  # Make sure to set this in your .streamlit/secrets.toml

# --- File-based Group Data Store ---
GROUP_DATA_DIR = "group_data"
os.makedirs(GROUP_DATA_DIR, exist_ok=True)
ADMIN_DATA_PATH = os.path.join(GROUP_DATA_DIR, "admin_groups.json")

# --- Group Admin Logic ---
def load_admin_data():
    if os.path.exists(ADMIN_DATA_PATH):
        with open(ADMIN_DATA_PATH, "r") as f:
            return json.load(f)
    else:
        return {}

def save_admin_data(data):
    with open(ADMIN_DATA_PATH, "w") as f:
        json.dump(data, f, indent=2)

# --- File Handling for Group Simulation ---
def get_group_file_path(group_number):
    return os.path.join(GROUP_DATA_DIR, f"group_{group_number}.json")

def load_group_data(group_number):
    file_path = get_group_file_path(group_number)
    if os.path.exists(file_path):
        with open(file_path, "r") as f:
            return json.load(f)
    else:
        return {
            "scenario": generate_random_scenario(),
            "knowledge_base": {},
        }

def save_group_data(group_number, data):
    with open(get_group_file_path(group_number), "w") as f:
        json.dump(data, f, indent=2)

# --- Data Ranges and Options ---
startup_themes = [
    "Upcycled Textiles",
    "Vertical Farming for Urban Environments",
    "Recyclable Modular Electronics",
    "Biodegradable Packaging",
    "AI Tools for Circular Inventory Management",
    "Algae-Based Biomaterials",
    "Reused Construction Waste Aggregates",
]

shocks = [
    "You received a PR boost due to a city partnership with an early adopter municipality.",
    "Your manufacturing partner abruptly raised costs by 20%.",
    "A competitor entered the market with a lower-priced version of your product.",
    "Your product was featured in a major industry blog, increasing visibility.",
    "You face a 3-month regulatory delay in launching.",
    "A materials supplier offered a volume discount deal.",
]

financial_ranges = {
    "starting_capital": (1_500_000, 3_000_000),
    "capex": (800_000, 2_000_000),
    "opex": (300_000, 600_000),
    "revenue": (900_000, 1_500_000),
    "carbon_tax": (50, 90),
    "interest_rate": (3.5, 6.0),
    "inflation": (1.5, 3.5),
}

# --- Generate Scenario Function ---
def generate_random_scenario():
    return {
        "Startup Theme": random.choice(startup_themes),
        "Shock Events": random.sample(shocks, 2),
        "Financials": {
            "Starting Capital": f"${random.randint(*financial_ranges['starting_capital'])/1_000_000:.1f}M",
            "CAPEX": f"${random.randint(*financial_ranges['capex'])/1_000_000:.1f}M",
            "OPEX (Annual)": f"${random.randint(*financial_ranges['opex'])/1_000:.0f}k",
            "Year 1 Revenue (Projected)": f"${random.randint(*financial_ranges['revenue'])/1_000_000:.1f}M",
        },
        "Market Conditions": {
            "Carbon Tax": f"${random.randint(*financial_ranges['carbon_tax'])} per tonne",
            "Interest Rate": f"{random.uniform(*financial_ranges['interest_rate']):.1f}%",
            "Inflation": f"{random.uniform(*financial_ranges['inflation']):.1f}%",
        }
    }

# --- Session State Setup ---
if "chat_log" not in st.session_state:
    st.session_state.chat_log = []

# --- Admin Page Navigation ---
page = st.sidebar.selectbox("Select Page", ["Mentor Chat", "Admin View"])

if page == "Admin View":
    st.title("🛠 Admin Dashboard")
    st.markdown("Manage group access, customize scenarios, and edit templates.")

    admin_data = load_admin_data()

    st.subheader("Group Assignments")
    new_group = st.text_input("Create New Group # (1–28)")
    new_password = st.text_input("Set Group Password")
    if st.button("Add/Update Group") and new_group and new_password:
        admin_data[new_group] = new_password
        save_admin_data(admin_data)
        st.success(f"Group {new_group} saved.")
    st.write("Current Groups:", admin_data)

    st.subheader("Scenario Customization")
    custom_theme = st.text_input("Add a new startup theme")
    if st.button("Add Theme") and custom_theme:
        startup_themes.append(custom_theme)
        st.success("Startup theme added.")

    custom_shock = st.text_input("Add a new shock event")
    if st.button("Add Shock") and custom_shock:
        shocks.append(custom_shock)
        st.success("Shock added.")

    st.markdown("**Current Themes:**")
    st.write(startup_themes)
    st.markdown("**Current Shocks:**")
    st.write(shocks)
    st.stop()

# --- UI Setup ---
st.title("Startup Simulation Mentor")
st.markdown("This tool allows each student to chat with a simulation mentor and contribute to a shared scenario.")

# Student Login
with st.sidebar:
    group_number = st.text_input("Group Number (1–28)")
    group_password = st.text_input("Group Password", type="password")
    student_name = st.text_input("Your Full Name")

    admin_data = load_admin_data()
    if group_number and student_name:
        if group_number in admin_data and group_password == admin_data[group_number]:
            st.success(f"Logged in as {student_name}, Group {group_number}")
        else:
            st.warning("Incorrect group number or password")
            st.stop()
    else:
        st.info("Please enter login fields to begin.")
        st.stop()

# --- Main Application ---
# Load group-level data
group_data = load_group_data(group_number)
scenario = group_data["scenario"]
knowledge_base = group_data.get("knowledge_base", {})

# Display Shared Scenario
st.subheader("Your Group's Startup Scenario")
st.json(scenario, expanded=False)

# Display Extracted Facts
st.subheader("Known Facts and Mentor Discoveries")
if knowledge_base:
    st.json(knowledge_base)
else:
    st.info("No known facts have been unlocked yet.")

# Chat Interface
st.subheader("Chat with the Simulation Mentor")

for entry in st.session_state.chat_log:
    with st.chat_message(entry['role']):
        st.markdown(entry['message'])

user_input = st.chat_input("Type your message to the mentor...")
if user_input:
    st.session_state.chat_log.append({"role": "user", "message": user_input})

    # Prepare context
    context = f"""
You are a simulation mentor for a startup class. Below is your group's scenario and any facts previously uncovered. 
Your job is to respond clearly and consistently. If a user asks a question that has already been answered, repeat the same answer.
If you generate a new fact or value (e.g., market size, CAGR), clearly label it and assume it will be saved.

SCENARIO:
{json.dumps(scenario, indent=2)}

KNOWN FACTS:
{json.dumps(knowledge_base, indent=2)}
"""

    messages = [{"role": "system", "content": context}]
    for entry in st.session_state.chat_log:
        messages.append({"role": entry['role'], "content": entry['message']})

    # Call OpenAI API
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=messages
        )
        mentor_reply = response.choices[0].message.content
    except Exception as e:
        mentor_reply = f"Error generating response: {e}"

    st.session_state.chat_log.append({"role": "assistant", "message": mentor_reply})

    # Basic extraction: store lines with colons as facts
    for line in mentor_reply.split("\n"):
        if ":" in line:
            key, value = line.split(":", 1)
            knowledge_base[key.strip()] = value.strip()

    group_data["knowledge_base"] = knowledge_base
    save_group_data(group_number, group_data)
    st.experimental_rerun()
