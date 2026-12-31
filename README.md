InvGen
======

A lightweight, zero-dependency Python & LaTeX CLI tool to generate clean, itemized PDF invoices tailored for Indian freelancers billing below the GST threshold.

---

Features
--------

-	**CSV Line Items:** Read services, quantities/hours, and rates from a simple `data/items.csv` file.
-	**JSON Preset Config + Interactive Fallback:** Pre-fill repeat client details and payment terms via `data/invoice.json` while interactively prompting for any omitted fields.
-	**Flexible Payment Terms:** Supports `Immediate`, `Net 15`, `Net 30`, custom `Net X` days (automatically computing the due date), or a custom due date (`As per Receipt`).
-	**Indian Currency Formatting:** Automatic lakh/crore comma formatting (`1,25,000.00`) and conversion to Indian Rupees in words.
-	**Collision-Free Invoice IDs:** Generates year-prefixed hex invoice numbers (e.g., `INV-YYYY-XXXX`).
-	**UPI QR & Bank Details:** Supports embedding a static UPI QR code alongside NEFT/IMPS bank details and a digital signature.
-	**Clean Build Pipeline:** Isolates temporary LaTeX build artifacts in `build/` and outputs finished PDFs to `output/`.

---

Setup & Usage
-------------

1.	**Prerequisites:** Ensure Python 3.10+ and a LaTeX distribution (`pdflatex` via TeX Live or MiKTeX) are installed.
2.	**Configure Profile:** Copy `data/profile.example.json` to `data/profile.json` and fill in your personal details (PAN, bank account, IFSC, UPI ID).
3.	**Configure Invoice Presets (Optional):** Copy `data/invoice.example.json` to `data/invoice.json` to pre-fill client details and payment terms. Any missing or empty fields will be prompted automatically.
4.	**Add Assets (Optional):** Place your signature (`sign.jpg`) and cropped UPI QR code (`upi_qr.png`) inside `assets/`.
5.	**Edit Line Items:** Copy `data/items.example.csv` to `data/items.csv` and update it with your service descriptions, quantities, and rates.
6.	**Generate Invoice:**

	```bash
	python main.py
	```

	Or pass custom config/items paths via CLI flags:

	```bash
	python main.py -c data/invoice.json -i data/items.csv
	```

---

### LICENSE

This project is licensed under the [GNU GPLv3.0 License](./LICENSE) - see the [license](./LICENSE) file for details.

---

<small><small>

### Disclaimer

**Not Legal, Tax, or Financial Advice:** This software and its default invoice template are provided for educational and convenience purposes only and do not constitute legal, accounting, or tax advice.

The default GST exemption declaration included in the template applies specifically to Indian service providers whose aggregate annual turnover falls below the mandatory registration threshold under the CGST Act, 2017 (currently ₹20 lakh for most states). Tax laws, TDS thresholds, and invoicing requirements vary depending on your business structure, turnover, location, and client type. Always consult a qualified Chartered Accountant (CA) or tax professional to verify compliance for your specific situation.

**Privacy & Security:** Never commit `data/profile.json`, `data/invoice.json`, `data/items.csv`, `assets/sign.jpg`, `assets/upi_qr.png`, or generated `output/*.pdf` files containing personal financial or tax identifiers (such as PAN or bank account numbers) to a public repository.

</small></small>
