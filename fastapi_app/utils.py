import re


def process_doc(lx: list) -> list:
    na = "N/A"
    for x in lx:
        for field in ["ADMISSION_DATE", "DISCHARGE_DATE", "DEATH_DATE", "DELIVERY_DATE"]:
            if field in x:
                x[field] = get_date_str(x[field])

        nok_name = x.get("PATIENT_NOK_NAME", "")
        if nok_name == na:
            for f in ["NOK_STREET1", "NOK_STREET2", "NOK_CITYCODE", "NOK_POSTCODE", "NOK_OCITY", "NOK_NATIONALITY"]:
                x[f] = na
        else:
            for f in ["STREET1", "STREET2", "CITYCODE", "POSTCODE", "OCITY", "NATIONALITY"]:
                if f in x:
                    x[f"NOK_{f}"] = x[f]
        x['_id'] = str(x['_id'])
    return lx


def get_date_str(v) -> str:
    s = str(v) if v else ""
    if len(s) >= 10:
        if "/" in s:
            parts = s.split("/")
            if len(parts) == 3:
                s = f"{parts[2]}-{parts[1]}-{parts[0]}"
        s = s[:10]
    return s

def get_num(s: str) -> float:
    r = re.sub(r"[^\d.]", "", s or "")
    try:
        return float(r)
    except ValueError:
        return 0.0
