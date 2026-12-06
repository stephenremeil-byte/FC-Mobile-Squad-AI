
import streamlit as st
import pandas as pd
import numpy as np

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="FC Mobile Squad AI",
    page_icon="⚽",
    layout="wide"
)

st.title("⚽ FC MOBILE SQUAD AI")
st.subheader("Intelligent Football Team Analysis")

# ==========================================
# DATABASE LOADING
# ==========================================

@st.cache_data
def load_players():
    return pd.read_csv("data/players.csv")


@st.cache_data
def load_all_players():
    return pd.read_csv("data/all_players.csv")


try:
    players = load_players()
    all_players = load_all_players()

except Exception as error:
    st.error(f"Database loading error: {error}")
    st.stop()


# ==========================================
# DATABASE VALIDATION
# ==========================================

required_columns = [
    "name", "position", "ovr", "pace",
    "shooting", "passing", "dribbling",
    "defending", "physical"
]

for database_name, database in [
    ("players.csv", players),
    ("all_players.csv", all_players)
]:
    missing = [
        column for column in required_columns
        if column not in database.columns
    ]

    if missing:
        st.error(
            f"{database_name} is missing columns: {missing}"
        )
        st.stop()

    for column in required_columns[2:]:
        database[column] = pd.to_numeric(
            database[column],
            errors="coerce"
        )

    database.dropna(
        subset=required_columns,
        inplace=True
    )


if players.empty:
    st.error("Your squad database is empty.")
    st.stop()


# ==========================================
# AI PLAYER SCORE
# ==========================================

def calculate_ai_score(player):

    position = player["position"]

    if position == "ST":
        weights = [0.20, 0.30, 0.10, 0.20, 0.05, 0.15]

    elif position in ["LW", "RW"]:
        weights = [0.25, 0.15, 0.15, 0.25, 0.05, 0.15]

    elif position in ["CM", "CAM"]:
        weights = [0.10, 0.15, 0.30, 0.20, 0.10, 0.15]

    elif position == "CDM":
        weights = [0.10, 0.05, 0.25, 0.10, 0.30, 0.20]

    elif position == "CB":
        weights = [0.05, 0.05, 0.10, 0.10, 0.35, 0.35]

    elif position in ["LB", "RB"]:
        weights = [0.20, 0.05, 0.15, 0.15, 0.25, 0.20]

    elif position == "GK":
        weights = [0.10, 0.00, 0.15, 0.05, 0.35, 0.35]

    else:
        weights = [0.15, 0.15, 0.15, 0.15, 0.20, 0.20]

    attributes = [
        player["pace"],
        player["shooting"],
        player["passing"],
        player["dribbling"],
        player["defending"],
        player["physical"]
    ]

    return round(np.dot(attributes, weights), 2)


players["AI Score"] = players.apply(
    calculate_ai_score,
    axis=1
)

all_players["AI Score"] = all_players.apply(
    calculate_ai_score,
    axis=1
)


# ==========================================
# MASTER PLAYER DATABASE
# ==========================================

st.header("🌍 ALL FC MOBILE PLAYER CARDS")

st.metric(
    "Total Cards in Database",
    len(all_players)
)

# ==========================================
# PLAYER SEARCH AND FILTER
# ==========================================

st.subheader("🔎 SEARCH PLAYER CARDS")

search_name = st.text_input(
    "Enter player name",
    placeholder="Example: Mbappe"
)

