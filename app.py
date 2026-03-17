import os
import sqlite3
from contextlib import closing
from typing import List, Tuple

import streamlit as st


# -----------------------------
# Configuration and Constants
# -----------------------------
APP_TITLE = "College Management System"
DATABASE_FILE = "college.db"

# Default creds; override via environment variables for demo purposes only
DEFAULT_USERNAME = os.environ.get("CMS_USERNAME", "admin")
DEFAULT_PASSWORD = os.environ.get("CMS_PASSWORD", "admin")


# -----------------------------
# Database Utilities
# -----------------------------
def get_db_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_FILE, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    with closing(get_db_connection()) as connection, closing(connection.cursor()) as cursor:
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_name TEXT NOT NULL,
                student_id TEXT NOT NULL,
                enrollment_no TEXT NOT NULL,
                course TEXT NOT NULL,
                branch TEXT NOT NULL,
                UNIQUE(student_id),
                UNIQUE(enrollment_no)
            );
            """
        )
        connection.commit()


def insert_student(
    student_name: str,
    student_id: str,
    enrollment_no: str,
    course: str,
    branch: str,
) -> Tuple[bool, str]:
    try:
        with closing(get_db_connection()) as connection, closing(connection.cursor()) as cursor:
            cursor.execute(
                """
                INSERT INTO students (student_name, student_id, enrollment_no, course, branch)
                VALUES (?, ?, ?, ?, ?);
                """,
                (student_name.strip(), student_id.strip(), enrollment_no.strip(), course.strip(), branch.strip()),
            )
            connection.commit()
        return True, "Student added successfully."
    except sqlite3.IntegrityError as error:
        return False, f"Duplicate Student ID or Enrollment No: {error}"
    except Exception as error:  # noqa: BLE001 - surface any DB error
        return False, f"Failed to add student: {error}"


def fetch_all_students() -> List[sqlite3.Row]:
    with closing(get_db_connection()) as connection, closing(connection.cursor()) as cursor:
        cursor.execute(
            """
            SELECT student_name, student_id, enrollment_no, course, branch
            FROM students
            ORDER BY student_name COLLATE NOCASE ASC;
            """
        )
        return cursor.fetchall()


# -----------------------------
# UI Helpers
# -----------------------------
def ensure_auth_state_initialized() -> None:
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False


def render_login() -> None:
    st.header("Login")
    with st.form("login_form", clear_on_submit=False):
        username = st.text_input("Username", value="")
        password = st.text_input("Password", type="password", value="")
        submitted = st.form_submit_button("Sign In")

    if submitted:
        if username == DEFAULT_USERNAME and password == DEFAULT_PASSWORD:
            st.session_state.authenticated = True
            st.success("Login successful.")
            st.rerun()
        else:
            st.error("Invalid credentials.")


def render_add_student_form() -> None:
    st.subheader("Add Student")
    with st.form("add_student_form", clear_on_submit=True):
        student_name = st.text_input("Student Name")
        student_id = st.text_input("Student ID")
        enrollment_no = st.text_input("Enrollment No")
        course = st.text_input("Course")
        branch = st.text_input("Branch")
        submitted = st.form_submit_button("Add Student")

    if submitted:
        missing = [
            label
            for label, value in [
                ("Student Name", student_name),
                ("Student ID", student_id),
                ("Enrollment No", enrollment_no),
                ("Course", course),
                ("Branch", branch),
            ]
            if not value.strip()
        ]
        if missing:
            st.warning(f"Please provide: {', '.join(missing)}")
            return

        ok, message = insert_student(student_name, student_id, enrollment_no, course, branch)
        if ok:
            st.success(message)
        else:
            st.error(message)


def render_students_table() -> None:
    st.subheader("Students List")
    rows = fetch_all_students()
    if not rows:
        st.info("No students yet. Add the first one!")
        return

    # Display as a table
    st.dataframe(
        rows,  # streamlit will render sqlite3.Row sequences into a table
        use_container_width=True,
        hide_index=True,
    )


def render_home() -> None:
    st.header("Dashboard")
    tab_add, tab_list = st.tabs(["Add Student", "View Students"]) 
    with tab_add:
        render_add_student_form()
    with tab_list:
        render_students_table()


def render_topbar() -> None:
    left, right = st.columns([0.8, 0.2])
    with left:
        st.title(APP_TITLE)
    with right:
        if st.session_state.authenticated:
            if st.button("Logout", use_container_width=True):
                st.session_state.authenticated = False
                st.success("Logged out.")
                st.rerun()


# -----------------------------
# App Entry
# -----------------------------
def main() -> None:
    st.set_page_config(page_title=APP_TITLE, page_icon="🎓", layout="wide")
    ensure_auth_state_initialized()
    initialize_database()

    render_topbar()

    if not st.session_state.authenticated:
        render_login()
        return

    render_home()


if __name__ == "__main__":
    main()


