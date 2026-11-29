from dataclasses import dataclass

@dataclass
class FarmProfile:
    county: str
    land_acres: float
    expected_rainfall_mm: int  # Seasonal rainfall forecast
    has_water_harvesting: bool  # e.g., earth/sand dam, water pan, or drip kit
    uses_deep_tillage: bool     # e.g., chisel plough / ripping to retain moisture

CROPS = [
    {"name": "Sorghum", "min_rain_mm": 250, "days_to_maturity": 90, "drought_tolerant": True},
    {"name": "Pearl Millet", "min_rain_mm": 220, "days_to_maturity": 75, "drought_tolerant": True},
    {"name": "Green Grams (Ndengu)", "min_rain_mm": 250, "days_to_maturity": 65, "drought_tolerant": True},
    {"name": "Cowpeas", "min_rain_mm": 250, "days_to_maturity": 70, "drought_tolerant": True},
    {"name": "Cassava", "min_rain_mm": 300, "days_to_maturity": 240, "drought_tolerant": True},
    {"name": "Dryland Maize", "min_rain_mm": 450, "days_to_maturity": 105, "drought_tolerant": False},
]

def effective_rainfall(farm: FarmProfile) -> float:
    rain = float(farm.expected_rainfall_mm)
    if farm.uses_deep_tillage:
        rain *= 1.15  # Improved infiltration and soil moisture retention
    if farm.has_water_harvesting:
        rain += 80.0  # Supplemental water buffer
    return rain

def plan_season(farm: FarmProfile) -> dict:
    avail_rain = effective_rainfall(farm)
    suitable = [
        crop["name"] for crop in CROPS
        if avail_rain >= crop["min_rain_mm"]
    ]

    # Prioritize short-cycle & drought-tolerant crops when rainfall is low
    if avail_rain < 300:
        risk_level = "HIGH (Food Insecurity Risk)"
        action = "Focus on short-cycle drought crops (green grams, cowpeas, millet) and livestock fodder conservation."
    elif avail_rain < 420:
        risk_level = "MODERATE"
        action = "Diversify across legumes and cereals; avoid relying solely on maize."
    else:
        risk_level = "LOW-MODERATE"
        action = "Combine drought-tolerant crops with early-maturing maize and post-harvest storage."

    return {
        "county": farm.county,
        "effective_moisture_mm": round(avail_rain, 1),
        "food_risk": risk_level,
        "recommended_crops": suitable if suitable else ["Fodder / Drought-hardy Cassava with supplemental water"],
        "advisory": action,
    }

if __name__ == "__main__":
    sample_farm = FarmProfile(
        county="Kitui",
        land_acres=2.0,
        expected_rainfall_mm=240,
        has_water_harvesting=True,
        uses_deep_tillage=True,
    )
    plan = plan_season(sample_farm)
    for k, v in plan.items():
        print(f"{k}: {v}")