if "card_type" in all_players.columns:

    card_types = (
        all_players["card_type"]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    card_types = ["All"] + sorted(card_types)

else:
    card_types = ["All"]

selected_type = st.selectbox(
    "Filter by Card Type",
    card_types
)

search_results = all_players.copy()

if search_name:
    search_results = search_results[
        search_results["name"].str.contains(
            search_name,
            case=False,
            na=False
        )
    ]

if selected_type != "All" and "card_type" in search_results.columns:
    search_results = search_results[
        search_results["card_type"] == selected_type
    ]

st.write(
    f"Matching cards: {len(search_results)}"
)

st.dataframe(
    search_results,
    use_container_width=True,
    hide_index=True
)


# ==========================================
# COMPLETE PLAYER CARD RANKINGS
# ==========================================

st.header("🏆 ALL-CARD AI RANKINGS")

all_rankings = all_players.sort_values(
    by="AI Score",
    ascending=False
)

st.dataframe(
    all_rankings[
        ["name", "position", "ovr", "AI Score"]
    ],
    use_container_width=True,
    hide_index=True
)


# ==========================================
# PERSONAL SQUAD DATABASE
# ==========================================

st.header("📊 YOUR SQUAD DATABASE")

st.dataframe(
    players,
    use_container_width=True,
    hide_index=True
)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Squad Players", len(players))

with col2:
    st.metric(
        "Average OVR",
        round(players["ovr"].mean(), 2)
    )

with col3:
    st.metric(
        "Highest OVR",
        players["ovr"].max()
    )


# ==========================================
# SQUAD AI RANKINGS
# ==========================================

st.header("🥇 YOUR SQUAD AI RANKINGS")

rankings = players.sort_values(
    by="AI Score",
    ascending=False
)

st.dataframe(
    rankings[
        ["name", "position", "ovr", "AI Score"]
    ],
    use_container_width=True,
    hide_index=True
)

best_player = rankings.iloc[0]

st.success(
    f"Your highest AI-scored player is "
    f"{best_player['name']} ({best_player['position']})."
)


# ==========================================
# BEST XI GENERATOR
# ==========================================

st.header("🏆 BEST XI GENERATOR")

formation = st.selectbox(
    "Choose Formation",
    ["4-3-3", "4-2-3-1", "4-4-2"]
)

positions = {
    "4-3-3": [
        "GK", "CB", "CB", "LB", "RB",
        "CM", "CM", "CM", "LW", "ST", "RW"
    ],

    "4-2-3-1": [
        "GK", "CB", "CB", "LB", "RB",
        "CDM", "CDM", "CAM", "LW", "RW", "ST"
    ],

    "4-4-2": [
        "GK", "CB", "CB", "LB", "RB",
        "CM", "CM", "CM", "CM", "ST", "ST"
    ]
}

if st.button("⚽ GENERATE BEST XI"):

    selected_players = []
    available = players.copy()

    for position in positions[formation]:

        candidates = available[
            available["position"] == position
        ]

        # CM can also use CDM players
        if position == "CM":
            candidates = available[
                available["position"].isin(["CM", "CDM"])
            ]

        if not candidates.empty:

            best = candidates.sort_values(
                "AI Score",
                ascending=False
            ).iloc[0]

            selected_players.append(best)

            available = available.drop(
                index=best.name
            )

    if len(selected_players) == 11:

        best_xi = pd.DataFrame(selected_players)

        st.success("Best XI Generated Successfully!")

        st.dataframe(
            best_xi[
                ["name", "position", "ovr", "AI Score"]
            ],
            use_container_width=True,
            hide_index=True
        )

        st.metric(
            "Team Average OVR",
            round(best_xi["ovr"].mean(), 2)
        )

        # ==================================
        # DYNAMIC FOOTBALL PITCH
        # ==================================

        st.subheader(f"🏟️ FORMATION: {formation}")

        if formation == "4-3-3":
            pitch_rows = [
                [8, 9, 10],
                [5, 6, 7],
                [3, 1, 2, 4],
                [0]
            ]

        elif formation == "4-2-3-1":
            pitch_rows = [
                [10],
                [8, 7, 9],
                [5, 6],
                [3, 1, 2, 4],
                [0]
            ]

        else:
            pitch_rows = [
                [9, 10],
                [5, 6, 7, 8],
                [3, 1, 2, 4],
                [0]
            ]

        for row in pitch_rows:

            columns = st.columns(len(row))

            for column, index in zip(columns, row):

                player = best_xi.iloc[index]

                with column:
                    st.markdown(
                        f"""
                        <div style="
                            background-color: #14532d;
                            color: white;
                            padding: 12px;
                            border-radius: 10px;
                            text-align: center;
                            margin: 5px;
                            border: 1px solid #4ade80;
                        ">
                            <b>{player['name']}</b><br>
                            {player['position']}<br>
                            OVR: {player['ovr']}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

    else:

        st.warning(
            f"Only {len(selected_players)} suitable players found. "
            "Add more players to your squad database."
        )


# ==========================================
# SQUAD STRENGTH ANALYZER
# ==========================================

st.header("🧠 SQUAD STRENGTH ANALYZER")

attackers = players[
    players["position"].isin(["ST", "LW", "RW"])
]

midfielders = players[
    players["position"].isin(["CM", "CAM", "CDM"])
]

defenders = players[
    players["position"].isin(["CB", "LB", "RB"])
]

goalkeepers = players[
    players["position"] == "GK"
]


def safe_average(series):

    if series.empty:
        return 0

    return round(series.mean(), 2)


attack_strength = safe_average(
    attackers["AI Score"]
)

midfield_strength = safe_average(
    midfielders["AI Score"]
)

defence_strength = safe_average(
    defenders["AI Score"]
)

goalkeeper_strength = safe_average(
    goalkeepers["ovr"]
)

overall_strength = safe_average(
    players["AI Score"]
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Attack", attack_strength)
col2.metric("Midfield", midfield_strength)
col3.metric("Defence", defence_strength)
col4.metric("Goalkeeper", goalkeeper_strength)

st.metric(
    "Overall Squad Strength",
    overall_strength
)

strengths = {
    "Attack": attack_strength,
    "Midfield": midfield_strength,
    "Defence": defence_strength
}

if any(value > 0 for value in strengths.values()):

    weakest = min(
        strengths,
        key=strengths.get
    )

    if strengths[weakest] < 85:
        st.warning(
            f"Your {weakest} needs improvement!"
        )

    else:
        st.success(
            "Your squad has strong attacking, "
            "midfield and defensive ratings!"
        )


# ==========================================
# AI WEAKNESS DETECTOR
# ==========================================

st.header("🔍 AI WEAKNESS DETECTOR")

if not players.empty:

    position_analysis = players.groupby("position").agg(
        Average_OVR=("ovr", "mean"),
        Player_Count=("name", "count")
    ).reset_index()

    position_analysis["Average_OVR"] = (
        position_analysis["Average_OVR"].round(2)
    )

    position_analysis = position_analysis.sort_values(
        by="Average_OVR"
    )

    st.subheader("Position Analysis")

    st.dataframe(
        position_analysis,
        use_container_width=True,
        hide_index=True
    )

    weakest_position = position_analysis.iloc[0]

    st.warning(
        f"Your lowest-average-OVR position is "
        f"{weakest_position['position']} "
        f"({weakest_position['Average_OVR']} OVR)."
    )

    st.info(
        f"AI Recommendation: Review your "
        f"{weakest_position['position']} players."
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "FC Mobile Squad AI | Version 3 | "
    "Experimental rule-based player analysis"
)
