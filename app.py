from flask import Flask, render_template
from intensity.routes import intensity_blueprint
from track.routes import track_blueprint

app = Flask(__name__)
app.secret_key = "trailblazers"  # <-- Move the secret key setup here

# Register Blueprints
app.register_blueprint(intensity_blueprint, url_prefix='/intensity')
app.register_blueprint(track_blueprint, url_prefix='/track')

# Landing page
@app.route("/")
def home():
    return render_template("home.html")

if __name__ == "__main__":
    app.run(debug=True)
