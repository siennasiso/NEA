"""Browse and inspect animal profiles using the interface design."""

from __future__ import annotations

import html

import streamlit as st

from pawmatch_animals import SPECIES, animal_image_path, fetch_animal, fetch_animals, format_age, initialise_animals_table, validate_animal_search
from pawmatch_matching import calculate_match, fetch_latest_response
from pawmatch_style import GUIDANCE_NOTE, apply_questionnaire_matches_style, signed_in_main_column

st.set_page_config(page_title="PawMatch | Browse animals", page_icon="🐾", layout="wide")
# Only signed-in adopters can use this page. Admins go to their own dashboard.
if not st.session_state.get("logged_in", False):
    st.switch_page("app.py")
if st.session_state.get("role") == "admin":
    st.switch_page("pages/7_Admin_Dashboard.py")

apply_questionnaire_matches_style("browse")
# Only create the table. Adding sample animals here would bring back deleted records.
initialise_animals_table()


def _show_profile(animal_id: int) -> None:
    """Open one animal profile within the browse page."""
    st.session_state.browse_animal_id = animal_id
    st.rerun()


def _clear_filters() -> None:
    """Reset every browse filter to its design default."""
    st.session_state.browse_search = ""
    st.session_state.browse_species = "All species"
    st.session_state.browse_size = "All sizes"


main_column = signed_in_main_column()

