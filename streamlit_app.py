from __future__ import annotations
import streamlit as st
import pandas as pd
from datetime import datetime


import hashlib
from typing import Dict, Tuple

import altair as alt
import numpy as np

WEIGHTS: Dict[str, float] = {
    "pm25": 0.35,
    "pollen": 0.25,
    "ozone_ppb": 0.15,
    "temp_c": 0.15,
    "humidity": 0.10,
}

THRESHOLDS: Dict[str, str] = {
    "pm25": "≤12 μg/m³ (annual)",
    "pollen": "0–12 low→high index",
    "ozone_ppb": "≈≤70 ppb (8h)",
    "temp_c": "comfort 18–24 °C",
    "humidity": "comfort 40–60 %",
}

GROUP_BASE: Dict[str, float] = {
    "Pediatric": 1.2,
    "Adult Female": 1.0,
    "Adult Male": 1.05,
}

# --- Constants / configuration -------------------------------------------------
WEIGHTS: Dict[str, float] = {
    "pm25": 0.35,
    "pollen": 0.25,
    "ozone_ppb": 0.15,
    "temp_c": 0.15,
    "humidity": 0.10,
}

THRESHOLDS: Dict[str, str] = {
    "pm25": "≤12 μg/m³ (annual)",
    "pollen": "0–12 low→high index",
    "ozone_ppb": "≈≤70 ppb (8h)",
    "temp_c": "comfort 18–24 °C",
    "humidity": "comfort 40–60 %",
}

GROUP_BASE: Dict[str, float] = {
    "Pediatric": 1.2,
    "Adult Female": 1.0,
    "Adult Male": 1.05,
}

# --- Synthetic environment generator ------------------------------------------
def generate_env(zip_code: str, n: int = 1) -> pd.DataFrame:
    """Generate reproducible synthetic environmental measurements for a ZIP.

    Args:
        zip_code: ZIP as string used to seed RNG (reproducible per ZIP).
        n: sample size for synthetic draws.

    Returns:
        DataFrame with columns: pm25, pollen, temp_c, humidity, ozone_ppb
    """
    seed = int(hashlib.md5(zip_code.encode()).hexdigest()[:8], 16)
    rng = np.random.default_rng(seed)

    # Choose plausible means for Champaign, IL-like conditions and add small random noise
    pm25 = np.clip(rng.normal(loc=10.0, scale=6.0, size=n), 0, 100)
    pollen = np.clip(rng.normal(loc=15.0, scale=12.0, size=n), 0, 200)
    temp_c = np.clip(rng.normal(loc=20.0, scale=7.0, size=n), -30, 50)
    humidity = np.clip(rng.normal(loc=50.0, scale=18.0, size=n), 0, 100)
    ozone_ppb = np.clip(rng.normal(loc=40.0, scale=25.0, size=n), 0, 300)

    df = pd.DataFrame(
        {
            "pm25": pm25,
            "pollen": pollen,
            "temp_c": temp_c,
            "humidity": humidity,
            "ozone_ppb": ozone_ppb,
        }
    )
    return df


# --- Normalization / risk transforms -----------------------------------------
def normalize_risk(var: str, x: float) -> float:
    """Map a raw environmental value to a 0-1 risk score.

    Rules (simple / interpretable):
    - pm25, ozone_ppb: risk increases linearly above a safe threshold.
    - pollen: risk increases with value (saturates at high values).
    - temp_c, humidity: U-shaped risk around comfort ranges.
    """
    if var == "pm25":
        safe = 12.0
        # linear from safe..50 -> 0..1
        return float(np.clip((x - safe) / (50.0 - safe), 0.0, 1.0))

    if var == "ozone_ppb":
        safe = 70.0
        return float(np.clip((x - safe) / (150.0 - safe), 0.0, 1.0))

    if var == "pollen":
        # pollen index: 0-12 low, but we simulate broader range; map 0..60 -> 0..1
        return float(np.clip(x / 60.0, 0.0, 1.0))

    if var == "temp_c":
        # U-shaped around 21°C comfortable; deviation -> risk
        center = 21.0
        max_dev = 15.0
        return float(np.clip(abs(x - center) / max_dev, 0.0, 1.0))

    if var == "humidity":
        center = 50.0
        max_dev = 50.0
        return float(np.clip(abs(x - center) / max_dev, 0.0, 1.0))

    raise ValueError(f"Unknown variable {var}")


# --- Vulnerability multiplier -----------------------------------------------
def vulnerability_multiplier(group: str, comorbidity: float, ses: float) -> float:
    """Compute a multiplicative vulnerability factor from group, comorbidity, and SES.

    - group: baseline multiplier (e.g., Pediatric slightly higher)
    - comorbidity: 0-5 -> increases risk linearly
    - ses: 0-1 where lower SES increases vulnerability
    """
    base = GROUP_BASE.get(group, 1.0)
    comorb_mult = 1.0 + 0.12 * float(np.clip(comorbidity, 0.0, 5.0))
    # SES effect: centered at 0.5. If ses lower, multiplier increases; scale modestly.
    ses_effect = 1.0 + (0.5 - float(np.clip(ses, 0.0, 1.0))) * 0.6
    return float(base * comorb_mult * ses_effect)


