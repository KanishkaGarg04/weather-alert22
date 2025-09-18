async function checkWeather() {
  const city = document.getElementById("cityInput").value;
  
  const res = await fetch("/check_weather", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ city })
  });

  const data = await res.json();

  const resultDiv = document.getElementById("result");
  resultDiv.classList.remove("hidden");

  if (data.error) {
    resultDiv.innerHTML = "<p style='color:red;'>Error: " + data.error + "</p>";
    return;
  }

  document.getElementById("cityName").innerText = "🌍 " + data.city;
  document.getElementById("condition").innerText = data.weather;
  document.getElementById("temperature").innerText = data.temp;
  document.getElementById("risk").innerText = data.risk;
  document.getElementById("message").innerText = data.message;

  if (data.email_sent) {
    document.getElementById("emailStatus").innerText = "📩 Email Alert Sent!";
    document.getElementById("emailStatus").style.color = "green";
  } else {
    document.getElementById("emailStatus").innerText = "✅ No alert needed.";
    document.getElementById("emailStatus").style.color = "blue";
  }
}