
import importlib.util

spec = importlib.util.spec_from_file_location(
    "analytics",
    "15_analytics.py"
)

analytics = importlib.util.module_from_spec(spec)
spec.loader.exec_module(analytics)

calculate_kpis = analytics.calculate_kpis
format_kpi_results = analytics.format_kpi_results


sample_data = {
    "clicks": 500,
    "impressions": 10000,
    "ad_spend": 2500,
    "conversions": 50,
    "attributed_revenue": 10000,
    "engagements": 1200,
    "reach": 8000,
    "qualified_leads": 30,
    "landing_page_sessions": 300,
    "reach": 8000,
    "qualified_leads": 30,
    "landing_page_sessions": 300
}

results = calculate_kpis(sample_data)

print("KPI CALCULATION TEST")
print("--------------------")

for name, details in results.items():
    print(f"{name}: {details['value']} {details['unit']}")

print("\nFORMATTED RESULTS")
print("-----------------")

for name, value in format_kpi_results(results).items():
    print(f"{name}: {value}")


assert results["CTR"]["value"] == 5.0
assert results["CPC"]["value"] == 5.0
assert results["Conversion Rate"]["value"] == 10.0
assert results["CPA"]["value"] == 50.0
assert results["ROAS"]["value"] == 4.0
assert results["Engagement Rate"]["value"] == 15.0
assert results["Lead Rate"]["value"] == 10.0

zero_click_data = sample_data.copy()
zero_click_data["clicks"] = 0
zero_results = calculate_kpis(zero_click_data)

assert zero_results["CPC"]["value"] is None
assert zero_results["Conversion Rate"]["value"] is None

zero_spend_data = sample_data.copy()
zero_spend_data["ad_spend"] = 0
zero_spend_results = calculate_kpis(zero_spend_data)

assert zero_spend_results["ROAS"]["value"] is None

negative_data = sample_data.copy()
negative_data["clicks"] = -10

try:
    calculate_kpis(negative_data)
    raise AssertionError("Negative values should be rejected.")
except ValueError:
    pass

print("\nALL KPI TESTS PASSED")
