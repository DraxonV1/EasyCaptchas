from easycaptchas import CaptchaSolver, testsolvers


def main():
    print(">>> Running Configuration Check...")
    testsolvers()
    print("\n>>> Running Solve Test...")

    # Dummy details for a test
    sitekey = "a9b5fb07-92ff-493f-86fe-352a2803b3df"  # Discord hCaptcha sitekey
    siteurl = "https://discord.com"
    captcha_details = {
        "rqdata": "DUMMY_RQDATA_FOR_TESTING_PURPOSES_ONLY_XYZAABBCC1234567890"
    }
    # hCaptcha will not work with DeathByCaptcha, test with reCAPTCHA instead:
    # sitekey = "6LdKlZEpAAAAAAOQjzC2v_d36tWxCl6dWsozdSy9"  # reCAPTCHA demo sitekey
    # siteurl = "https://recaptcha-demo.appspot.com/recaptcha-v3-request-scores.php"
    # captcha_details = {
    #     "type": 5,
    #     "action": "examples/v3scores",
    #     "min_score": 0.3
    # }

    # Initialize solver with empty config to force env var / file lookup
    # or you can pass keys here directly for testing:
    # config = {"onyx_key": "...", "default": "onyx"}
    solver = CaptchaSolver()

    print(f"Target: {siteurl}")
    print(f"Solvers loaded: {[name for name, _ in solver.solvers]}")

    if not solver.solvers:
        print("!! No solvers configured. Please set ONYX_API_KEY, VOID_API_KEY, TEAMAI_API_KEY, or DBC_API_KEY in environment or .env file.")
        return

    result = solver.solve(sitekey, siteurl, captcha_details)

    if result["success"]:
        print("\n[SUCCESS]")
        print(f"Solver: {result.get('solver', "")}")
        print(f"Token: {result.get('token', [])[:50]}...")
    else:
        print("\n[FAILURE]")
        print(f"Error: {result.get('pretty_error')}")
        if result.get("detail"):
            print(f"Details: {result.get('detail')}")


if __name__ == "__main__":
    main()
