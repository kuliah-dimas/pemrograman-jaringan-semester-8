from flask import Flask, render_template, send_from_directory
import os

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/download')
def download_video():
    video_dir = os.path.join(app.root_path, 'static', 'video')
    return send_from_directory(video_dir, 'bla.mp4', as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True, port=5000)

