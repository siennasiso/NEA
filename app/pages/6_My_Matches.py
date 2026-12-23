"""Show up to five ranked matches using the interface-design cards."""

from __future__ import annotations

import base64
import html

import streamlit as st

from pawmatch_animals import animal_image_path, format_age
from pawmatch_matching import fetch_latest_response, refresh_latest_matches
from pawmatch_style import (
    GUIDANCE_NOTE,
    apply_questionnaire_matches_style,
    signed_in_main_column,
)

st.set_page_config(page_title="PawMatch | My matches", page_icon="💗", layout="wide")
# Only signed-in adopters can use this page. Admins go to their own dashboard.
if not st.session_state.get("logged_in", False):
    st.switch_page("app.py")
if st.session_state.get("role") == "admin":
    st.switch_page("pages/7_Admin_Dashboard.py")

apply_questionnaire_matches_style("matches")

user_id = int(st.session_state.user_id)
latest_response = fetch_latest_response(user_id)
# Recalculate first so animals the shelter has edited or deleted are up to date.
matches = refresh_latest_matches(user_id)[:5]
species_icons = {"Dog": "🐕", "Cat": "🐈", "Rabbit": "🐇"}

main_column = signed_in_main_column()

with main_column:
    with st.container(key="design_main"):
        if st.button("← Back to questionnaire", key="page_back"):
            st.switch_page("pages/3_Questionnaire.py")
        st.markdown(
            """
            <div class="flow-page-header matches-heading">
                <div>
                    <h1>Your ranked matches</h1>
                    <p>Eligible animals are ranked by compatibility, with preferences used to break ties.</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Give a different message for no questionnaire and for no suitable animals.
        if latest_response is None:
            st.markdown(
                '<div class="no-matches-card">Complete the questionnaire to calculate your ranked matches.</div>',
                unsafe_allow_html=True,
            )
        elif not matches:
            st.markdown(
                '<div class="no-matches-card">No animals currently meet the minimum recommendation score.</div>',
                unsafe_allow_html=True,
            )
        else:
            st.session_state.questionnaire_complete = True
            st.session_state.questionnaire_progress = 100
            st.session_state.match_count = len(matches)

            # The Analysis says scores are guidance and staff make the final decision.
            st.info(GUIDANCE_NOTE, icon="ℹ️")

            # start=1 makes the best match number 1 instead of 0.
            for position, match in enumerate(matches, start=1):
                score = float(match["compatibility_score"])
                # Escape saved text so symbols are shown as text, not run as HTML.
                name = html.escape(str(match["name"]))
                species = html.escape(str(match["species"]))
                breed = html.escape(str(match["breed"]))
                age = html.escape(format_age(match["age_years"]))
                portrait = animal_image_path(match["name"], match.get("image"))
                # Use the animal's picture, or a species icon if there is no picture.
                if portrait.exists():
                    encoded = base64.b64encode(portrait.read_bytes()).decode("ascii")
                    image_markup = f'<img src="data:image/png;base64,{encoded}" alt="Portrait of {name}">'
                else:
                    image_markup = species_icons.get(str(match["species"]), "🐾")
                category = html.escape(str(match["match_category"]))
                # Show every reason so the adopter can see how the score was reached.
                met_lines = "".join(
                    f'<span class="requirement-line">✓ {html.escape(str(reason))}</span>'
                    for reason in match["matched_requirements"]
                )
                unmet_lines = "".join(
                    f'<span class="requirement-line">! {html.escape(str(reason))}</span>'
                    for reason in match["unmet_requirements"]
                ) or '<span class="requirement-line">No requirements are unmet for this animal.</span>'

                # Same order as the interface design: rank, picture, details, score.
                with st.container(key=f"match_card_{position}"):
                    rank_column, photo_column, details_column, score_column = st.columns(
                        [0.2, 1.05, 2.3, 1.1], gap="small", vertical_alignment="center"
                    )
                    with rank_column:
                        st.markdown(f'<div class="match-rank">{position}</div>', unsafe_allow_html=True)
                    with photo_column:
                        st.markdown(
                            f'<div class="match-photo" aria-label="{species}">{image_markup}</div>',
                            unsafe_allow_html=True,
                        )
                    with details_column:
                        st.markdown(
                            f"""
                            <h2 class="match-name">{name}</h2>
                            <p class="match-meta">{species} | {breed} | {age}</p>
                            <div class="match-reason"><strong class="requirement-heading">Requirements met</strong>{met_lines}</div>
                            <div class="match-reason consideration"><strong class="requirement-heading">Requirements not met</strong>{unmet_lines}</div>
                            """,
                            unsafe_allow_html=True,
                        )
                    with score_column:
                        st.markdown(
                            f"""
                            <div class="match-score-area">
                                <div class="match-category">{category} Match</div>
                                <div class="score-ring" style="background:conic-gradient(#d84d8b {score}%, #f1d8e4 0)"><span>{score:.1f}%</span></div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        # A link reloads the page and logs the user out, so use a button.
                        if st.button(
                            "View animal profile", key=f"view_profile_{match['animal_id']}",
                            type="primary", width="stretch",
                        ):
                            # Pass the unique ID so the correct animal opens.
                            st.session_state.browse_animal_id = int(match["animal_id"])
                            st.switch_page("pages/4_Browse_Animals.py")
