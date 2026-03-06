def test_task1_upcoming_honda_bikes(driver, home, upcoming_bikes):
    print("\n=== Task‑1: Upcoming Honda Bikes ≤ 5 Lakhs ===")

    home.open_home()
    home.go_to_upcoming_bikes()

    upcoming_bikes.click_under_5_lakh_if_present()
    upcoming_bikes.go_to_brand("Honda")

    from pages.brand_page import BrandPage
    brand = BrandPage(driver)
    brand.wait_for_upcoming_header()

    rows = brand.extract_upcoming_bikes()
    out = brand.save_to_csv(rows)

    print("Total:", len(rows))
    print("Saved:", out)

    assert len(rows) > 0, "No upcoming Honda bikes found."

"""
This test opens the site, navigates to Upcoming Bikes, optionally clicks “Under 5 Lakh”, 
and then navigates to the Honda brand page via the carousel. 
It scrapes the upcoming Honda bikes (name, price, expected launch), 
saves them to a CSV, and prints the total count and file path.

"""