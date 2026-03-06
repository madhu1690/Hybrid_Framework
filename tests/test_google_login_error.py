# tests/test_google_login_error.py
def test_task3_google_login_error(driver, home):
    from pages.auth_google_page import AuthGooglePage

    print("\n=== Task‑3: Google Login Error (Unified POM) ===")
    home.open_home()

    authg = AuthGooglePage(driver)
    error, screenshot = authg.sign_in_with_google_and_get_error("invalid_user_12345@example.com")

    print("Error:", error)
    print("Screenshot:", screenshot)
    assert error.strip() != ""

"""
This pytest test navigates to your site login, 
clicks “Continue with Google”, switches to the Google OAuth window, 
enters an invalid email, and clicks Next. 
It asserts that an error message appears and saves a screenshot for evidence, then closes the popup and returns to the main window.
"""