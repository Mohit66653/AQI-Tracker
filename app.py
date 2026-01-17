
import pandas as pd
import numpy as np
import pickle
from flask import Flask, render_template, request

app = Flask(__name__)

# --- 1. Load Data & Create Mappings ---
try:
    clean_df = pd.read_csv('cleanaqi.csv')
    final_df = pd.read_csv('FinalAqi.csv')
    
    # Map City Name -> City Label
    mapping_df = pd.DataFrame({
        'CityName': clean_df['City'],
        'CityLabel': final_df['City']
    }).drop_duplicates()
    
    city_mapping = dict(zip(mapping_df['CityName'], mapping_df['CityLabel']))
    cities_list = sorted(list(city_mapping.keys()))

except Exception as e:
    print(f"Error loading mapping data: {e}")
    city_mapping = {}
    cities_list = []

# --- 2. Load Models ---
try:
    reg_model = pickle.load(open('reg.pkl', 'rb'))
    clf_model = pickle.load(open('clf.pkl', 'rb'))
except Exception as e:
    print(f"Error loading models: {e}")
    reg_model = None
    clf_model = None

# --- 3. Configuration (Text, Advice, Colors) ---

# UPDATED: Bucket Mapping to match User's Severity Terms
# Based on Data: 5 was "Very Poor" (300-400), 4 was "Severe" (400+)
# Mapping: 5 -> "Severe" (Purple), 4 -> "Hazardous" (Dark Red)
bucket_mapping = {
    0: "Good",
    1: "Moderate",
    2: "Poor",
    3: "Satisfactory",
    4: "Hazardous",  # Highest Severity
    5: "Severe"      # Second Highest Severity
}

# UPDATED: Color Mapping as requested
color_dict = {
    "Good": "#2ecc71",         # Green
    "Satisfactory": "#f1c40f", # Yellow
    "Moderate": "#e67e22",     # Orange
    "Poor": "#ff0000",         # Red
    "Severe": "#8e44ad",       # Purple
    "Hazardous": "#8B0000"     # Dark Red
}

# UPDATED: Health Advice
health_advice_dict = {
    "Good": "Air quality is perfect! Enjoy the outdoors.",
    "Satisfactory": "Air quality is acceptable. Sensitive groups should monitor health.",
    "Moderate": "Breathing discomfort possible for people with lung/heart diseases.",
    "Poor": "Breathing discomfort possible for most people on prolonged exposure.",
    "Severe": "Respiratory illness possible. Wear a mask outdoors.",
    "Hazardous": "Health Emergency! Avoid all outdoor activities immediately."
}

@app.route('/')
def home():
    return render_template('index.html', cities=cities_list)

@app.route('/predict', methods=['POST'])
def predict():
    if request.method == 'POST':
        try:
            # 1. City Processing
            city_name = request.form['City']
            city_label = city_mapping.get(city_name, 0)
            
            # 2. Features Processing
            features = [
                city_label,
                float(request.form['PM2.5']),
                float(request.form['PM10']),
                float(request.form['NO']),
                float(request.form['NO2']),
                float(request.form['NOx']),
                float(request.form['NH3']),
                float(request.form['CO']),
                float(request.form['SO2']),
                float(request.form['O3']),
                float(request.form['Benzene']),
                float(request.form['Toluene']),
                float(request.form['Xylene'])
            ]
            
            final_features = [np.array(features)]
            
            # 3. Predictions
            output_aqi = round(reg_model.predict(final_features)[0], 2)
            
            pred_bucket_code = clf_model.predict(final_features)[0]
            output_bucket = bucket_mapping.get(pred_bucket_code, "Unknown")
            
            # 4. Get Extras (Advice & Color)
            advice_text = health_advice_dict.get(output_bucket, "Monitor air quality.")
            result_color = color_dict.get(output_bucket, "#333333") 
            
            # Gauge calculation (cap at 100%)
            gauge_percent = min((output_aqi / 500) * 100, 100)

            return render_template('index.html', 
                                   cities=cities_list, 
                                   prediction_text=f'{output_aqi}',
                                   bucket_text=output_bucket,
                                   advice=advice_text,
                                   result_color=result_color,
                                   gauge_width=gauge_percent,
                                   selected_city=city_name)
        
        except Exception as e:
            return render_template('index.html', 
                                   cities=cities_list, 
                                   prediction_text='Error',
                                   bucket_text='Error',
                                   advice=f"Error: {str(e)}",
                                   result_color="#e74c3c")

if __name__ == "__main__":
    app.run(debug=True)