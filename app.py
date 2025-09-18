from flask import Flask, render_template, request, jsonify
from weatheralert import fetch_weather, build_prompt, analyze_with_openai, parse_ai_response, send_email
import os
from dotenv import load_dotenv

load_dotenv()
CITY = os.getenv("CITY", "Ghaghra")

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html", city=CITY)

@app.route("/check_weather", methods=["POST"])
def check_weather():
    data = request.get_json()
    city = data.get("city", CITY)

    try:
        # Fetch weather
        weather = fetch_weather(city)
        prompt = build_prompt(weather)
        ai_text = analyze_with_openai(prompt)
        risk, score, message = parse_ai_response(ai_text)

        result = {
            "city": city,
            "weather": weather.get("weather", [{}])[0].get("description", ""),
            "temp": weather.get("main", {}).get("temp", ""),
            "risk": risk,
            "score": score,
            "message": message
        }

        # Send alert only if dangerous
        if risk == "HIGH" or score > 0.6:
            subject = f"Weather ALERT for {city}: {risk} (score {score:.2f})"
            body = f"AI Alert for {city}\n\nRisk: {risk}\nScore: {score}\nMessage: {message}"
            send_email(subject, body)
            result["email_sent"] = True
        else:
            result["email_sent"] = False

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)