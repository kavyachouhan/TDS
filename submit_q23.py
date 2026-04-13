import httpx
import math

# Data from the JSON
forecast = [100.5, 110.3, 105.8, 115.2, 120.1]
actual = [102.0, 108.5, 107.2, 118.0, 119.5]

# Calculate RMSE
squared_errors = [(f - a) ** 2 for f, a in zip(forecast, actual)]
mse = sum(squared_errors) / len(squared_errors)
rmse = math.sqrt(mse)
rmse_rounded = round(rmse, 2)

print(f"RMSE: {rmse_rounded}")

payload = {
    "email": "23f2005444@ds.study.iitm.ac.in",
    "secret": "tds_project2_secret",
    "url": "https://tds-llm-analysis.s-anand.net/project2-reevals-23?email=23f2005444%40ds.study.iitm.ac.in&id=95562",
    "answer": rmse_rounded
}

r = httpx.post("https://tds-llm-analysis.s-anand.net/submit", json=payload)
print(r.json())
