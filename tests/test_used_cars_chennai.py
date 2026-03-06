def test_task2_used_cars_chennai(driver, home, used_cars):
    print("\n=== Task‑2: Used Cars → Chennai → Popular Models ===")

    home.open_home()

    used_cars.open_used_cars_from_home()
    used_cars.enter_city_and_select_first("Chennai")
    models = used_cars.collect_popular_models()

    out = used_cars.save_models_to_csv(models)

    print("Total Models:", len(models))
    print("Saved:", out)
    
    assert len(models) > 0



""" 
This test opens the home page, navigates to the **Used Cars** section, 
sets the city to **Chennai**, and scrapes the **Popular Models** list. 
It then saves the models to a CSV file and prints the total count along with the saved file path.

"""