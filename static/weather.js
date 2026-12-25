// The visitor's browser asks Open-Meteo directly. Requests from our host were refused
// because its shared internet address had used up the free allowance.
const GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search";
const FORECAST_URL = "https://api.open-meteo.com/v1/forecast";
const TIMEOUT_MS = 10000;
const CURRENT_FIELDS = [
  "temperature_2m",
  "relative_humidity_2m",
  "apparent_temperature",
  "precipitation",
  "weather_code",
  "wind_speed_10m",
];

const CONDITIONS = {
  0: ["Clear sky", "☀️"],
  1: ["Mainly clear", "🌤️"],
  2: ["Partly cloudy", "⛅"],
  3: ["Overcast", "☁️"],
  45: ["Fog", "🌫️"],
  48: ["Depositing rime fog", "🌫️"],
  51: ["Light drizzle", "🌦️"],
  53: ["Drizzle", "🌦️"],
  55: ["Heavy drizzle", "🌧️"],
  56: ["Freezing drizzle", "🌧️"],
  57: ["Heavy freezing drizzle", "🌧️"],
  61: ["Light rain", "🌦️"],
  63: ["Rain", "🌧️"],
  65: ["Heavy rain", "🌧️"],
  66: ["Freezing rain", "🌧️"],
  67: ["Heavy freezing rain", "🌧️"],
  71: ["Light snow", "🌨️"],
  73: ["Snow", "🌨️"],
  75: ["Heavy snow", "❄️"],
  77: ["Snow grains", "❄️"],
  80: ["Light rain showers", "🌦️"],
  81: ["Rain showers", "🌧️"],
  82: ["Heavy rain showers", "🌧️"],
  85: ["Snow showers", "🌨️"],
  86: ["Heavy snow showers", "❄️"],
  95: ["Thunderstorm", "⛈️"],
  96: ["Thunderstorm with hail", "⛈️"],
  99: ["Thunderstorm with heavy hail", "⛈️"],
};

const MESSAGES = {
  empty: "Enter a city to see its weather.",
  limit: "The free weather service has reached its usage limit. Please try again later.",
  unavailable: "Weather data is temporarily unavailable. Please try again shortly.",
};

const form = document.querySelector("[data-weather-form]");
const input = form.elements.city;
const button = form.querySelector("button");
const errorMessage = document.querySelector("[data-weather-error]");
const status = document.querySelector("[data-weather-status]");
const statusText = status.querySelector("p");
const result = document.querySelector("[data-weather-result]");
const cardTemplate = document.querySelector("#weather-card");
const idleText = statusText.textContent;
let activeRequest = null;

async function fetchJson(url, params, signal) {
  const response = await fetch(`${url}?${new URLSearchParams(params)}`, { signal });
  if (!response.ok) {
    throw Object.assign(new Error(`HTTP ${response.status}`), { status: response.status });
  }
  return response.json();
}

async function getWeather(city, signal) {
  const places = await fetchJson(
    GEOCODING_URL,
    { name: city, count: 1, language: "en", format: "json" },
    signal,
  );
  const place = places.results?.[0];
  if (!place) return null;

  const { current } = await fetchJson(
    FORECAST_URL,
    {
      latitude: place.latitude,
      longitude: place.longitude,
      current: CURRENT_FIELDS.join(","),
      timezone: "auto",
    },
    signal,
  );
  if (!current?.time || !CURRENT_FIELDS.every((field) => Number.isFinite(current[field]))) {
    throw new Error("Incomplete weather data");
  }

  const [condition, icon] = CONDITIONS[current.weather_code] ?? ["Current conditions", "🌡️"];
  return {
    city: [place.name, place.admin1, place.country].filter(Boolean).join(", "),
    local_time: current.time,
    temperature: Math.round(current.temperature_2m),
    feels_like: Math.round(current.apparent_temperature),
    humidity: Math.round(current.relative_humidity_2m),
    wind_speed: Math.round(current.wind_speed_10m),
    precipitation: current.precipitation,
    condition,
    icon,
  };
}

function show({ weather = null, error = "", loading = false }) {
  errorMessage.textContent = error;
  errorMessage.hidden = !error;
  status.hidden = Boolean(weather);
  statusText.textContent = loading ? "Checking the sky…" : idleText;
  button.setAttribute("aria-busy", String(loading));
  result.replaceChildren();
  if (!weather) return;

  const card = cardTemplate.content.cloneNode(true);
  card.querySelectorAll("[data-field]").forEach((element) => {
    element.textContent = weather[element.dataset.field];
  });
  card.querySelector(".weather-card").setAttribute("aria-label", `Current weather for ${weather.city}`);
  card.querySelector(".condition-icon").setAttribute("aria-label", weather.condition);
  result.append(card);
}

async function search(city) {
  activeRequest?.abort();
  if (!city) {
    show({ error: MESSAGES.empty });
    return;
  }

  const request = new AbortController();
  activeRequest = request;
  const timeout = setTimeout(() => request.abort(), TIMEOUT_MS);
  show({ loading: true });

  let outcome;
  try {
    const weather = await getWeather(city, request.signal);
    outcome = weather
      ? { weather }
      : { error: `We couldn't find “${city}”. Check the spelling and try again.` };
  } catch (error) {
    console.warn("Weather request failed:", error);
    outcome = { error: error.status === 429 ? MESSAGES.limit : MESSAGES.unavailable };
  } finally {
    clearTimeout(timeout);
  }
  // A newer search may have started while this one was waiting.
  if (activeRequest === request) show(outcome);
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const city = input.value.trim();
  const url = new URL(form.action);
  if (city) url.searchParams.set("city", city);
  history.replaceState(null, "", url);
  search(city);
});

// Links such as /weather?city=London open with the result showing.
const linkedCity = new URLSearchParams(location.search).get("city")?.trim().slice(0, 100);
if (linkedCity) {
  input.value = linkedCity;
  search(linkedCity);
}
