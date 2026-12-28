import streamlit as st

import ui

# 1. Page config, styles and loader (before the slow imports, so the loader covers them)
st.set_page_config(layout="wide", page_title="Topologic Vibe")
ui.boot()

# Local libraries
from config import create_model
from session import TopologicSession, SessionContext
from tools import list_session_items, get_object_info, clear_session
from tools import create_vertex, create_cube, create_edge, create_wire, create_face, create_rectangle, create_circle, create_prism, create_cylinder
import viewer

# AI
from langchain.agents import create_agent

IDEAS = [
    "A cube of size 2",
    "A cylinder with radius 1 and height 4",
    "A 4 by 3 by 6 prism with a circle of radius 5 around it",
]

# 2. Define the Modal (Dialog)
@st.dialog("Objects on the sheet")
def show_inventory(session):
    if not session.items:
        st.write("No objects found.")
    else:
        items_data = [
            {"Name": name, "Type": type(obj).__name__} 
            for name, obj in session.items.items()
        ]
        st.table(items_data)

# 3. Agent & Session Setup
if "agent" not in st.session_state:
    st.session_state.agent = create_agent(
        model=create_model(),
        tools=[
            clear_session,
            create_cube,
            create_vertex,
            create_wire,
            create_face,
            create_rectangle,
            create_circle,
            create_prism,
            create_cylinder,
            
            create_edge,
            list_session_items,
            get_object_info
        ],
        context_schema=SessionContext,
        system_prompt="You are a topologicpy library assistant."
    )

if "topologic_session" not in st.session_state:
    st.session_state.topologic_session = TopologicSession()

session = st.session_state.topologic_session
session_context = SessionContext(session=session)

if "messages" not in st.session_state:
    st.session_state.messages = session.get_messages()


def clear_chat():
    session.messages = []
    st.session_state.messages = []


def use_idea(text):
    st.session_state.idea = text


# 4. Layout
with st.container(key="bar", horizontal=True, wrap=False, gap=None):
    ui.brand()
    if st.button("objects", key="objects", disabled=not session.items):
        show_inventory(session)
    st.button("clear chat", key="clear", on_click=clear_chat)

col_chat, col_viz = st.container(key="layout", gap=None).columns([1, 2], gap=None)

with col_chat:
    # height is overridden by the .st-key-chat_box CSS rule
    chat_container = st.container(height=400, key="chat_box")
    with st.container(key="entry"):
        typed = st.chat_input("What do you want to build?")
    prompt = typed or st.session_state.pop("idea", None)

    with chat_container:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        if not st.session_state.messages and not prompt:
            with st.container(key="ideas", gap=None):
                for n, idea in enumerate(IDEAS):
                    st.button(idea, key=f"idea_{n}", width="stretch", on_click=use_idea, args=(idea,))

    if prompt:
        # Save user message to session and UI
        session.add_message("user", prompt)
        st.session_state.messages = session.get_messages()
        with chat_container:
            with st.chat_message("user"):
                st.markdown(prompt)
            replies = st.container()
            with st.empty():
                ui.busy()

        # Send the full session history to the agent stream
        messages_for_agent = session.get_messages()

        # Track the last assistant text received so we can save it once streaming completes
        last_assistant_text = ""

        for chunk in st.session_state.agent.stream(
            {"messages": messages_for_agent},
            context=session_context,
            stream_mode="updates",
        ):
            for step, data in chunk.items():
                if step == "model":
                    message = data["messages"][-1]
                    # extract text or tool_call placeholder
                    piece = message.text or "\n\n".join(
                        f"Using '{call['name']}' tool ..." for call in message.tool_calls
                    )
                    if not piece:
                        continue
                    last_assistant_text = piece
                    with replies:
                        with st.chat_message("assistant"):
                            st.markdown(piece)

        # After streaming completes, persist assistant response into the session
        if last_assistant_text:
            session.add_message("assistant", last_assistant_text)
            st.session_state.messages = session.get_messages()

        st.rerun()

# VIZ SECTION
with col_viz, st.container(key="viz", gap=None):
    objs = list(session.items.values())
    ui.revision_marker("-".join(str(id(obj)) for obj in objs))

    if objs:
        fig, stats = viewer.build(objs)
        with st.container(key="plot"):
            st.plotly_chart(fig, width="stretch", height="stretch", theme=None, key="drawing",
                            config={"displayModeBar": False},
                            alt=f"3D drawing of {stats['objects']} objects, extents {stats['extents']}")
        ui.title_block(stats)
    else:
        ui.hero()
