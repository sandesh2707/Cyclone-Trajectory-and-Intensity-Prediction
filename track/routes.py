from flask import Flask, request, jsonify, render_template, Blueprint
import numpy as np
import joblib
from tensorflow.keras.models import load_model
import os

app = Flask(__name__)
track_blueprint = Blueprint('track', __name__,
                            template_folder='templates',
                            static_folder='static')

# Load model and scalers
MODEL_DIR = "models"
model = load_model(os.path.join(MODEL_DIR, 'multistorm2_cnn_lstm_model.h5'), compile=False)
scaler_X = joblib.load(os.path.join(MODEL_DIR, 'multi_cnn_lstm_scaler_X.pkl'))
scaler_y = joblib.load(os.path.join(MODEL_DIR, 'multi_cnn_lstm_scaler_y.pkl'))

n_timesteps = 3

selected_features = [
    "LAT_degrees_north",
    "LON_degrees_east",
    "NUMBER_ ",
    "SUBBASIN_ ",
    "DIST2LAND_km",
    "STORM_SPEED_kts",
    "LANDFALL_km",
    "DIR_X",
    "DIR_Y",
    "ANGLE",
    "DISTANCE_km",
    "TIME_DIFFERENCE_hours",
    "Month",
    "Season"
]

@track_blueprint.route('/')
def index():
    return render_template('track_index.html')

@track_blueprint.route('/predict', methods=['POST'])
def predict():
    try:
        initial_sequence = []

        # Parse form inputs for each timestep
        for i in range(n_timesteps):
            dir_deg = float(request.form[f'dir_{i+1}'])
            dir_x = np.cos(np.radians(dir_deg))
            dir_y = np.sin(np.radians(dir_deg))
            step = {
                "LAT_degrees_north": float(request.form[f'lat_{i+1}']),
                "LON_degrees_east": float(request.form[f'lon_{i+1}']),
                "NUMBER_ ": float(request.form[f'number_{i+1}']),
                "SUBBASIN_ ": float(request.form[f'subbasin_{i+1}']),
                "DIST2LAND_km": float(request.form[f'dist2land_{i+1}']),
                "STORM_SPEED_kts": float(request.form[f'speed_{i+1}']),
                "LANDFALL_km": float(request.form[f'landfall_{i+1}']),
                "DIR_X": dir_x,
                "DIR_Y": dir_y,
                "ANGLE": float(request.form[f'angle_{i+1}']),
                "DISTANCE_km": float(request.form[f'distance_{i+1}']),
                "TIME_DIFFERENCE_hours": float(request.form[f'tdiff_{i+1}']),
                "Month": float(request.form[f'month_{i+1}']),
                "Season": float(request.form[f'season_{i+1}'])
            }
            initial_sequence.append(step)

        predicted_points = []

        for _ in range(10):
            # Extract features for model input
            input_features = [[
                step[feat] for feat in selected_features
            ] for step in initial_sequence[-n_timesteps:]]

            input_features = np.array(input_features).reshape(1, n_timesteps, -1)
            input_scaled = scaler_X.transform(input_features.reshape(-1, input_features.shape[2])).reshape(1, n_timesteps, -1)

            pred_scaled = model.predict(input_scaled, verbose=0)
            pred_real = scaler_y.inverse_transform(pred_scaled)[0]
            predicted_points.append((pred_real[0], pred_real[1]))

            # Update input sequence
            last = initial_sequence[-1].copy()
            last["LAT_degrees_north"] = pred_real[0]
            last["LON_degrees_east"] = pred_real[1]
            initial_sequence.append(last)

        initial_points = [(step["LAT_degrees_north"], step["LON_degrees_east"]) for step in initial_sequence[:3]]
        return render_template('track_index.html', predicted_points=predicted_points, initial_points=initial_points)

    except Exception as e:
        return f"Error during prediction: {e}"

# Register blueprint
app.register_blueprint(track_blueprint, url_prefix="/track")

if __name__ == '__main__':
    app.run(debug=True)
