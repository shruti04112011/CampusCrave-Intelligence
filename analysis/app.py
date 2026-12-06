import streamlit as st
import pandas as pd
import sqlite3
import json
from pathlib import Path


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="FeastIQ | CampusCrave",
    page_icon="🍔",
    layout="wide"
)


# =====================================================
# 2. DATABASE CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).parent
DATABASE_DIR = BASE_DIR / "database"

DATABASE_DIR.mkdir(exist_ok=True)

DATABASE_PATH = DATABASE_DIR / "campuscrave.db"


def get_connection():
    return sqlite3.connect(DATABASE_PATH)


def initialize_database():

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS campus_groups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            group_data TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def load_groups():

    connection = get_connection()

    cursor = connection.execute(
        "SELECT group_data FROM campus_groups ORDER BY id"
    )

    rows = cursor.fetchall()

    connection.close()

    groups = []

    for row in rows:

        try:
            group = json.loads(row[0])

            if "members" not in group:
                group["members"] = []

            if "preferences" not in group:
                group["preferences"] = {}

            if "cart" not in group:
                group["cart"] = []

            groups.append(group)

        except (json.JSONDecodeError, TypeError):
            continue

    return groups


def save_groups(groups):

    connection = get_connection()

    connection.execute("DELETE FROM campus_groups")

    connection.executemany(
        "INSERT INTO campus_groups (group_data) VALUES (?)",
        [
            (json.dumps(group),)
            for group in groups
        ]
    )

    connection.commit()
    connection.close()


initialize_database()


# =====================================================
# 3. SESSION STATE INITIALIZATION
# =====================================================

if "groups" not in st.session_state:

    st.session_state.groups = load_groups()


# =====================================================
# 4. MENU DATA
# =====================================================

menu = pd.DataFrame([

    {
        "Food": "Paneer Butter Masala",
        "Cuisine": "North Indian",
        "Price": 180,
        "Vegetarian": True,
        "Vegan": False,
        "Jain": False
    },

    {
        "Food": "Veg Biryani",
        "Cuisine": "North Indian",
        "Price": 150,
        "Vegetarian": True,
        "Vegan": True,
        "Jain": True
    },

    {
        "Food": "Hakka Noodles",
        "Cuisine": "Chinese",
        "Price": 160,
        "Vegetarian": True,
        "Vegan": True,
        "Jain": False
    },

    {
        "Food": "Margherita Pizza",
        "Cuisine": "Italian",
        "Price": 220,
        "Vegetarian": True,
        "Vegan": False,
        "Jain": False
    },

    {
        "Food": "Masala Dosa",
        "Cuisine": "South Indian",
        "Price": 100,
        "Vegetarian": True,
        "Vegan": True,
        "Jain": True
    },

    {
        "Food": "Veg Burger",
        "Cuisine": "Fast Food",
        "Price": 130,
        "Vegetarian": True,
        "Vegan": False,
        "Jain": False
    },

    {
        "Food": "Chicken Biryani",
        "Cuisine": "North Indian",
        "Price": 220,
        "Vegetarian": False,
        "Vegan": False,
        "Jain": False
    }

])


# =====================================================
# 5. CUSTOM DESIGN
# =====================================================

