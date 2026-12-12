"""Manajemen session state Streamlit."""
import streamlit as st


def init_state() -> None:
    st.session_state.setdefault("result", None)
    st.session_state.setdefault("run_logs", [])
    st.session_state.setdefault("run_mode", None)
    st.session_state.setdefault("work_dir", None)


def reset_state() -> None:
    st.session_state["result"] = None
    st.session_state["run_logs"] = []
    st.session_state["run_mode"] = None
    st.session_state["work_dir"] = None
