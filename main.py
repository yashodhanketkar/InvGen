import argparse
import json
import os
import shutil
import subprocess

from lib.helper import prompt
from lib.loaders import get_data, load_items_from_csv
from lib.texformatter import escape_latex


def main():
    parser = argparse.ArgumentParser(description="Generate Freelance PDF Invoice")
    parser.add_argument(
        "-c",
        "--config",
        default="data/invoice.json",
        help="Path to optional invoice JSON file",
    )
    parser.add_argument(
        "-i", "--items", default=None, help="Path to line items CSV file"
    )
    args = parser.parse_args()

    os.makedirs("build", exist_ok=True)
    os.makedirs("output", exist_ok=True)

    with open("data/profile.json", "r", encoding="utf-8") as f:
        profile = json.load(f)

    csv_file = args.items or prompt("Path to Line Items CSV", "data/items.csv")
    line_items_tex, total_amount = load_items_from_csv(csv_file)
    dynamic_data = get_data(total_amount, config_path=args.config)

    all_vars = {**profile, **dynamic_data}

    with open("build/data.tex", "w", encoding="utf-8") as f:
        for key, value in all_vars.items():
            safe_val = escape_latex(str(value))
            f.write(f"\\newcommand{{\\{key}}}{{{safe_val}}}\n")
        f.write(f"\\newcommand{{\\lineItems}}{{{line_items_tex}}}\n")

    job_name = dynamic_data["invNum"].replace("/", "-")
    print(
        f"\nTotal calculated: INR {dynamic_data['totalAmount']}"
        f" ({dynamic_data['amountWords']})"
    )
    print(f"Compiling {job_name}.pdf...")

    result = subprocess.run(
        [
            "pdflatex",
            "-interaction=nonstopmode",
            "-output-directory=build",
            f"-jobname={job_name}",
            "invoice_template.tex",
        ],
        capture_output=True,
        text=True,
    )

    if result.returncode == 0:
        output_path = f"output/{job_name}.pdf"
        shutil.move(f"build/{job_name}.pdf", output_path)
        print(f"Success! Saved to {output_path}")
    else:
        print("LaTeX compilation failed. Check build/ logs:")
        print(result.stdout[-1000:])


if __name__ == "__main__":
    main()
