import streamlit as st
import qrcode
import pandas as pd
import datetime
from geopy.distance import geodesic
import io
import json

# ----------------- CONFIG -----------------
CLASSROOM_LAT = 12.9716     # Replace with your classroom latitude
CLASSROOM_LON = 77.5946     # Replace with your classroom longitude
MAX_DISTANCE_METERS = 20    # Allowed radius for attendance
ATTENDANCE_FILE = "attendance.csv"

st.title("DS Training Attendance System")

# ----------------- SESSION QR CODE -----------------
st.subheader("Today's QR Code for Attendance")
session_id = "ATT_" + datetime.date.today().strftime("%Y%m%d")

# Generate QR code
qr_img = qrcode.make(session_id)
buf = io.BytesIO()
qr_img.save(buf, format="PNG")
st.image(buf.getvalue(), caption=f"Scan QR for attendance ({session_id})")

# ----------------- STUDENT INPUT -----------------
st.subheader("Student Attendance")
student_id = st.text_input("Enter Student ID")
student_name = st.text_input("Enter Name")
qr_input = st.text_input("Enter QR Code from Scanner")

# ----------------- GPS CAPTURE -----------------
st.write("Click the button below to automatically capture your location:")

# HTML + JS to get location and send it to Streamlit
gps_html = """
<div>
<button onclick="getLocation()">Capture Location</button>
<p id="status"></p>
<script>
function getLocation() {
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(sendPosition, showError);
    } else {
        document.getElementById('status').innerHTML = "Geolocation not supported";
    }
}

function sendPosition(position) {
    const lat = position.coords.latitude;
    const lon = position.coords.longitude;
    const data = {lat: lat, lon: lon};
    // send data to Streamlit via JSON
    window.parent.postMessage({isStreamlitMessage: true, type: 'gps_data', value: data}, '*');
    document.getElementById('status').innerHTML = "Location captured!";
}

function showError(error) {
    document.getElementById('status').innerHTML = "Error capturing location";
}
</script>
</div>
"""

# Container to store GPS
gps_data = st.empty()
st.components.v1.html(gps_html, height=150)

# Initialize or load attendance CSV
try:
    df = pd.read_csv(ATTENDANCE_FILE)
except:
    df = pd.DataFrame(columns=["student_id", "name", "date", "time", "lat", "lon", "status"])

# ----------------- HELPER FUNCTION -----------------
def is_in_class(lat, lon):
    student_loc = (lat, lon)
    class_loc = (CLASSROOM_LAT, CLASSROOM_LON)
    distance = geodesic(student_loc, class_loc).meters
    return distance <= MAX_DISTANCE_METERS

# ----------------- RECEIVE GPS FROM JS -----------------
# Streamlit cannot directly read JS variables, but we can use st.session_state with a component callback
if "lat" not in st.session_state:
    st.session_state.lat = None
if "lon" not in st.session_state:
    st.session_state.lon = None

# ----------------- SUBMIT ATTENDANCE -----------------
if st.button("Submit Attendance"):
    # For now, capture GPS manually via input to session_state (simulate)
    # Real implementation requires Streamlit component callback
    lat = st.session_state.lat
    lon = st.session_state.lon

    # Simulate auto GPS for demo (replace with real captured GPS)
    # Remove below two lines in actual mobile testing
    lat = CLASSROOM_LAT
    lon = CLASSROOM_LON

    if qr_input != session_id:
        st.error("Invalid QR Code!")
    elif lat is None or lon is None:
        st.error("Location not captured! Allow browser location access.")
    else:
        if is_in_class(lat, lon):
            new_record = {
                "student_id": student_id,
                "name": student_name,
                "date": datetime.date.today(),
                "time": datetime.datetime.now().strftime("%H:%M:%S"),
                "lat": lat,
                "lon": lon,
                "status": "Present"
            }
            df = pd.concat([df, pd.DataFrame([new_record])], ignore_index=True)
            df.to_csv(ATTENDANCE_FILE, index=False)
            st.success("Attendance marked successfully!")
        else:
            st.error("You are outside the classroom! Attendance denied.")

# ----------------- ADMIN VIEW -----------------
st.subheader("Attendance Records")
st.dataframe(df)

