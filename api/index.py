from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx
import os

app = FastAPI()

CLIENT_ID = os.getenv("CASHFREE_CLIENT_ID")
CLIENT_SECRET = os.getenv("CASHFREE_CLIENT_SECRET")
BASE_URL = "https://sandbox.cashfree.com/verification"

DEV = "@ONLY1_PN"

class SendOTPRequest(BaseModel):
    aadhaar_number: str

class VerifyOTPRequest(BaseModel):
    ref_id: str
    otp: str

def upper(val):
    return str(val).upper() if val else ""

@app.post("/aadhaar/send-otp")
async def send_otp(req: SendOTPRequest):
    if len(req.aadhaar_number) != 12 or not req.aadhaar_number.isdigit():
        raise HTTPException(400, "INVALID AADHAAR NUMBER FORMAT")

    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{BASE_URL}/offline-aadhaar/otp",
            headers={
                "x-client-id": CLIENT_ID,
                "x-client-secret": CLIENT_SECRET,
                "Content-Type": "application/json"
            },
            json={"aadhaar_number": req.aadhaar_number}
        )
        data = resp.json()
        if resp.status_code != 200:
            raise HTTPException(resp.status_code, upper(data.get("message", "OTP SEND FAILED")))
        return {
            "DEV": DEV,
            "REF_ID": data.get("ref_id"),
            "STATUS": upper(data.get("status")),
            "MESSAGE": upper(data.get("message"))
        }

@app.post("/aadhaar/verify-otp")
async def verify_otp(req: VerifyOTPRequest):
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{BASE_URL}/offline-aadhaar/verify",
            headers={
                "x-client-id": CLIENT_ID,
                "x-client-secret": CLIENT_SECRET,
                "Content-Type": "application/json"
            },
            json={"ref_id": req.ref_id, "otp": req.otp}
        )
        data = resp.json()
        if resp.status_code != 200:
            raise HTTPException(resp.status_code, upper(data.get("message", "OTP VERIFY FAILED")))

        return {
            "DEV": DEV,
            "STATUS": upper(data.get("status")),
            "NAME": upper(data.get("name")),
            "DOB": upper(data.get("dob")),
            "GENDER": upper(data.get("gender")),
            "ADDRESS": upper(data.get("address")),
            "CARE_OF": upper(data.get("care_of")),
            "YEAR_OF_BIRTH": upper(data.get("year_of_birth")),
            "XML_FILE": data.get("xml_file"),
            "SHARE_CODE": upper(data.get("share_code"))
        }

@app.get("/health")
async def health():
    return {"DEV": DEV, "STATUS": "OK"}