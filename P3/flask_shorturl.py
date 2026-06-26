import string
import random
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
app.secret_key = 'supersecretkey'

url_mapping = {

}

def generate_short_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

@app.route("/", methods=["GET", "POST"])
def url_shortener():
    if request.method == "POST":
        original_url = request.form.get("url")
        if original_url:
            if not original_url.startswith(("http://", "https://")):
                original_url = "http://" + original_url
            short_code = generate_short_code()
            while short_code in url_mapping:
                short_code = generate_short_code()
            url_mapping[short_code] = original_url
        return redirect(url_for('url_shortener'))
    return render_template("shortener.html", url_mapping=url_mapping)

@app.route("/s/<short_code>")
def redirect_to_url(short_code):
    original_url = url_mapping.get(short_code)
    if original_url:
        return redirect(original_url)
    return "URL tidak ditemukan", 404

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5001, debug=True)
