
import streamlit as st
import requests
import random

# -------------------------
# PAGE CONFIGURATION
# -------------------------

st.set_page_config(
    page_title="Pokemon Explorer",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ Pokemon Explorer")
st.write("Search for a Pokemon, discover a random one, or test your knowledge!")


# -------------------------
# GET POKEMON DATA
# -------------------------

@st.cache_data
def get_pokemon(pokemon_name):

    url = f"https://pokeapi.co/api/v2/pokemon/{pokemon_name.lower()}"

    response = requests.get(url, timeout=15)

    if response.status_code == 200:
        return response.json()

    return None


# -------------------------
# RANDOM DUAL-TYPE POKEMON
# -------------------------

def get_random_dual_type():

    while True:
        pokemon_id = random.randint(1, 1025)

        pokemon = get_pokemon(str(pokemon_id))

        if pokemon and len(pokemon["types"]) == 2:
            return pokemon


# -------------------------
# DISPLAY POKEMON INFORMATION
# -------------------------

def display_pokemon(pokemon):

    st.divider()

    st.header(pokemon["name"].capitalize())
    st.write(f"National Pokedex Number: #{pokemon['id']}")

    image_url = pokemon["sprites"]["other"]["official-artwork"]["front_default"]

    if image_url:
        st.image(image_url, width=250)

    # Types
    st.subheader("Types")

    for pokemon_type in pokemon["types"]:
        st.write(pokemon_type["type"]["name"].capitalize())

    st.divider()

    # Basic information
    st.subheader("Basic Information")

    col1, col2, col3 = st.columns(3)

    col1.metric("Height", f"{pokemon['height'] / 10} m")
    col2.metric("Weight", f"{pokemon['weight'] / 10} kg")
    col3.metric("Base Experience", pokemon["base_experience"])

    st.divider()

    # Stats
    st.subheader("Base Stats")

    for stat in pokemon["stats"]:

        stat_name = stat["stat"]["name"].replace("-", " ").title()
        stat_value = stat["base_stat"]

        st.write(f"**{stat_name}: {stat_value}**")
        st.progress(min(stat_value / 255, 1.0))

    st.divider()

    # Abilities
    st.subheader("Abilities")

    for ability in pokemon["abilities"]:

        ability_name = ability["ability"]["name"].replace("-", " ").title()

        if ability["is_hidden"]:
            st.write(f"{ability_name} (Hidden Ability)")
        else:
            st.write(ability_name)


# -------------------------
# APP NAVIGATION
# -------------------------

search_tab, random_tab, quiz_tab = st.tabs(
    ["🔍 Search Pokemon", "🎲 Random Pokemon", "🧠 Type Quiz"]
)


# -------------------------
# SEARCH TAB
# -------------------------

with search_tab:

    st.subheader("Search for a Pokemon")

    search_name = st.text_input(
        "Enter a Pokemon name",
        placeholder="e.g. Pikachu",
        key="search_input"
    )

    if st.button("Search Pokemon"):

        if search_name.strip():

            pokemon = get_pokemon(search_name.strip())

            if pokemon:
                st.session_state["searched_pokemon"] = pokemon
            else:
                st.error("Pokemon not found. Check the spelling.")

        else:
            st.warning("Please enter a Pokemon name.")

    if "searched_pokemon" in st.session_state:
        display_pokemon(st.session_state["searched_pokemon"])


# -------------------------
# RANDOM POKEMON TAB
# -------------------------

with random_tab:

    st.subheader("Discover a random Pokemon")

    if st.button("🎲 Generate Random Pokemon"):

        pokemon_id = random.randint(1, 1025)
        pokemon = get_pokemon(str(pokemon_id))

        if pokemon:
            st.session_state["random_pokemon"] = pokemon

    if "random_pokemon" in st.session_state:
        display_pokemon(st.session_state["random_pokemon"])




# -------------------------
# TYPE QUIZ TAB
# -------------------------

with quiz_tab:

    st.subheader("🧠 Guess the Pokemon's Types")

    # Split the page into quiz and type guide
    quiz_col, types_col = st.columns([2, 1])

    with quiz_col:

        st.write(
            "A random dual-type Pokemon will appear. "
            "Can you identify both of its types?"
        )

        # Start a new quiz question
        if st.button("🎲 Start / Next Question"):

            with st.spinner("Finding a dual-type Pokemon..."):
                pokemon = get_random_dual_type()

            st.session_state["quiz_pokemon"] = pokemon
            st.session_state["quiz_revealed"] = False

        # Display the quiz question
        if "quiz_pokemon" in st.session_state:

            pokemon = st.session_state["quiz_pokemon"]

            image_url = pokemon["sprites"]["other"]["official-artwork"]["front_default"]

            st.divider()

            st.write("**Which TWO types does this Pokemon have?**")

            if image_url:
                st.image(image_url, width=300)

            # Reveal answer
            if not st.session_state["quiz_revealed"]:

                if st.button("👀 Reveal Answer"):
                    st.session_state["quiz_revealed"] = True

            # Display answer and Pokemon information
            if st.session_state["quiz_revealed"]:

                st.success(
                    f"The Pokemon is {pokemon['name'].capitalize()}!"
                )

                st.subheader("Correct Types")

                for pokemon_type in pokemon["types"]:
                    st.write(
                        f"✅ {pokemon_type['type']['name'].capitalize()}"
                    )

                st.write("Here is the full Pokemon information:")

                display_pokemon(pokemon)

    # -------------------------
    # TYPE GUIDE
    # -------------------------

    with types_col:

        st.subheader("📖 Type Guide")

        # Dictionary containing Pokemon types and their colours
        type_colours = {
            "Normal": "#A8A77A",
            "Fire": "#EE8130",
            "Water": "#6390F0",
            "Electric": "#F7D02C",
            "Grass": "#7AC74C",
            "Ice": "#96D9D6",
            "Fighting": "#C22E28",
            "Poison": "#A33EA1",
            "Ground": "#E2BF65",
            "Flying": "#A98FF3",
            "Psychic": "#F95587",
            "Bug": "#A6B91A",
            "Rock": "#B6A136",
            "Ghost": "#735797",
            "Dragon": "#6F35FC",
            "Dark": "#705746",
            "Steel": "#B7B7CE",
            "Fairy": "#D685AD"
        }

        # Display each type as a coloured badge
        for pokemon_type, colour in type_colours.items():

            st.markdown(
                f"""
                <div style="
                    background-color: {colour};
                    color: white;
                    padding: 7px 12px;
                    border-radius: 8px;
                    margin-bottom: 6px;
                    text-align: center;
                    font-weight: bold;
                    letter-spacing: 0.5px;
                ">
                    {pokemon_type.upper()}
                </div>
                """,
                unsafe_allow_html=True
            )
