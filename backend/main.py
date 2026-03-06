from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import pandas as pd
import io
import os
from typing import List
import secrets
from pathlib import Path

app = FastAPI(title="AGM Battery Test Analytics")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

VALID_TOKENS: set = set()
APP_PASSWORD = os.environ.get("APP_PASSWORD", "battery2024")

@app.post("/api/login")
async def login(password: str = Form(...)):
    if password != APP_PASSWORD:
        raise HTTPException(status_code=401, detail="Invalid password")
    token = secrets.token_hex(32)
    VALID_TOKENS.add(token)
    return {"token": token}

def verify_token(token: str):
    if not token or token not in VALID_TOKENS:
        raise HTTPException(status_code=401, detail="Unauthorized")

TEST_VALUE_COLS = ["HRDTestValue", "HRDCTestValue", "OCVTestValue", "IRTestValue"]

def clean_test_value(series):
    return (
        series.astype(str)
        .str.replace(r"[^\d.\-]", "", regex=True)
        .replace("", pd.NA)
        .astype(float)
    )

def load_and_process(files_bytes):
    frames = []
    for name, data in files_bytes:
        buf = io.BytesIO(data)
        df = pd.read_csv(buf) if name.lower().endswith(".csv") else pd.read_excel(buf)
        frames.append(df)

    df = pd.concat(frames, ignore_index=True)
    df = df[df["SAPCode"].astype(str).str.contains("AGM", case=False, na=False)]
    df["TestDate"] = pd.to_datetime(df["TestDate"], dayfirst=True, errors="coerce")
    df["TestResult"] = df["TestResult"].astype(str)

    for col in TEST_VALUE_COLS:
        if col in df.columns:
            df[col] = clean_test_value(df[col])

    df["Failed"] = df["TestResult"].str.upper() != "PASS"
    return df

@app.post("/api/analyze")
async def analyze(files: List[UploadFile] = File(...), token: str = Form(...)):
    verify_token(token)

    files_bytes = [(f.filename, await f.read()) for f in files]
    df = load_and_process(files_bytes)

    present_cols = [c for c in TEST_VALUE_COLS if c in df.columns]
    stats_raw = df[present_cols].agg(["min", "max", "mean"]).round(3)
    stats = {col: stats_raw[col].to_dict() for col in stats_raw.columns}

    daily = df.groupby(df["TestDate"].dt.strftime("%Y-%m-%d")).agg(
        total=("BSerialNo", "count"), failed=("Failed", "sum")
    ).reset_index().rename(columns={"TestDate": "date"})

    sap_sum = df.groupby("SAPCode").agg(
        TotalTested=("BSerialNo", "count"), FailedCount=("Failed", "sum")
    ).reset_index()
    sap_sum["FailedPct"] = (sap_sum["FailedCount"] / sap_sum["TotalTested"] * 100).round(2)

    reasons = (
        df[df["Failed"]].groupby("TestResult").size()
        .reset_index(name="count").rename(columns={"TestResult": "reason"})
    )

    dup_cols = [c for c in ["BSerialNo","TestDate","OCVTestValue","IRTestValue","HRDCTestValue","HRDTestValue"] if c in df.columns]
    dup = df[df.duplicated("BSerialNo", keep=False)].sort_values(["BSerialNo","TestDate"])[dup_cols].copy()
    dup["TestDate"] = dup["TestDate"].astype(str)

    fail_cols = [c for c in ["BSerialNo","SAPCode","TestDate","OCVTestValue","IRTestValue","HRDCTestValue","HRDTestValue","TestResult"] if c in df.columns]
    failed_out = df[df["Failed"]][fail_cols].copy()
    failed_out["TestDate"] = failed_out["TestDate"].astype(str)

    return {
        "summary": {
            "total_records": int(len(df)),
            "unique_batteries": int(df["BSerialNo"].nunique()),
            "total_failed": int(df["Failed"].sum()),
            "failure_pct": round(float(df["Failed"].mean()) * 100, 2),
        },
        "stats": stats,
        "sap_codes": sorted(df["SAPCode"].dropna().unique().tolist()),
        "daily": daily.to_dict(orient="records"),
        "sap_summary": sap_sum.to_dict(orient="records"),
        "failure_reasons": reasons.to_dict(orient="records"),
        "duplicates": dup.to_dict(orient="records"),
        "failed_batteries": failed_out.to_dict(orient="records"),
    }

@app.get("/api/health")
async def health():
    return {"status": "ok"}

# Serve frontend
FRONTEND = Path(__file__).parent.parent / "frontend"

@app.get("/")
async def serve_index():
    return FileResponse(FRONTEND / "index.html")
