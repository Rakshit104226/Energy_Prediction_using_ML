"""Turn the raw survey export into an anonymized data set.
Usage: python prepare_data.py <raw_survey.xlsx>
The raw file holds organization names, so keep it private."""
import re, sys
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

raw = pd.read_excel(sys.argv[1], sheet_name=0)

def col(start):
    return next(c for c in raw.columns if c.startswith(start))

def number(v):                       # "500/per day" -> 500
    m = re.search(r"\d+(\.\d+)?", str(v).replace(",", ""))
    return float(m.group()) if m else None

def text(v):
    return str(v).strip() if pd.notna(v) else "Not answered"

# Only the columns listed here are copied. Names, timestamps and free text are left out.
d = pd.DataFrame({
    "org_id": [f"ORG{i:02d}" for i in range(1, len(raw) + 1)],
    "sector": raw[col("2.")].str.strip(),
    "employees": raw[col("3.")],
    "managers": raw[col("Employees in managerial")],
    "customers_per_day": raw[col("4.")].map(number),
    "electricity_kwh_month": raw[col("5.")],
    "electricity_bill_tk_month": raw[col("6.")],
    "internal_audit": raw[col("17.")].map(text),
    "external_audit": raw[col("19.")].map(text),
    "saving_practice": raw[col("24.")].map(text),
    "energy_situation": raw[col("26.")].map(text),
    "efficiency_plan": raw[col("31.")].map(text),
    "new_technology_plan": raw[col("33.")].map(text),
    "knows_govt_incentive": raw[col("25.")].map(text),
})
rate = d.electricity_bill_tk_month / d.electricity_kwh_month
d["check_flag"] = ["Check: unusual Tk per kWh" if r > 30 else "OK" for r in rate]

wb = Workbook()
def sheet(ws, header, rows, widths):
    ws.append(header)
    for r in rows:
        ws.append(r)
    for row in ws.iter_rows():
        for c in row:
            c.font = Font(name="Arial", size=10)
    for c in ws[1]:
        c.font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F4E78")
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for letter, w in zip("ABCDEFGHIJKLMNOPQ", widths):
        ws.column_dimensions[letter].width = w
    ws.freeze_panes = "B2"

ws = wb.active; ws.title = "Clean_Data"
n = len(d) + 1
rows = d.astype(object).where(d.notna(), None).values.tolist()
for i, r in enumerate(rows, 2):
    r.append(f"=G{i}/F{i}")
sheet(ws, list(d.columns) + ["tk_per_kwh"], rows, [9,18,11,10,13,14,15,11,11,11,14,11,13,13,26,11])
for i in range(2, n + 1):
    ws[f"P{i}"].number_format = "0.00"
    ws[f"F{i}"].number_format = ws[f"G{i}"].number_format = "#,##0"
ws.auto_filter.ref = f"A1:P{n}"

s = wb.create_sheet("Sector_Summary")
rng = lambda c: f"Clean_Data!${c}$2:${c}${n}"
sectors = sorted(d.sector.unique())
rows = [[x, f'=COUNTIF({rng("B")},A{i})', f'=AVERAGEIF({rng("B")},A{i},{rng("C")})',
         f'=AVERAGEIF({rng("B")},A{i},{rng("F")})', f'=AVERAGEIF({rng("B")},A{i},{rng("G")})',
         f'=SUMIF({rng("B")},A{i},{rng("G")})/SUM({rng("G")})'] for i, x in enumerate(sectors, 2)]
sheet(s, ["Sector","Organizations","Average employees","Average kWh per month","Average bill (Tk) per month","Share of all bills"], rows, [20,15,18,22,26,18])
for i in range(2, len(sectors) + 2):
    for c, f in zip("CDEF", ["#,##0", "#,##0", "#,##0", "0.0%"]):
        s[f"{c}{i}"].number_format = f

g = wb.create_sheet("Data_Dictionary")
sheet(g, ["Column", "Meaning"], [
    ["org_id", "Anonymous code that replaces the organization name"],
    ["sector", "Type of service organization"],
    ["employees / managers", "Total employees / employees at managerial level"],
    ["customers_per_day", "Customers or patients served per day (text removed from numbers)"],
    ["electricity_kwh_month", "Reported electricity use per month. The survey allows KW/MW; kWh is assumed"],
    ["electricity_bill_tk_month", "Reported average monthly electricity bill in Taka"],
    ["audit, practice, plan columns", "Survey answers; blank answers are 'Not answered'"],
    ["check_flag", "Marks records above Tk 30 per kWh (a screening limit chosen for this project)"],
    ["tk_per_kwh", "Bill divided by consumption"]], [32, 85])
wb.save("sylhet_service_energy_data.xlsx")
