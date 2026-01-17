const API = "http://127.0.0.1:8000";

const aqiA = document.getElementById("aqiA");
const aqiB = document.getElementById("aqiB");
const statusA = document.getElementById("statusA");
const statusB = document.getElementById("statusB");
const barA = document.getElementById("barA");
const barB = document.getElementById("barB");

async function loadCities() {
  const res = await fetch(API + "/cities");
  const cities = await res.json();
  const select = document.getElementById("city");

  cities.forEach(c => {
    const opt = document.createElement("option");
    opt.value = c;
    opt.text = c;
    select.appendChild(opt);
  });
}

function colorFor(bucket) {
  return {
    "Good":"good",
    "Satisfactory":"satisfactory",
    "Moderate":"moderate",
    "Poor":"poor",
    "Very Poor":"very-poor",
    "Severe":"severe"
  }[bucket];
}

async function predict() {
  const data = {
    city: city.value,
    pm25: pm25.value,
    pm10: pm10.value,
    no: 20, no2: no2.value, nox: 40,
    nh3: 10, co: co.value, so2: 12,
    o3: 15, benzene: 1, toluene: 1, xylene: 1
  };

  const res = await fetch(API + "/predict", {
    method: "POST",
    headers: {"Content-Type":"application/json"},
    body: JSON.stringify(data)
  });

  const out = await res.json();

  // Model A
  aqiA.innerText = out.modelA.aqi;
  statusA.innerText = out.modelA.bucket;
  statusA.className = "status " + colorFor(out.modelA.bucket);
  barA.style.width = (out.modelA.aqi / 5) + "%";
  barA.className = "bar " + colorFor(out.modelA.bucket);

  // Model B
  aqiB.innerText = out.modelB.aqi;
  statusB.innerText = out.modelB.bucket;
  statusB.className = "status " + colorFor(out.modelB.bucket);
  barB.style.width = (out.modelB.aqi / 5) + "%";
  barB.className = "bar " + colorFor(out.modelB.bucket);

  document.getElementById("time").innerText = new Date().toLocaleString();
}

loadCities();
