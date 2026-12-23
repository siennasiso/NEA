"""PawMatch administrator dashboard for animal-record CRUD operations."""

from __future__ import annotations

import html
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Sequence
from uuid import uuid4

import streamlit as st

from pawmatch_animals import (
    ACTIVITY_LEVELS,
    EXPERIENCE_LEVELS,
    HOME_TYPES,
    OTHER_PETS_OPTIONS,
    SEXES,
    SIZES,
    SPECIES,
    animal_image_path,
    create_animal,
    delete_animal,
    fetch_animal,
    fetch_animals,
    format_age,
    get_admin_summary,
    initialise_animals_table,
    profile_completion,
    update_animal,
    validate_animal,
)
from pawmatch_style import apply_admin_dashboard_style

st.set_page_config(
    page_title="PawMatch | Administrator",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="expanded",
)

# A normal adopter must not gain access by entering this page's URL directly.
if not st.session_state.get("logged_in", False):
    st.switch_page("app.py")
if st.session_state.get("role") != "admin":
    st.switch_page("pages/1_Home.py")

initialise_animals_table()

VALID_VIEWS = {"overview", "manage", "add"}
if st.session_state.get("admin_view") not in VALID_VIEWS:
    st.session_state.admin_view = "overview"
current_view = str(st.session_state.admin_view)
apply_admin_dashboard_style(current_view)


def change_view(view: str) -> None:
    """Open the chosen admin section if it is one of the allowed views."""
    if view in VALID_VIEWS:
        st.session_state.admin_view = view
        st.rerun()


def log_out() -> None:
    """End the admin session and return to the login page."""
    # Remove only PawMatch values so no login details are left in the session.
    for key in list(st.session_state.keys()):
        if key.startswith("admin_") or key in {
            "logged_in", "user_id", "user_name", "user_email", "role",
            "questionnaire_progress", "questionnaire_complete", "match_count",
        }:
            st.session_state.pop(key, None)
    st.switch_page("app.py")


def option_index(options: Sequence[Any], value: Any, default: int = 0) -> int:
    """Return the position of a saved value so its drop-down shows it."""
    try:
        return list(options).index(value)
    except ValueError:
        try:
            return [str(option) for option in options].index(str(value))
        except ValueError:
            return default


def clean_date(value: Any) -> str:
    """Format a stored date for the table, for example 23 Dec 2026."""
    text = str(value or "")
    try:
        return datetime.fromisoformat(text).strftime("%d %b %Y")
    except ValueError:
        return text[:10] or "—"


