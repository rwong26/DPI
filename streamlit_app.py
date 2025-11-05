import streamlit as st
import pandas as pd
from datetime import datetime

# Recreated 3-page app (Map, Database, Patient) with cross-page interactions.
st.set_page_config(page_title="DPI UI Prototype", layout="wide")

# Initialize shared state used across pages
if 'page' not in st.session_state:
	st.session_state['page'] = 'Map'
if 'map_markers' not in st.session_state:
	# markers are dicts with lat, lon, label
	st.session_state['map_markers'] = [{'lat':39.7817, 'lon':-89.6501, 'label':'Center (Springfield, IL)'}]
if 'weather_reports' not in st.session_state:
	st.session_state['weather_reports'] = []
if 'risks' not in st.session_state:
	st.session_state['risks'] = [
		{'name':'Risk 1','desc':'Crop damage due to storm'},
		{'name':'Risk 2','desc':'Flooding near river'},
		{'name':'Risk 3','desc':'High winds expected'},
		{'name':'Risk 4','desc':'Freezing temperatures'}
	]
if 'patient_notes' not in st.session_state:
	st.session_state['patient_notes'] = [
		{'title':'Symptoms/Health Practitioners Note','summary':'Initial patient intake note.'}
	]

# Sidebar navigation and quick-action buttons
with st.sidebar:
	st.markdown("# DPI Prototype")
	nav = st.radio("Navigation", ('Map','Database','Patient'), index=['Map','Database','Patient'].index(st.session_state['page']))
	# quick buttons that interact across pages
	if st.button('Go to Map'):
		st.session_state['page'] = 'Map'
		st.experimental_rerun()
	if st.button('Go to Database'):
		st.session_state['page'] = 'Database'
		st.experimental_rerun()
	if st.button('Go to Patient'):
		st.session_state['page'] = 'Patient'
		st.experimental_rerun()
	if st.button('Go TO ECRI'):
		st.session_state['page'] = 'ECRI'
		st.experimental_rerun()

# keep session page in sync with radio
st.session_state['page'] = nav

def markers_df():
	if not st.session_state['map_markers']:
		return pd.DataFrame(columns=['lat','lon'])
	return pd.DataFrame([{'lat':m['lat'],'lon':m['lon']} for m in st.session_state['map_markers']])

##########################
# Map Page
##########################
if st.session_state['page'] == 'Map':
	st.title('Map & Time Controls')
	col1, col2 = st.columns([3,1])
	with col1:
		st.subheader('Interactive map')
		# display simple map with markers
		df = markers_df()
		if not df.empty:
			st.map(df)
		else:
			st.info('No markers to show')

		# address / coordinate input
		with st.expander('Add marker'):
			lat = st.number_input('Latitude', value=39.7817, format="%.6f")
			lon = st.number_input('Longitude', value=-89.6501, format="%.6f")
			label = st.text_input('Label', value='Custom marker')
			if st.button('Add Marker'):
				st.session_state['map_markers'].append({'lat':float(lat),'lon':float(lon),'label':label})
				st.success('Marker added')

		# time slider / date
		st.write('Time slider (simulating time selection)')
		t = st.slider('Hour of day', 0, 23, 12)
		date = st.date_input('Date', value=datetime.today())
		st.write('Selected:', date.strftime('%Y-%m-%d'), f'{t:02d}:00')

		# simulated weather card
		st.markdown('---')
		st.subheader('Weather panel')
		temp = st.number_input('Temp (°F)', value=57)
		prec = st.slider('Precipitation %', 0, 100, 0)
		hum = st.slider('Humidity %', 0, 100, 35)
		if st.button('Add this weather to Patient'):
			report = {'date':str(date), 'hour':t, 'temp':temp, 'precip':prec, 'hum':hum, 'lat':lat, 'lon':lon}
			st.session_state['weather_reports'].append(report)
			st.session_state['page'] = 'Patient'
			st.success('Weather added to Patient and opening Patient page')
			st.experimental_rerun()

	with col2:
		st.subheader('Controls')
		if st.button('Clear Markers'):
			st.session_state['map_markers'].clear()
			st.success('Cleared markers')
		st.write('Quick actions:')
		if st.button('Add center marker'):
			st.session_state['map_markers'].append({'lat':39.7817,'lon':-89.6501,'label':'Center'})
			st.success('Center marker added')

##########################
# Database Page
##########################
elif st.session_state['page'] == 'Database':
	st.title('Illinois Database List')
	st.write('Associated Weather Risk Numbers')
	q = st.text_input('Search risks')
	for r in st.session_state['risks']:
		if q.lower() in r['name'].lower() or q == '':
			with st.expander(r['name']):
				st.write(r['desc'])
				if st.button(f"Apply {r['name']} to Map"):
					# add a marker representing the risk and switch to map
					st.session_state['map_markers'].append({'lat':39.8, 'lon':-89.6, 'label':r['name']})
					st.session_state['page'] = 'Map'
					st.success(f"Applied {r['name']} to Map and switching to Map page")
					st.experimental_rerun()

##########################
# Patient Page
##########################
elif st.session_state['page'] == 'Patient':
	st.title('Patient Information')
	left, center, right = st.columns([1,2,1])
	with left:
		st.button('Menu')
		st.write('')
		st.write('')
		st.markdown('### Profile')
		st.image('https://via.placeholder.com/150', width=150)

	with center:
		st.subheader('Name')
		st.write('Published date')
		st.write('Age — Weight — Ethnicity — Address')
		if st.button('Download'):
			st.info('Download would start (placeholder)')

		st.markdown('---')
		st.subheader('Symptoms/Health Practitioners Notes')
		for n in st.session_state['patient_notes']:
			st.markdown(f"**{n['title']}**")
			st.write(n['summary'])

	with right:
		st.subheader('Weather Reports')
		if not st.session_state['weather_reports']:
			st.info('No weather reports yet. Add one from the Map page.')
		for i,wr in enumerate(st.session_state['weather_reports']):
			st.card = st.expander(f"Report {i+1}: {wr['date']} {wr['hour']:02d}:00")
			with st.expander(f"Report {i+1}: {wr['date']} {wr['hour']:02d}:00"):
				st.write(f"Temp: {wr['temp']} °F — Precip: {wr['precip']}% — Humidity: {wr['hum']}%")
				if st.button(f"Open on Map {i}"):
					# add a marker for this report and switch to map
					st.session_state['map_markers'].append({'lat':wr.get('lat',39.78),'lon':wr.get('lon',-89.65),'label':f"Report {i+1}"})
					st.session_state['page'] = 'Map'
					st.experimental_rerun()

		if st.button('Clear weather reports'):
			st.session_state['weather_reports'].clear()
			st.success('Cleared weather reports')
elif st.session_state['page'] == 'ECRI':
	  # Get the path to your Streamlit app file
    streamlit_app_path = os.path.join(os.path.dirname(__file__), "app.py")

    # Construct the command to run the Streamlit app
    # Using sys.executable ensures the correct Python interpreter is used
    command = [sys.executable, "-m", "streamlit", "run", streamlit_app_path]

    # Execute the command
    print(f"Launching Streamlit app with command: {' '.join(command)}")
    subprocess.run(command)
