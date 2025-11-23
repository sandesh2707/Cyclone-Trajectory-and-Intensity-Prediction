import os
import psycopg2
import psycopg2.extras
import jinja2
import io
import torch
import torch.nn as nn
import torchvision.transforms as transforms
import numpy as np
import cv2
from PIL import Image
from psycopg2 import Error
from flask import Flask, flash, request, redirect, url_for, render_template
from werkzeug.utils import secure_filename
from flask import Blueprint

'''
CORE CNN MODEL
'''

intensity_blueprint = Blueprint('intensity', __name__,
                                template_folder='templates',
                                static_folder='static')
# Model initialise and loading
# DO NOT EDIT THIS :D
class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.model = nn.Sequential(
            nn.Conv2d(3, 64, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Conv2d(64, 128, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Conv2d(128, 256, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Conv2d(256, 256, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Conv2d(256, 128, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Flatten(),

            nn.Linear(128 * 7 * 7, 512),
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(512, 1)
        )

    def forward(self, x):
        return self.model(x)

model = Model()
model.load_state_dict(torch.load('saved_modelcyclone', map_location=torch.device('cpu')))
model.eval()

'''Database Credentials'''

DB_HOST = "localhost"
DB_NAME = "cyclone_intensity"
DB_USER = "postgres"
DB_PASSWORD = "1234567"


def get_db_connection():
    conn = psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )
    return conn


@intensity_blueprint.route("/")
def index():
    return render_template("index.html", rain=1, x=0)

UPLOAD_FOLDER = 'C:\\Users\\Sandesh Chavan\\Desktop\\FFF\\intensity\\static\\uploads'
ALLOWED_EXTENSIONS = set(['png', 'jpg', 'jpeg'])

def allowed_img(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@intensity_blueprint.route("/", methods=['POST'])
def predict():
    img_date = request.form.get("image_date")
    img_time = request.form.get("image_time")
    latitude = request.form.get("latitude")
    longitude = request.form.get("longitude")
    imagefile = request.files['imagefile']

    if imagefile and allowed_img(imagefile.filename):
        filename = secure_filename(imagefile.filename)
        image_path = os.path.join(UPLOAD_FOLDER, filename)
        imagefile.save(image_path)

        image = cv2.imread(image_path)
        image = np.array(image)
        totensor = transforms.ToTensor()
        image = totensor(image)
        resize = transforms.Resize(size=(250, 250))
        image = resize(image)
        image = image.unsqueeze(0)
        predicted_intensity = torch.round(model(image)).item()

        r = 100
        if predicted_intensity >= 0 and predicted_intensity <= 30:
            r = 50
        elif predicted_intensity <= 50:
            r = 70
        elif predicted_intensity <= 70:
            r = 80
        elif predicted_intensity <= 100:
            r = 90

        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO insat_data("Capture Date", "Capture Time", "Latitude", "Longitude", "Predicted Intensity", "Image File")
                    VALUES (%s, %s, %s, %s, %s, %s);
                """, (img_date, img_time, latitude, longitude, str(predicted_intensity), filename))
                conn.commit()
        finally:
            conn.close()

        return render_template('index.html', prediction=predicted_intensity, filename=filename, rain=r, x=1)
    else:
        flash('Allowed image types are jpg, jpeg, png')
        return redirect(request.url)


@intensity_blueprint.route('/<filename>')
def display_image(filename):
    return render_template('image.html', filename=filename)


@intensity_blueprint.route("/archive")
def archive():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM insat_data
            ORDER BY "Capture Date" DESC, "Capture Time" DESC
            LIMIT 20;
        """)
        records = cursor.fetchall()

        arranged_records = []
        for row in records:
            lat = row[2]
            long = row[3]
            predicted_intensity = row[4]
            image_filename = row[5]
            capture_date = row[0]
            capture_time = row[1]

            record = dict(lat=lat, long=long, predicted_intensity=predicted_intensity,
                          image_filename=image_filename, capture_date=capture_date, capture_time=capture_time)
            arranged_records.append(record)

        return render_template('archive.html', items=arranged_records)
    finally:
        cursor.close()
        conn.close()