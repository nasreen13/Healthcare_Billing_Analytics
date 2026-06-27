import subprocess
import sys

print("=" * 60)
print("HEALTHCARE BILLING ANALYTICS PLATFORM")
print("ETL PIPELINE STARTED")
print("=" * 60)

scripts = [
    ("Extract & Landing Load", "transform.generic_loader"),
    ("Landing to Raw", "transform.landing_to_raw"),
    ("Load Dimensions", "transform.load_dimensions"),
    ("Load Fact Table", "transform.load_fact")
]

for step_name, module in scripts:

    print(f"\n{'=' * 60}")
    print(f"Running : {step_name}")
    print(f"{'=' * 60}")

    result = subprocess.run(
        [sys.executable, "-m", module]
    )

    if result.returncode != 0:
        print(f"\n❌ {step_name} Failed")
        exit()

    print(f"✅ {step_name} Completed")

print("\n" + "=" * 60)
print("ETL PIPELINE COMPLETED SUCCESSFULLY")
print("=" * 60)