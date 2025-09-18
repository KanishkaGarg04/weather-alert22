# weather_alert.py
import requests
from openai import OpenAI
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# --- Config (hardcoded keys and emails) ---
OPENWEATHER_API_KEY = "3ca0241f70c10b7f93c2f6b07c31e00f"
OPENAI_API_KEY = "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"
SENDER_EMAIL = "gargvenu921@gmail.com"
SENDER_PASSWORD = "wkwc uudd clki vmkc"
RECEIVER_EMAIL = "kanishkagarg0410@gmail.com"
CITY = "Ghaghra"

# Create OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY)


def fetch_weather(city):
    """Fetch current weather for city from OpenWeatherMap"""
    url = "http://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": OPENWEATHER_API_KEY, "units": "metric"}
    r = requests.get(url, params=params, timeout=15)
    r.raise_for_status()
    return r.json()


def build_prompt(weather_json):
    """Build a short prompt describing the weather for the model to classify risk."""
    name = weather_json.get("name", "")
    w = weather_json.get("weather", [{}])[0].get("description", "")
    main = weather_json.get("main", {})
    wind = weather_json.get("wind", {})
    rain = weather_json.get("rain", {})
    snow = weather_json.get("snow", {})

    prompt = (
        f"Location: {name}\n"
        f"Weather: {w}\n"
        f"Temperature (C): {main.get('temp')}\n"
        f"Feels like (C): {main.get('feels_like')}\n"
        f"Humidity (%): {main.get('humidity')}\n"
        f"Pressure (hPa): {main.get('pressure')}\n"
        f"Wind speed (m/s): {wind.get('speed')}\n"
        f"Rain: {rain if rain else 'none'}\n"
        f"Snow: {snow if snow else 'none'}\n\n"
        "Task: Based on the above weather snapshot, answer in EXACTLY three lines:\n"
        "1) RISK:<LOW or MEDIUM or HIGH>\n"
        "2) SCORE:<a number between 0 and 1 where >0.6 means likely dangerous>\n"
        "3) MESSAGE:<a short alert message (1-2 sentences)>\n\n"
        "Respond only in the three-line format specified."
    )
    return prompt


def analyze_with_openai(prompt):
    """Send prompt to OpenAI to classify risk."""
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a weather alert classifier. Follow the output format exactly."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.0,
            max_tokens=200,
        )
        text = response.choices[0].message.content.strip()
        return text
    except Exception as e:
        print("OpenAI request failed:", e)
        return None


def parse_ai_response(text):
    """Parses expected 3-line response and returns risk, score (float), message."""
    if not text:
        return None, 0.0, "No AI response"

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    risk = "LOW"
    score = 0.0
    message = text

    for line in lines:
        if line.upper().startswith("RISK:"):
            risk = line.split(":", 1)[1].strip().upper()
        elif line.upper().startswith("SCORE:"):
            try:
                score = float(line.split(":", 1)[1].strip())
            except:
                score = 0.0
        elif line.upper().startswith("MESSAGE:"):
            message = line.split(":", 1)[1].strip()

    return risk, score, message


def send_email(subject, body):
    """Send email via Gmail SMTP (works with App Passwords)."""
    msg = MIMEMultipart()
    msg["From"] = "gargvenu921@gmail.com"
    msg["To"] = "kanishkagarg0410@gmail.com"
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.ehlo()
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, msg.as_string())
        print("Email sent to", RECEIVER_EMAIL)
    except Exception as e:
        print("Failed to send email:", e)


def main():
    print("Fetching weather for", CITY)
    weather = fetch_weather(CITY)
    prompt = build_prompt(weather)
    print("Prompt for AI:\n", prompt)

    ai_text = analyze_with_openai(prompt)
    print("AI raw response:\n", ai_text)

    risk, score, message = parse_ai_response(ai_text)
    print(f"Parsed -> risk={risk}, score={score}, message={message}")

    # send email if risk is HIGH or score > 0.6
    if risk == "HIGH" or score > 0.6:
        subject = f"Weather ALERT for {CITY}: {risk} (score {score:.2f})"
        body = f"AI Alert for {CITY}\n\nRisk: {risk}\nScore: {score}\nMessage: {message}\n\nWeather data snapshot:\n{weather}"
        send_email(subject, body)
    else:
        print("No alert sent (risk low or below threshold).")


if __name__ == "__main__":
    main()