def table_rows(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Choose the columns shown in the read-only animal table."""
    return [
        {
            "ID": record["animal_id"],
            "Animal": record["name"],
            "Species": record["species"],
            "Breed": record["breed"],
            "Age": format_age(record["age_years"]),
            "Profile": f"{profile_completion(record)}%",
            "Updated": clean_date(record["updated_at"]),
        }
        for record in records
    ]


def render_metric(icon: str, label: str, value: int, note: str, tone: str) -> None:
    """Display one summary card on the dashboard."""
    st.markdown(
        f"""
        <div class="admin-metric-card {tone}">
            <div class="admin-metric-icon">{icon}</div>
            <div>
                <p>{html.escape(label)}</p>
                <strong>{value}</strong>
                <small>{html.escape(note)}</small>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_validation_errors(errors: dict[str, str]) -> None:
    """List every validation error so they can all be corrected at once."""
    if not errors:
        return
    items = "".join(f"<li>{html.escape(message)}</li>" for message in errors.values())
    st.markdown(
        f"<div class='admin-validation-box'><strong>Correct these details:</strong><ul>{items}</ul></div>",
        unsafe_allow_html=True,
    )


def save_uploaded_animal_image(uploaded_file: Any, animal_name: str) -> str:
    """Save a validated JPG/PNG upload and return its app-relative location."""
    upload_directory = Path(__file__).resolve().parents[1] / "uploads" / "animals"
    upload_directory.mkdir(parents=True, exist_ok=True)
    safe_name = re.sub(r"[^a-z0-9]+", "-", animal_name.casefold()).strip("-") or "animal"
    extension = Path(str(uploaded_file.name)).suffix.casefold()
    if extension not in {".jpg", ".jpeg", ".png"}:
        raise ValueError("Only JPG and PNG images can be uploaded.")
    filename = f"{safe_name}-{uuid4().hex[:10]}{extension}"
    destination = upload_directory / filename
    destination.write_bytes(uploaded_file.getvalue())
    return f"uploads/animals/{filename}"


def render_animal_form(mode: str, record: dict[str, Any] | None = None) -> None:
    """Render the shared add/edit form and save validated values to SQLite."""
    animal_id = int(record["animal_id"]) if record else None
    prefix = f"admin_{mode}_{animal_id or 'new'}"
    error_key = f"{prefix}_errors"
    errors: dict[str, str] = st.session_state.get(error_key, {})

    # Use existing details for edits, or defaults when adding a new animal.
    defaults: dict[str, Any] = record or {
        "name": "",
        "species": "Dog",
        "breed": "",
        "age_years": 1.0,
        "sex": "Female",
        "size": "Medium",
        "exercise_needs": "Moderate",
        "home_type": "Either",
        "recommended_housing_level": 1,
        "garden_required": False,
        "child_compatible": True,
        "other_pets": "Depends",
        "experience_level": "First-time owner",
        "max_hours_left_alone": 4,
        "description": "",
        "image": "",
    }

    title = "Add a new animal" if mode == "add" else f"Edit {record['name']}"
    subtitle = (
        "Store the public profile and the care requirements used by the compatibility algorithm."
        if mode == "add"
        else "Changes affect browsing, filtering and future compatibility calculations."
    )
    st.markdown(
        f"""
        <div class="admin-form-heading">
            <p class="admin-eyebrow">{'New database record' if mode == 'add' else f'Animal ID #{animal_id}'}</p>
            <h2>{html.escape(title)}</h2>
            <p>{html.escape(subtitle)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    render_validation_errors(errors)

    # Group all animal inputs in one form for a single submission.
    with st.form(f"{prefix}_form", clear_on_submit=False, border=False):
        st.markdown("<p class='admin-form-section'>Basic profile</p>", unsafe_allow_html=True)
        c1, c2, c3 = st.columns([1.2, 1, 0.85], gap="medium")
        with c1:
            name = st.text_input(
                "Animal name", value=str(defaults.get("name", "")),
                placeholder="e.g. Luna", key=f"{prefix}_name",
            )
            breed = st.text_input(
                "Breed", value=str(defaults.get("breed", "")),
                placeholder="e.g. Labrador cross", key=f"{prefix}_breed",
            )
        with c2:
            species = st.selectbox(
                "Species", SPECIES,
                index=option_index(SPECIES, defaults.get("species")),
                key=f"{prefix}_species",
            )
            sex = st.selectbox(
                "Sex", SEXES,
                index=option_index(SEXES, defaults.get("sex")),
                key=f"{prefix}_sex",
            )
        with c3:
            age_years = st.number_input(
                "Age in years", min_value=0.5, max_value=40.0,
                value=float(defaults.get("age_years", 1.0)), step=0.5,
                key=f"{prefix}_age",
            )

        # Collect requirements used by the compatibility algorithm.
        st.markdown("<p class='admin-form-section'>Matching requirements</p>", unsafe_allow_html=True)
        m1, m2, m3 = st.columns(3, gap="medium")
        with m1:
            size = st.selectbox(
                "Animal size", SIZES,
                index=option_index(SIZES, defaults.get("size"), 1),
                key=f"{prefix}_size",
            )
            exercise_needs = st.selectbox(
                "Activity level", ACTIVITY_LEVELS,
                index=option_index(ACTIVITY_LEVELS, defaults.get("exercise_needs"), 1),
                key=f"{prefix}_activity",
            )
            max_hours_left_alone = st.number_input(
                "Maximum hours left alone", min_value=0, max_value=24,
                value=int(defaults.get("max_hours_left_alone", 4)), step=1,
                key=f"{prefix}_alone",
            )
        with m2:
            home_type = st.selectbox(
                "Suitable home type", HOME_TYPES,
                index=option_index(HOME_TYPES, defaults.get("home_type"), 2),
                key=f"{prefix}_home",
            )
            child_compatible = st.checkbox(
                "Suitable with children",
                value=bool(defaults.get("child_compatible", False)),
                key=f"{prefix}_children",
            )
            other_pets = st.selectbox(
                "Suitable with other pets", OTHER_PETS_OPTIONS,
                index=option_index(OTHER_PETS_OPTIONS, defaults.get("other_pets"), 2),
                key=f"{prefix}_pets",
            )
        with m3:
            recommended_housing_level = st.selectbox(
                "Recommended housing level", (1, 2, 3),
                index=option_index(
                    (1, 2, 3), defaults.get("recommended_housing_level"), 0
                ),
                key=f"{prefix}_housing_level",
                help="1 = limited space, 2 = small/medium house, 3 = large house.",
            )
            experience_level = st.selectbox(
                "Required adopter experience", EXPERIENCE_LEVELS,
                index=option_index(EXPERIENCE_LEVELS, defaults.get("experience_level")),
                key=f"{prefix}_experience",
            )
            garden_required = st.checkbox(
                "A secure garden is required",
                value=bool(defaults.get("garden_required", False)),
                key=f"{prefix}_garden",
            )
            st.markdown(
                """
                <div class="admin-algorithm-note">
                    <strong>Algorithm data</strong>
                    <span>These requirements are compared with the adopter's questionnaire answers.</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # Collect the public description and animal photograph.
        st.markdown("<p class='admin-form-section'>Public profile</p>", unsafe_allow_html=True)
        description = st.text_area(
            "Description", value=str(defaults.get("description", "")), height=145,
            placeholder="Describe temperament, routine, care needs and the most suitable home.",
            key=f"{prefix}_description",
        )
        existing_image = animal_image_path(defaults.get("name"), defaults.get("image"))
        if existing_image.is_file():
            st.caption(f"Current image: {existing_image.name}")
        image_upload = st.file_uploader(
            "Animal photo (JPG or PNG)",
            type=("jpg", "jpeg", "png"),
            key=f"{prefix}_image_upload",
            help="An image is required for new animal records.",
        )
        # Submit the completed form for validation before saving.
        submitted = st.form_submit_button(
            "Save animal record" if mode == "add" else "Save changes",
            type="primary", icon="💾", width="stretch",
        )
        # Display the edit confirmation directly beneath its Save changes button.
        if mode == "edit":
            saved_notice = st.session_state.pop(f"{prefix}_saved_notice", None)
            if saved_notice:
                st.success(str(saved_notice), icon="✅")

    if not submitted:
        return

    values = {
        "name": name,
        "species": species,
        "breed": breed,
        "age_years": age_years,
        "sex": sex,
        "size": size,
        "exercise_needs": exercise_needs,
        "home_type": home_type,
        "recommended_housing_level": recommended_housing_level,
        "garden_required": garden_required,
        "child_compatible": child_compatible,
        "other_pets": other_pets,
        "experience_level": experience_level,
        "max_hours_left_alone": max_hours_left_alone,
        "description": description,
        "image": (
            "uploads/animals/pending.png"
            if image_upload is not None
            else str(defaults.get("image") or "")
        ),
    }
    # Reuse the same field validation for both new animals and edits.
    validation_errors, cleaned = validate_animal(values)
    has_existing_image = bool(str(defaults.get("image") or "").strip())
    has_seeded_image = animal_image_path(name).is_file()
    if image_upload is None and not has_existing_image and not has_seeded_image:
        validation_errors["image"] = "Upload a JPG or PNG image for the animal."
    if validation_errors:
        st.session_state[error_key] = validation_errors
        st.rerun()

    st.session_state.pop(error_key, None)
    if image_upload is not None:
        try:
            cleaned["image"] = save_uploaded_animal_image(image_upload, cleaned["name"])
        except (OSError, ValueError) as error:
            st.error(f"The image could not be saved: {error}")
            return
    if mode == "add":
        # Pass the validated animal details to the database insertion function.
        success, new_id, message = create_animal(cleaned)
        if success:
            # Store confirmation and select the newly created animal in Manage Animals.
            st.session_state.admin_flash = f"{cleaned['name']} was added as animal record #{new_id}."
            st.session_state.admin_selected_animal_id = new_id
            st.session_state.admin_view = "manage"
            # Refresh the dashboard to display the saved record.
            st.rerun()
    else:
        # Save the edited fields to the selected animal instead of inserting a new row.
        success, message = update_animal(int(animal_id), cleaned)
        if success:
            # Preserve the message through the rerun, then show it under the form.
            st.session_state[f"{prefix}_saved_notice"] = f"{cleaned['name']}'s record was updated."
            st.rerun()
    st.error(message)


# Sidebar
full_name = str(st.session_state.get("user_name", "Administrator")).strip()
first_name = full_name.split()[0] if full_name else "Administrator"
email = str(st.session_state.get("user_email", ""))

with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="sidebar-logo">🐾</div>
            <div>
                <p class="sidebar-brand-name">PawMatch</p>
                <p class="sidebar-brand-subtitle">Shelter administration</p>
            </div>
        </div>
        <p class="sidebar-section-label">Administrator menu</p>
        """,
        unsafe_allow_html=True,
    )
    if st.button("▦  Overview", key="admin_nav_overview", width="stretch"):
        change_view("overview")
    if st.button("🐾  Manage animals", key="admin_nav_manage", width="stretch"):
        change_view("manage")
    if st.button("＋  Add animal", key="admin_nav_add", width="stretch"):
        change_view("add")

    st.markdown(
        """
        <div class="admin-sidebar-note">
            <strong>Administrator scope</strong>
            <span>Add, view, edit and delete shelter animal records. Adopter accounts cannot access these controls.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class="sidebar-user-card admin-user-card">
            <span class="sidebar-user-icon">🛡️</span>
            <div>
                <strong>{html.escape(full_name)}</strong>
                <small>{html.escape(email)}</small>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("←  Log out", key="admin_nav_logout", width="stretch"):
        log_out()


# Shared page heading and metrics
summary = get_admin_summary()
with st.container(key="admin_page_shell"):
    title_col, access_col = st.columns([1.55, 0.55], gap="large")
    with title_col:
        st.markdown(
            f"""
            <div class="admin-heading">
                <p class="admin-eyebrow">Shelter administration</p>
                <h1>Welcome back, {html.escape(first_name)}!</h1>
                <p>Manage the animal information used by browsing, filtering and the compatibility algorithm.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with access_col:
        st.markdown(
            """
            <div class="admin-access-card">
                <span>🛡️</span>
                <div><small>Access level</small><strong>Administrator</strong></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("＋ Add new animal", key="admin_header_add", type="primary", width="stretch"):
            change_view("add")

    # Add-animal messages go above the list; deletion has a separate message below its controls.
    flash = st.session_state.pop("admin_flash", None)

    metric_cols = st.columns(2, gap="medium")
    with metric_cols[0]:
        render_metric("🐾", "Total records", summary["total"], "All stored animals", "metric-total")
    with metric_cols[1]:
        render_metric("!", "Needs attention", summary["needs_attention"], "Missing image or detail", "metric-attention")

    if current_view == "overview":
        st.markdown(
            """
            <div class="admin-section-heading">
                <div><p class="admin-eyebrow">Database overview</p><h2>Animal records at a glance</h2></div>
                <p>Review recent records and open the management area when changes are required.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        left, right = st.columns([1.7, 0.7], gap="large")
        recent = fetch_animals(limit=7)
        all_records = fetch_animals()

        with left:
            with st.container(key="admin_recent_records", border=True):
                st.markdown(
                    """
                    <div class="admin-card-heading">
                        <div><p class="admin-card-kicker">Recently updated</p><h3>Animal records</h3></div>
                        <span>Latest 7</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if recent:
                    st.dataframe(table_rows(recent), hide_index=True, width="stretch")
                else:
                    st.markdown(
                        """
                        <div class="admin-empty-state"><span>🐾</span><h4>No animal records yet</h4>
                        <p>Add the shelter's first animal to begin testing browsing and matching.</p></div>
                        """,
                        unsafe_allow_html=True,
                    )
                if st.button("Manage all animal records", key="overview_manage", width="stretch"):
                    change_view("manage")

        with right:
            with st.container(key="admin_quality_card", border=True):
                average = round(sum(profile_completion(r) for r in all_records) / len(all_records)) if all_records else 0
                st.markdown(
                    f"""
                    <p class="admin-card-kicker">Data quality</p><h3>Profile completeness</h3>
                    <div class="admin-quality-score"><strong>{average}%</strong><span>average</span></div>
                    <div class="admin-quality-track"><span style="width:{average}%"></span></div>
                    <p class="admin-quality-copy">Complete profiles give adopters clearer information and provide reliable values for matching.</p>
                    """,
                    unsafe_allow_html=True,
                )
                attention = [
                    r for r in all_records
                    if not str(r.get("image") or "").strip()
                    or len(str(r.get("description") or "").strip()) < 80
                ][:3]
                if attention:
                    st.markdown("<p class='admin-mini-heading'>Check these records</p>", unsafe_allow_html=True)
                    for record in attention:
                        issues = []
                        if not str(record.get("image") or "").strip():
                            issues.append("image")
                        if len(str(record.get("description") or "").strip()) < 80:
                            issues.append("description")
                        st.markdown(
                            f"""
                            <div class="admin-attention-row"><span>{html.escape(record['name'][0].upper())}</span>
                            <div><strong>{html.escape(record['name'])}</strong><small>Check {' and '.join(issues)}</small></div></div>
                            """,
                            unsafe_allow_html=True,
                        )
                else:
                    st.markdown("<p class='admin-all-clear'>✓ No incomplete profiles detected.</p>", unsafe_allow_html=True)
                if st.button("Add another animal", key="overview_add", width="stretch"):
                    change_view("add")

    elif current_view == "manage":
        st.markdown(
            """
            <div class="admin-section-heading">
                <div><p class="admin-eyebrow">CRUD management</p><h2>Manage animal records</h2></div>
                <p>Search the database, update a selected record or permanently delete it after confirmation.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        # Confirm newly added records here; edit/delete feedback appears beside its own button.
        if flash:
            st.success(str(flash), icon="✅")
        with st.container(key="admin_filter_card", border=True):
            f1, f2 = st.columns([1.7, 0.8], gap="medium")
            with f1:
                search = st.text_input("Search by name or breed", placeholder="Search animal records...", key="admin_search")
            with f2:
                species_filter = st.selectbox("Species", ("All species", *SPECIES), key="admin_species_filter")
        # Retrieve the animals matching the selected search and species filter.
        records = fetch_animals(search, species_filter)
        with st.container(key="admin_manage_table", border=True):
            st.markdown(
                f"""
                <div class="admin-card-heading"><div><p class="admin-card-kicker">Search results</p>
                <h3>{len(records)} record{'s' if len(records) != 1 else ''} found</h3></div><span>Read-only table</span></div>
                """,
                unsafe_allow_html=True,
            )
            if records:
                st.dataframe(table_rows(records), hide_index=True, width="stretch")
            else:
                st.info("No animal records match the selected search and filters.")

        if records:
            # Use unique animal IDs to distinguish records with the same name.
            ids = [int(r["animal_id"]) for r in records]
            # Map each ID to its record for readable drop-down labels.
            lookup = {int(r["animal_id"]): r for r in records}
            state_id = st.session_state.get("admin_selected_animal_id")
            selected_index = ids.index(int(state_id)) if state_id in ids else 0
            # Let the admin choose the record using its ID, name and species.
            selected_id = st.selectbox(
                "Select a record to edit", ids, index=selected_index,
                format_func=lambda i: f"#{i} — {lookup[i]['name']} ({lookup[i]['species']})",
                key="admin_record_selector",
            )
            st.session_state.admin_selected_animal_id = int(selected_id)
            # Load the full saved record before displaying the edit form.
            selected = fetch_animal(int(selected_id))
            if selected:
                # Keep the Delete tab visible after its confirmation causes a page rerun.
                if st.session_state.get("admin_delete_notice"):
                    st.session_state["admin_record_tabs"] = "Delete selected record"
                edit_tab, delete_tab = st.tabs(
                    ["Edit selected record", "Delete selected record"],
                    key="admin_record_tabs",
                    on_change="rerun",
                )
                with edit_tab:
                    with st.container(key="admin_edit_card", border=True):
                        # Reuse the form and pre-fill it with this animal’s saved values.
                        render_animal_form("edit", selected)
                with delete_tab:
                    # Name the selected animal so the admin can check it is the right one.
                    with st.container(key="admin_delete_card", border=True):
                        st.markdown(
                            f"""
                            <div class="admin-danger-heading"><span>!</span><div><p>Permanent database action</p>
                            <h3>Delete {html.escape(selected['name'])}?</h3></div></div>
                            <p class="admin-danger-copy">Record #{selected_id} will be removed from browsing and future recommendations. This cannot be undone.</p>
                            """,
                            unsafe_allow_html=True,
                        )
                        # The first press only asks. Nothing is deleted until it is confirmed.
                        if st.session_state.get("admin_delete_id") != selected_id:
                            if st.button("Delete animal record", key=f"delete_{selected_id}", width="stretch"):
                                # Remember which animal is waiting to be confirmed.
                                st.session_state.admin_delete_id = selected_id
                                st.rerun()
                        else:
                            st.warning(f"Are you sure you want to delete {selected['name']}?", icon="⚠️")
                            cancel_column, confirm_column = st.columns(2, gap="medium")
                            with cancel_column:
                                # Cancel clears the request and leaves the record unchanged.
                                if st.button("Cancel", key=f"cancel_delete_{selected_id}", width="stretch"):
                                    st.session_state.pop("admin_delete_id", None)
                                    st.rerun()
                            with confirm_column:
                                if st.button(
                                    "Yes, delete", key=f"confirm_delete_{selected_id}",
                                    type="primary", width="stretch",
                                ):
                                    # Delete by ID because two animals could share a name.
                                    success, message = delete_animal(int(selected_id))
                                    st.session_state.pop("admin_delete_id", None)
                                    if success:
                                        # Forget the deleted animal, then reload the updated list.
                                        st.session_state.pop("admin_selected_animal_id", None)
                                        # Keep deletion feedback for display below the delete controls.
                                        st.session_state.admin_delete_notice = f"{selected['name']}'s record was deleted."
                                        st.rerun()
                                    # Only reached if the delete failed.
                                    st.error(message)

                        # Show the success message below Delete, not above the animal table.
                        delete_notice = st.session_state.pop("admin_delete_notice", None)
                        if delete_notice:
                            st.success(str(delete_notice), icon="✅")

        else:
            # If the final animal was deleted, there is no Delete tab to display the notice.
            delete_notice = st.session_state.pop("admin_delete_notice", None)
            if delete_notice:
                st.success(str(delete_notice), icon="✅")

    elif current_view == "add":
        with st.container(key="admin_add_card", border=True):
            render_animal_form("add")
