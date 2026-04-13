import httpx

answer = """@app.post("/submit")
def submit(name: str, age: int):
    return {"status": "ok", "message": "User registered"}"""

payload = {
    "email": "23f2005444@ds.study.iitm.ac.in",
    "secret": "tds_project2_secret",
    "url": "https://tds-llm-analysis.s-anand.net/project2-reevals-22?email=23f2005444%40ds.study.iitm.ac.in",
    "answer": answer
}

r = httpx.post("https://tds-llm-analysis.s-anand.net/submit", json=payload)
print(r.json())