# --- Core ECRI calculation --------------------------------------------------
def calc_ecri(row: pd.Series, group: str, comorbidity: float, ses: float) -> Tuple[float, float, Dict[str, float]]:
    """Calculate exposure score (0-1), multiplier, and final ECRI (0-100).

    Returns: (ecri_score, exposure_score, contributions dict)
    """
    # normalize each variable
    norms = {var: normalize_risk(var, float(row[var])) for var in WEIGHTS.keys()}
    # exposure weighted sum
    exposure = sum(WEIGHTS[var] * norms[var] for var in WEIGHTS)

    mult = vulnerability_multiplier(group, comorbidity, ses)
    raw_score = exposure * mult * 100.0
    ecri = float(np.clip(raw_score, 0.0, 100.0))

    # contributions shown to user (each factor contribution to final 0-100 score)
    contributions = {var: float(WEIGHTS[var] * norms[var] * mult * 100.0) for var in WEIGHTS}

    return ecri, exposure, contributions


def risk_band(score: float) -> str:
    """Return a simple risk band with an emoji for display.

    - <34 Low
    - <67 Moderate
    - else High
    """
    if score < 34.0:
        return "🟢 Low"
    if score < 67.0:
        return "🟡 Moderate"
    return "🔴 High"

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
	nav = st.radio("Navigation", ('Map','Database','Patient', 'ECRI'), index=['Map','Database','Patient', 'ECRI'].index(st.session_state['page']))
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
		st.rerun()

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
    st.set_page_config(page_title="ECRI (demo)", layout="wide")

    st.title("Environmental–Clinical Risk Index (ECRI) — Demo")

    # Sidebar inputs
    with st.sidebar:
        st.header("Inputs")
        zip_code = st.text_input("ZIP code", value="60601")
        group = st.selectbox("Population group", ["Pediatric", "Adult Female", "Adult Male"])
        comorbidity = st.slider("Comorbidity score (0–5)", 0.0, 5.0, 1.0, step=1.0)
        ses = st.slider("SES (0 low → 1 high)", 0.0, 1.0, 0.5, step=0.05)
        n = st.number_input("Sample size (n) — for simulation", min_value=1, max_value=50, value=1, step=1)
        st.markdown("---")
        st.caption("Synthetic data; replace `generate_env()` with real data source later.")

    env_df = generate_env(zip_code, n=int(n))
    # use first row for single-point evaluation, but present table if n>1
    row = env_df.iloc[0]

    ecri, exposure, contributions = calc_ecri(row, group, comorbidity, ses)
    band = risk_band(ecri)
    mult = vulnerability_multiplier(group, comorbidity, ses)

    # Top-level metrics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("ECRI (0–100)", f"{ecri:.1f}")
    col2.metric("Risk band", band)
    col3.metric("Exposure score (0–1)", f"{exposure:.2f}")
    col4.metric("Vulnerability multiplier", f"{mult:.2f}")

    # Progress bar reflecting ECRI
    st.progress(int(np.round(ecri)))

    # Contributions dataframe and chart
    contrib_df = (
        pd.DataFrame.from_dict(contributions, orient="index", columns=["contribution"]) .reset_index().rename(columns={"index": "factor"})
    )
    contrib_df["abs_contribution"] = contrib_df["contribution"].abs()
    contrib_df = contrib_df.sort_values("contribution", ascending=False)

    chart = (
        alt.Chart(contrib_df)
        .mark_bar()
        .encode(
            x=alt.X("contribution:Q", title="Contribution to ECRI (0–100)"),
            y=alt.Y("factor:N", sort="-x", title="Factor"),
            tooltip=["factor", "contribution"],
            color=alt.Color("contribution:Q", scale=alt.Scale(scheme="redyellowgreen")),
        )
        .properties(height=200)
    )

    st.altair_chart(chart, use_container_width=True)

    # Exposure table: raw, normalized, reference
    table_rows = []
    for var in WEIGHTS:
        raw = float(row[var])
        norm = normalize_risk(var, raw)
        table_rows.append({"variable": var, "raw_value": raw, "normalized_risk_0_1": norm, "reference": THRESHOLDS.get(var, "-")})

    table_df = pd.DataFrame(table_rows)
    st.dataframe(table_df, use_container_width=True)

    # Download current evaluation (CSV)
    out = {
        "zip_code": zip_code,
        "group": group,
        "comorbidity": comorbidity,
        "ses": ses,
        "ecri": ecri,
        "exposure_score": exposure,
        "multiplier": mult,
    }
    out_df = pd.concat([pd.DataFrame([out]), env_df.head(1).reset_index(drop=True)], axis=1)

    csv = out_df.to_csv(index=False)
    st.download_button("Download current evaluation (CSV)", data=csv, file_name="ecri_evaluation.csv", mime="text/csv")

    with st.expander("Methodology (demo)"):
        st.write(
            """
        This demo maps environmental variables to simple 0–1 risk scores.
        PM2.5 and ozone increase risk when above safe thresholds. Pollen risk grows with index.
        Temperature and humidity use U-shaped risk around comfort ranges (approx 18–24°C, 40–60% RH).
        Exposure is a weighted sum of normalized risks; then a vulnerability multiplier
        (group baseline × comorbidity × SES effect) scales to the final ECRI 0–100.

        Note: weights and thresholds are placeholders for demonstration.
        """
        )