st.markdown("""
<style>

.stApp {
    background-color: #101827;
    color: white;
}

section[data-testid="stSidebar"] {
    background-color: #182438;
}

h1, h2, h3 {
    color: #ff914d;
}

.metric-box {
    background-color: #1d2b40;
    padding: 20px;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 6. SIDEBAR NAVIGATION
# =====================================================

st.sidebar.title("🍔 FeastIQ")

st.sidebar.caption("CampusCrave Intelligence")

st.sidebar.markdown("---")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Home",
        "Create Group",
        "Join Group",
        "My Preferences",
        "Smart Recommendations",
        "Order Summary",
        "Analytics Dashboard"
    ]
)

st.sidebar.markdown("---")

st.sidebar.caption(
    "Swiggy Food for Thought 2.0"
)


# =====================================================
# 7. HOME PAGE
# =====================================================

if page == "Home":

    st.title("🍔 CampusCrave Intelligence")

    st.subheader(
        "One campus. Multiple preferences. One intelligent experience."
    )

    st.write(
        "Discover smarter campus food ordering through "
        "collaboration, preference intelligence and analytics."
    )

    st.divider()

    total_groups = len(st.session_state.groups)

    total_members = sum(
        len(group["members"])
        for group in st.session_state.groups
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Groups Created", total_groups)

    col2.metric("Student Participants", total_members)

    col3.metric("Food Categories", menu["Cuisine"].nunique())

    st.divider()

    st.subheader("How CampusCrave Works")

    col1, col2, col3 = st.columns(3)

    col1.write("### 👥 Create")
    col1.write("Create a collaborative food group.")

    col2.write("### 🧠 Analyse")
    col2.write("Understand everyone's preferences.")

    col3.write("### 🛒 Order")
    col3.write("Build an affordable group basket.")

    st.info(
        "Start by creating a group and inviting your friends."
    )


# =====================================================
# 8. CREATE GROUP
# =====================================================

elif page == "Create Group":

    st.title("👥 Create a Group Order")

    with st.form("create_group_form"):

        group_name = st.text_input("Group Name")

        organiser = st.text_input("Your Name")

        group_size = st.number_input(
            "Expected Number of Participants",
            min_value=2,
            max_value=20,
            value=5
        )

        budget = st.number_input(
            "Total Group Budget (₹)",
            min_value=100,
            max_value=10000,
            value=1000,
            step=100
        )

        submitted = st.form_submit_button("Create Group")

        if submitted:

            if not group_name.strip() or not organiser.strip():

                st.error("Please enter both group name and your name.")

            elif any(
                group["name"].lower() == group_name.strip().lower()
                for group in st.session_state.groups
            ):

                st.error("A group with this name already exists.")

            else:

                group = {
                    "name": group_name.strip(),
                    "organiser": organiser.strip(),
                    "size": int(group_size),
                    "budget": int(budget),
                    "members": [organiser.strip()],
                    "preferences": {},
                    "cart": []
                }

                st.session_state.groups.append(group)

                save_groups(st.session_state.groups)

                st.success("Your group was created successfully!")

                st.json(group)


# =====================================================
# 9. JOIN GROUP
# =====================================================

elif page == "Join Group":

    st.title("🤝 Join an Existing Group")

    if not st.session_state.groups:

        st.info("No groups available. Create a group first.")

    else:

        group_names = [
            group["name"]
            for group in st.session_state.groups
        ]

        selected_group_name = st.selectbox(
            "Select Group",
            group_names
        )

        member_name = st.text_input("Enter Your Name")

        if st.button("Join Group"):

            group = next(
                group for group in st.session_state.groups
                if group["name"] == selected_group_name
            )

            if not member_name.strip():

                st.warning("Please enter your name.")

            elif member_name.strip() in group["members"]:

                st.warning("You have already joined this group.")

            elif len(group["members"]) >= group["size"]:

                st.error("This group has reached its expected capacity.")

            else:

                group["members"].append(member_name.strip())

                save_groups(st.session_state.groups)

                st.success("You have successfully joined the group!")


# =====================================================
# 10. MEMBER PREFERENCES
# =====================================================

elif page == "My Preferences":

    st.title("🥗 Member Food Preferences")

    if not st.session_state.groups:

        st.warning("Create a group first.")

    else:

        group_names = [
            group["name"]
            for group in st.session_state.groups
        ]

        selected_group_name = st.selectbox(
            "Select Group",
            group_names
        )

        group = next(
            group for group in st.session_state.groups
            if group["name"] == selected_group_name
        )

        member_name = st.selectbox(
            "Select Your Name",
            group["members"]
        )

        cuisine = st.selectbox(
            "Preferred Cuisine",
            [
                "North Indian",
                "South Indian",
                "Chinese",
                "Italian",
                "Fast Food"
            ]
        )

        budget = st.number_input(
            "Individual Budget (₹)",
            min_value=50,
            max_value=2000,
            value=200
        )

        dietary = st.selectbox(
            "Dietary Preference",
            [
                "No Preference",
                "Vegetarian",
                "Vegan",
                "Jain"
            ]
        )

        if st.button("Save Preferences"):

            group["preferences"][member_name] = {
                "cuisine": cuisine,
                "budget": int(budget),
                "dietary": dietary
            }

            save_groups(st.session_state.groups)

            st.success("Preferences saved successfully!")

            st.json(group["preferences"][member_name])


# =====================================================
# 11. SMART RECOMMENDATIONS
# =====================================================

elif page == "Smart Recommendations":

    st.title("🧠 Smart Group Recommendations")

    if not st.session_state.groups:

        st.warning("Create a group first.")

    else:

        group_names = [
            group["name"]
            for group in st.session_state.groups
        ]

        selected_group_name = st.selectbox(
            "Select Group",
            group_names
        )

        group = next(
            group for group in st.session_state.groups
            if group["name"] == selected_group_name
        )

        preferences = group["preferences"]

        st.metric(
            "Recorded Member Preferences",
            len(preferences)
        )

        if not preferences:

            st.info("Save member preferences to generate recommendations.")

        else:

            preference_df = pd.DataFrame([
                {
                    "Member": name,
                    "Cuisine": details["cuisine"],
                    "Budget": details["budget"],
                    "Dietary": details["dietary"]
                }
                for name, details in preferences.items()
            ])

            st.subheader("Group Preference Analysis")

            st.dataframe(
                preference_df,
                use_container_width=True,
                hide_index=True
            )

            st.write("### Cuisine Popularity")

            cuisine_counts = (
                preference_df["Cuisine"].value_counts()
            )

            st.bar_chart(cuisine_counts)

            recommendations = []

            for _, item in menu.iterrows():

                compatible = True
                cuisine_matches = 0

                for details in preferences.values():

                    dietary = details["dietary"]

                    if dietary == "Vegetarian" and not item["Vegetarian"]:
                        compatible = False

                    elif dietary == "Vegan" and not item["Vegan"]:
                        compatible = False

                    elif dietary == "Jain" and not item["Jain"]:
                        compatible = False

                    if item["Cuisine"] == details["cuisine"]:
                        cuisine_matches += 1

                group_cost = item["Price"] * group["size"]

                if compatible and group_cost <= group["budget"]:

                    match_score = (
                        cuisine_matches / len(preferences)
                    ) * 100

                    recommendations.append({
                        "Food": item["Food"],
                        "Cuisine": item["Cuisine"],
                        "Price Per Person": item["Price"],
                        "Estimated Group Cost": group_cost,
                        "Preference Match (%)": round(match_score, 1)
                    })

            st.subheader("⭐ Recommended Options")

            if recommendations:

                recommendation_df = pd.DataFrame(recommendations)

                recommendation_df = recommendation_df.sort_values(
                    "Preference Match (%)",
                    ascending=False
                )

                st.dataframe(
                    recommendation_df,
                    use_container_width=True,
                    hide_index=True
                )

                best = recommendation_df.iloc[0]

                st.success(
                    f"Top recommendation: {best['Food']} "
                    f"with a {best['Preference Match (%)']}% "
                    "cuisine preference match."
                )

            else:

                st.warning(
                    "No menu option satisfies all recorded dietary "
                    "preferences and the group budget."
                )

            st.caption(
                "Recommendations use illustrative menu data, "
                "not live Swiggy listings."
            )


# =====================================================
# 12. ORDER SUMMARY
# =====================================================

elif page == "Order Summary":

    st.title("🛒 Smart Group Basket")

    if not st.session_state.groups:

        st.warning("Create a group first.")

    else:

        group_names = [
            group["name"]
            for group in st.session_state.groups
        ]

        selected_group_name = st.selectbox(
            "Select Group",
            group_names
        )

        group = next(
            group for group in st.session_state.groups
            if group["name"] == selected_group_name
        )

        st.subheader("Add Food Items")

        food_options = menu["Food"].tolist()

        with st.form("basket_form"):

            selected_food = st.selectbox(
                "Food Item",
                food_options
            )

            quantity = st.number_input(
                "Quantity",
                min_value=1,
                max_value=20,
                value=1
            )

            add_item = st.form_submit_button("Add to Basket")

            if add_item:

                food_row = menu[
                    menu["Food"] == selected_food
                ].iloc[0]

                existing_item = next(
                    (
                        item for item in group["cart"]
                        if item["Food"] == selected_food
                    ),
                    None
                )

                if existing_item:

                    existing_item["Quantity"] += int(quantity)

                else:

                    group["cart"].append({
                        "Food": selected_food,
                        "Price": int(food_row["Price"]),
                        "Quantity": int(quantity)
                    })

                save_groups(st.session_state.groups)

                st.success("Food item added successfully!")

        st.divider()

        st.subheader("Basket Details")

        if group["cart"]:

            basket_df = pd.DataFrame(group["cart"])

            basket_df["Subtotal"] = (
                basket_df["Price"] * basket_df["Quantity"]
            )

            st.dataframe(
                basket_df,
                use_container_width=True,
                hide_index=True
            )

            total_cost = int(basket_df["Subtotal"].sum())

            budget = group["budget"]

            remaining = budget - total_cost

            member_count = max(len(group["members"]), 1)

            contribution = total_cost / member_count

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Basket", f"₹{total_cost}")

            col2.metric("Group Budget", f"₹{budget}")

            col3.metric("Per Person", f"₹{contribution:.2f}")

            utilisation = (total_cost / budget) * 100

            st.subheader("Budget Utilisation")

            st.progress(min(utilisation / 100, 1.0))

            st.write(f"Budget used: {utilisation:.1f}%")

            st.write(f"Remaining budget: ₹{remaining}")

            if remaining >= 0:

                st.success("Your basket is within budget!")

            else:

                st.error(
                    f"Your basket exceeds the budget by ₹{abs(remaining)}."
                )

            st.subheader("Individual Contributions")

            contribution_df = pd.DataFrame({
                "Member": group["members"],
                "Contribution": [
                    round(contribution, 2)
                    for _ in group["members"]
                ]
            })

            st.dataframe(
                contribution_df,
                use_container_width=True,
                hide_index=True
            )

            if st.button("Clear Basket"):

                group["cart"] = []

                save_groups(st.session_state.groups)

                st.rerun()

        else:

            st.info("Your basket is currently empty.")

        st.caption(
            "Prices are illustrative. Live checkout and payments "
            "are not connected."
        )


# =====================================================
# 13. ANALYTICS DASHBOARD
# =====================================================

elif page == "Analytics Dashboard":

    st.title("📊 Campus Food Intelligence Dashboard")

    groups = st.session_state.groups

    total_groups = len(groups)

    total_members = sum(
        len(group["members"])
        for group in groups
    )

    total_revenue = 0

    total_items = 0

    cuisine_data = []

    food_data = []

    group_data = []

    for group in groups:

        group_revenue = 0

        for details in group["preferences"].values():

            cuisine_data.append({
                "Cuisine": details["cuisine"]
            })

        for item in group["cart"]:

            subtotal = item["Price"] * item["Quantity"]

            group_revenue += subtotal

            total_revenue += subtotal

            total_items += item["Quantity"]

            food_data.append({
                "Food": item["Food"],
                "Quantity": item["Quantity"],
                "Revenue": subtotal
            })

        group_data.append({
            "Group": group["name"],
            "Members": len(group["members"]),
            "Basket Value": group_revenue,
            "Budget": group["budget"]
        })

    st.subheader("Business Performance")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Groups", total_groups)

    col2.metric("Participants", total_members)

    col3.metric("Basket Value", f"₹{total_revenue}")

    col4.metric("Items Ordered", total_items)

    st.divider()

    # GROUP ANALYTICS

    st.subheader("👥 Group Analytics")

    if group_data:

        group_df = pd.DataFrame(group_data)

        st.bar_chart(
            group_df.set_index("Group")[["Members"]]
        )

        st.write("Budget vs Basket Value")

        st.bar_chart(
            group_df.set_index("Group")[
                ["Budget", "Basket Value"]
            ]
        )

    else:

        st.info("Create groups to generate analytics.")

    st.divider()

    # CUISINE ANALYTICS

    st.subheader("🍕 Cuisine Analytics")

    if cuisine_data:

        cuisine_df = pd.DataFrame(cuisine_data)

        cuisine_counts = (
            cuisine_df["Cuisine"].value_counts()
        )

        st.bar_chart(cuisine_counts)

    else:

        st.info("Save student preferences to generate cuisine analytics.")

    st.divider()

    # BASKET ANALYTICS

    st.subheader("🛒 Basket Analytics")

    if food_data:

        food_df = pd.DataFrame(food_data)

        food_summary = (
            food_df.groupby("Food")
            .agg({
                "Quantity": "sum",
                "Revenue": "sum"
            })
            .reset_index()
        )

        st.write("Food Item Demand")

        st.bar_chart(
            food_summary.set_index("Food")["Quantity"]
        )

        st.write("Food Item Revenue")

        st.bar_chart(
            food_summary.set_index("Food")["Revenue"]
        )

        st.dataframe(
            food_summary,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("Add food items to generate basket analytics.")

    st.divider()

    # BUSINESS INSIGHTS

    st.subheader("💡 Business Insights")

    if total_groups > 0:

        average_group_size = total_members / total_groups

        average_basket = total_revenue / total_groups

        st.write(
            f"Average group size: {average_group_size:.1f} students"
        )

        st.write(
            f"Average basket value: ₹{average_basket:.2f}"
        )

        total_budget = sum(
            group["budget"] for group in groups
        )

        if total_budget > 0:

            utilisation = (
                total_revenue / total_budget
            ) * 100

            st.write(
                f"Overall budget utilisation: {utilisation:.1f}%"
            )

    else:

        st.info("More application activity is needed for insights.")

    st.caption(
        "All analytics are based on activity recorded in this prototype. "
        "They are not actual Swiggy platform data."
    )