import streamlit as st

# Basic multi-page app using a sidebar radio for navigation
st.set_page_config(page_title="DPI Multi-page App")

# Initialize shared state
if 'value' not in st.session_state:
	st.session_state['value'] = 2
if 'history' not in st.session_state:
	st.session_state['history'] = []

page = st.sidebar.radio("Navigation", ("Home", "Calculator", "History"))

if page == "Home":
	st.title("Home")
	st.write("This app has three pages. Use the sidebar to navigate between them.")
	st.markdown("- Home: set the shared value\n- Calculator: change or use the value with a slider\n- History: see saved values")

	# Allow setting the shared value from Home
	new_val = st.number_input("Set shared integer value", value=st.session_state['value'], step=1, format="%d")
	if st.button("Save value"):
		st.session_state['value'] = int(new_val)
		st.session_state['history'].append(st.session_state['value'])
		st.success(f"Saved {st.session_state['value']} to shared state")

	st.write("Current shared value:", st.session_state['value'])

elif page == "Calculator":
	st.title("Calculator")
	st.write("Use the slider to choose a value. Optionally save it to shared state.")

	x = st.slider("Select a value", min_value=0, max_value=100, value=st.session_state['value'])
	st.write(x, "squared is", x * x)

	if st.button("Use this value as shared value"):
		st.session_state['value'] = int(x)
		st.session_state['history'].append(st.session_state['value'])
		st.success(f"Shared value set to {st.session_state['value']}")

	st.write("Current shared value:", st.session_state['value'])

elif page == "History":
	st.title("History")
	st.write("Saved values (most recent last):")
	if st.session_state['history']:
		st.write(st.session_state['history'])
	else:
		st.info("No saved values yet. Go to Home or Calculator to save a value.")

	if st.button("Clear history"):
		st.session_state['history'].clear()
		st.success("History cleared")

	st.write("Current shared value:", st.session_state['value'])