with main_column:
    with st.container(key="design_main"):
        selected_id = st.session_state.get("browse_animal_id") or st.query_params.get("animal")
        # Look the animal up by ID so two animals with one name are not mixed up.
        selected_animal = fetch_animal(int(selected_id)) if selected_id else None

        if selected_animal is not None:
            if st.button("← Back to all animals", key="profile_back"):
                st.session_state.pop("browse_animal_id", None)
                st.query_params.clear()
                st.rerun()

            name = html.escape(str(selected_animal["name"]))
            st.markdown(
                f'<div class="profile-title"><h1>Meet {name}</h1><p>{html.escape(str(selected_animal["species"]))} · {html.escape(str(selected_animal["breed"]))}</p></div>',
                unsafe_allow_html=True,
            )
            image_column, description_column = st.columns([1, 1.25], gap="large")
            with image_column:
                portrait = animal_image_path(selected_animal["name"], selected_animal.get("image"))
                if portrait.exists():
                    st.image(str(portrait), width="stretch", alt=f"Cartoon portrait of {selected_animal['name']}")
                else:
                    species_icon = {"Dog": "🐕", "Cat": "🐈", "Rabbit": "🐇"}.get(str(selected_animal["species"]), "🐾")
                    st.markdown(f'<div class="animal-image-placeholder profile-placeholder">{species_icon}</div>', unsafe_allow_html=True)
            with description_column:
                st.markdown(f'<p class="profile-description">{html.escape(str(selected_animal["description"]))}</p>', unsafe_allow_html=True)
                fact_columns = st.columns(3, gap="small")
                facts = (("Age", format_age(selected_animal["age_years"])), ("Sex", selected_animal["sex"]), ("Size", selected_animal["size"]))
                for column, (label, value) in zip(fact_columns, facts):
                    with column:
                        st.markdown(f'<div class="profile-fact"><strong>{html.escape(str(value))}</strong>{label}</div>', unsafe_allow_html=True)

                # Compare this animal with the adopter's newest answers, if there are any.
                response = fetch_latest_response(int(st.session_state.user_id))
                result = calculate_match(selected_animal, response) if response else None
                score_text = f"{result['compatibility_score']:.1f}% · {result['match_category']}" if result else "Complete the questionnaire to see compatibility"
                st.markdown(f'<div class="needs-card"><h2>Your compatibility</h2><p class="need-line"><strong>{score_text}</strong></p></div>', unsafe_allow_html=True)
                if result:
                    # Warn the adopter and explain each requirement their home does not meet.
                    if not result["is_eligible"]:
                        st.warning("Not recommended for your home.", icon="⚠️")
                    for reason in result["unmet_requirements"]:
                        st.markdown(f'<p class="unmet-line">{html.escape(reason)}</p>', unsafe_allow_html=True)
                    st.caption(GUIDANCE_NOTE)

            st.markdown(
                f"""
                <div class="needs-card">
                    <h2>What {name} Needs from a Home</h2>
                    <p class="need-line"><strong>Activity:</strong> {html.escape(str(selected_animal['exercise_needs']))}</p>
                    <p class="need-line"><strong>Home type:</strong> {html.escape(str(selected_animal['home_type']))}</p>
                    <p class="need-line"><strong>Garden:</strong> {'Required' if selected_animal['garden_required'] else 'Not required'}</p>
                    <p class="need-line"><strong>Children:</strong> {'Suitable' if selected_animal['child_compatible'] else 'Not suitable'}</p>
                    <p class="need-line"><strong>Maximum time alone:</strong> {int(selected_animal['max_hours_left_alone'])} hours</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.session_state.pop("browse_animal_id", None)
            if st.button("← Back to home", key="page_back"):
                st.switch_page("pages/1_Home.py")
            st.markdown('<div class="flow-page-header"><div><h1>Find your next companion</h1><p>Search and filter the animal profiles.</p></div></div>', unsafe_allow_html=True)

            with st.container(key="browse_filter_card"):
                search_column, species_column, size_column, clear_column = st.columns([1.5, 1, 1, .75], gap="small")
                with search_column:
                    search = st.text_input("Search", key="browse_search", placeholder="Name or breed", max_chars=20)
                with species_column:
                    species = st.selectbox("Species", ("All species", *SPECIES), key="browse_species")
                with size_column:
                    size = st.selectbox("Size", ("All sizes", "Small", "Medium", "Large"), key="browse_size")
                with clear_column:
                    st.write("")
                    st.write("")
                    st.button("Clear filters", on_click=_clear_filters, width="stretch")

            # Validate the search before it is used in the database query.
            search_errors, filters = validate_animal_search(search, species, size)
            if search_errors:
                st.error("Please correct the search or filter values.")
                animals = []
            else:
                animals = fetch_animals(
                    filters["search"],
                    filters["species"],
                    size=filters["size"],
                )
            st.markdown(f'<p class="browse-section-title">Animals · {len(animals)}</p>', unsafe_allow_html=True)
            # Explain an empty result so it does not look like an error.
            if not animals:
                st.info("No animal profiles match those filters.")
            else:
                # Show the animals in rows of three cards.
                for row_start in range(0, len(animals), 3):
                    columns = st.columns(3, gap="medium")
                    for column, animal in zip(columns, animals[row_start:row_start + 3]):
                        with column:
                            with st.container(key=f"animal_card_{animal['animal_id']}"):
                                portrait = animal_image_path(animal["name"], animal.get("image"))
                                # Use an icon if the animal has no picture.
                                if portrait.exists():
                                    st.image(str(portrait), width="stretch", alt=f"Cartoon portrait of {animal['name']}")
                                else:
                                    species_icon = {"Dog": "🐕", "Cat": "🐈", "Rabbit": "🐇"}.get(str(animal["species"]), "🐾")
                                    st.markdown(f'<div class="animal-image-placeholder">{species_icon}</div>', unsafe_allow_html=True)
                                st.markdown(
                                    f"""<div class="animal-card-copy"><h3>{html.escape(str(animal['name']))}</h3><p class="animal-breed">{html.escape(str(animal['species']))} · {html.escape(str(animal['breed']))}</p><p class="animal-facts">{format_age(animal['age_years'])} · {html.escape(str(animal['sex']))} · {html.escape(str(animal['size']))}</p><p class="animal-description">{html.escape(str(animal['description']))}</p></div>""",
                                    unsafe_allow_html=True,
                                )
                                # The animal ID makes each button key unique.
                                if st.button("View profile", key=f"view_profile_{animal['animal_id']}", width="stretch"):
                                    _show_profile(int(animal["animal_id"]))
