import json
import time
from enum import Enum

import httpx

from .utils import color_ok, error_payload, get_api_key


class DBCCaptchaType(Enum):
    RECAPTCHA_V2 = 4
    RECAPTCHA_V3 = 5
    RECAPTCHA_V2_ENTERPRISE = 25


class DBCSolver:
    def __init__(self, api_key=None, timeout=120, poll_interval=3):
        self.api_key = (api_key or get_api_key("DBC") or "").strip()
        self.base_url = "https://api.dbcapi.me"
        self.timeout = timeout
        self.poll_interval = poll_interval

    def solve(self, sitekey, siteurl, captcha_details, proxy=None):
        endpoint = f"{self.base_url}/api/captcha"
        captcha_details = captcha_details or {
            "type": DBCCaptchaType.RECAPTCHA_V2.value,
            "action": "",
            "min_score": 0.3
        }

        captcha_type = captcha_details.get(
            "type", DBCCaptchaType.RECAPTCHA_V2.value)

        if captcha_type == DBCCaptchaType.RECAPTCHA_V3.value:
            action = captcha_details.get("action", "")
            min_score = captcha_details.get("min_score", 0.3)
        else:
            action = None
            min_score = None

        payload = {
            "authtoken": self.api_key,
            "type": captcha_type,
            "token_params": json.dumps({
                "proxy": proxy,
                "proxytype": "HTTP" if proxy else None,
                "googlekey": sitekey,
                "pageurl": siteurl,
                "action": action,
                "min_score": min_score
            })
        }

        try:
            with httpx.Client(timeout=30) as client:
                response = client.post(
                    endpoint,
                    headers={"Accept": "application/json"},
                    data=payload
                )
                result = response.json()

            captcha_id = result.get("captcha", None)

            if captcha_id is None:
                return error_payload("No Captcha ID returned by DBC", provider="DeathByCaptcha", raw_response=result)

            return self.get_task_result(captcha_id)
        except Exception as e:
            return error_payload(f"DBC Connection Error: {str(e)}", provider="DeathByCaptcha")

    def get_task_result(self, captcha_id):
        endpoint = f"{self.base_url}/api/captcha/{captcha_id}"

        start_time = time.time()
        while True:
            if time.time() - start_time > self.timeout:
                return error_payload("DBC Timeout", provider="DeathByCaptcha")

            try:
                with httpx.Client(timeout=30) as client:
                    response = client.get(
                        endpoint,
                        headers={"Accept": "application/json"}
                    )
                    result = response.json()

                text = result.get("text", "")

                if text != "":
                    if text != "?":
                        return {
                            "success": True,
                            "token": text,
                            "rqtoken": "",
                            "user_agent": "",
                            "task_id": captcha_id,
                            "message": color_ok("Solved with DBC")
                        }
                    else:
                        return error_payload("DBC non-valid solution", provider="DeathByCaptcha", raw_response=result)
                else:
                    time.sleep(self.poll_interval)
                    continue
            except Exception as e:
                return error_payload(f"DBC Result Error: {str(e)}", provider="DeathByCaptcha")

    def get_balance(self):
        endpoint = f"{self.base_url}/api/"

        try:
            with httpx.Client(timeout=10) as client:
                response = client.post(
                    endpoint,
                    headers={"Accept": "application/json"},
                    content=f"authtoken={self.api_key}"
                )
            if response.status_code == 200:
                data = response.json()
                if data.get("balance", 0.0) > 0.0:
                    return data

            return error_payload(
                "DeathByCaptcha balance check failed",
                provider="DeathByCaptcha",
                raw_response=response.text if response else None
            )
        except Exception as e:
            return error_payload(str(e), provider="DeathByCaptcha")


def solve(sitekey, siteurl, captcha_details, proxy=None, api_key=None):
    return DBCSolver(api_key).solve(sitekey, siteurl, captcha_details, proxy)
