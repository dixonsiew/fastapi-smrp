import json
from io import BytesIO

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from openpyxl import Workbook

from fastapi_app.config import config
from fastapi_app.utils import process_doc
from fastapi_app.database.db import get_mongo_client
from fastapi_app.middleware.jwt import get_current_user
from fastapi_app.models import ReportQueryDto, get_pager
from fastapi_app.services.report import master_pd101 as rpt
from fastapi_app.sql.sql import get_master_pd101
from fastapi_app.database.dbrs import get_dbrs
from fastapi_app.database.utils import get_data_list
from fastapi_app.routers.report.column_maps import COLUMN_MAP_PD101

router = APIRouter(prefix="/smrp/api/master-pd101", tags=["Report/MasterPD101"])


def _get_collection(cli, username: str, vt: str):
    db_name = "master_pd101"
    if vt == "1":
        db_name = "master_rh101"
    prefix = config("mongodb.prefix")
    if prefix == "prod":
        db_name += "_prod"
    db = cli[db_name]
    return db[f"__{username}__"]


def _get_db(cli, vt: str):
    db_name = "master_pd101"
    if vt == "1":
        db_name = "master_rh101"
    prefix = config("mongodb.prefix")
    if prefix == "prod":
        db_name += "_prod"
    return cli[db_name]


@router.get("/export/rpt2")
def json_rh101(datefrom: str = "", dateto: str = "", user=Depends(get_current_user)):
    username = user["username"]
    cli = get_mongo_client()
    col = _get_collection(cli, username, "1")
    ls = list(col.find({}))

    dt1 = datefrom.split("-")
    dt2 = dateto.split("-")
    ds1 = f"{dt1[2]}{dt1[1]}{dt1[0]}"
    ds2 = f"{dt2[2]}{dt2[1]}{dt2[0]}"

    forms = []
    for d in ls:
        person = {
            "refPersonTitleCode": rpt.ref_person_title_code(d),
            "fullName": str(d.get("PATIENT_NAME", "")),
            "refIdentificationTypeCode": rpt.ref_identification_type_code(d),
            "identificationNo": str(d.get("DOCUMENT_NUMBER", "")),
            "refAddressTypeCode": "C",
            "street1": str(d.get("STREET1", "")),
            "street2": str(d.get("STREET2", "")),
            "refCityCode": rpt.ref_city_code(d),
            "refPostCode": str(d.get("POSTCODE", "")),
            "refStateCode": rpt.ref_state_code(d),
            "refCountryCode": rpt.ref_citizenship_code(d),
            "refContactTypeCode": "02",
            "contactInfo": str(d.get("HOME_PHONE", "")),
        }
        nok = {
            "refPersonTitleCode": rpt.ref_person_title_code_nok(d),
            "fullName": str(d.get("PATIENT_NOK_NAME", "")),
            "refIdentificationTypeCode": rpt.ref_identification_type_code_nok(d),
            "identificationNo": str(d.get("NOK_ID", "")),
            "refAddressTypeCode": "C",
            "street1": str(d.get("NOK_STREET1", "")),
            "street2": str(d.get("NOK_STREET2", "")),
            "refCityCode": rpt.ref_city_code_nok(d),
            "refPostCode": str(d.get("NOK_POSTCODE", "")),
            "refStateCode": rpt.ref_state_code_nok(d),
            "refCountryCode": rpt.ref_citizenship_code_nok(d),
            "refContactTypeCode": "02",
            "contactInfo": str(d.get("NOK_MOBILE_PHONE", "")),
        }
        m = {
            "rn": str(d.get("ACCOUNT_NO", "")),
            "mrn": str(d.get("PRN", "")),
            "eventDate": f"{d.get('REGISTRATION_DATE', '')} {d.get('REGISTRATION_TIME', '')}:00",
            "isPoliceCase": "00",
            "internalReferral": "false",
            "refReferralSourceCode": rpt.ref_referral_source_code(d),
            "refGenderCode": rpt.ref_gender_code(d),
            "dob": str(d.get("DOB", "")),
            "refMaritalStatusCode": rpt.ref_marital_status_code(d),
            "refReligionCode": rpt.ref_religion_code(d),
            "refCitizenshipCode": rpt.ref_citizenship_code(d),
            "refEthnicCode": rpt.ref_ethnic_code(d),
            "height": _get_num(str(d.get("HEIGHT", "0"))),
            "weight": _get_num(str(d.get("WEIGHT", "0"))),
            "refForeignerOriginCountryCode": rpt.ref_foreigner_origin_country_code(d),
            "refForeignerResidenceCountryCode": rpt.ref_foreigner_residence_country_code(d),
            "refPersonCategoryCode": rpt.ref_person_category_code(d),
            "refRelationshipCode": rpt.ref_relationship_code(d),
            "totalDurationDay": "0",
            "admissionDate": f"{d.get('ADMISSION_DATE', '')} {d.get('ADMISSION_TIME', '')}:00",
            "person": person,
            "nextOfKins": nok,
        }
        forms.append(m)

    facility_code = config("facilityCode")
    filename = f"{facility_code}_{ds1}_{ds2}_RH101.json"
    data = {
        "filename": filename,
        "admissionFrom": datefrom,
        "admissionTo": dateto,
        "refServiceTypeCode": "02",
        "facilityCode": facility_code,
        "forms": forms,
    }
    jdata = json.dumps(data, indent=4)
    return Response(
        content=jdata,
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0",
            "filename": filename,
            "Content-Type": "application/json",
        },
    )


@router.get("/export/rpt1")
def json_pd101(datefrom: str = "", dateto: str = "", user=Depends(get_current_user)):
    username = user["username"]
    cli = get_mongo_client()
    col = _get_collection(cli, username, "0")
    ls = list(col.find({}))

    dt1 = datefrom.split("-")
    dt2 = dateto.split("-")
    ds1 = f"{dt1[2]}{dt1[1]}{dt1[0]}"
    ds2 = f"{dt2[2]}{dt2[1]}{dt2[0]}"

    forms = []
    for d in ls:
        person = {
            "refPersonTitleCode": rpt.ref_person_title_code(d),
            "fullName": str(d.get("PATIENT_NAME", "")),
            "refIdentificationTypeCode": rpt.ref_identification_type_code(d),
            "identificationNo": str(d.get("DOCUMENT_NUMBER", "")),
            "refAddressTypeCode": "C",
            "street1": str(d.get("STREET1", "")),
            "street2": str(d.get("STREET2", "")),
            "refCityCode": rpt.ref_city_code(d),
            "refPostCode": str(d.get("POSTCODE", "")),
            "refStateCode": rpt.ref_state_code(d),
            "refCountryCode": rpt.ref_citizenship_code(d),
            "refContactTypeCode": "02",
            "contactInfo": str(d.get("HOME_PHONE", "")),
        }
        nok = {
            "refPersonTitleCode": rpt.ref_person_title_code_nok(d),
            "fullName": str(d.get("PATIENT_NOK_NAME", "")),
            "refIdentificationTypeCode": rpt.ref_identification_type_code_nok(d),
            "identificationNo": str(d.get("NOK_ID", "")),
            "refAddressTypeCode": "C",
            "street1": str(d.get("NOK_STREET1", "")),
            "street2": str(d.get("NOK_STREET2", "")),
            "refCityCode": rpt.ref_city_code_nok(d),
            "refPostCode": str(d.get("NOK_POSTCODE", "")),
            "refStateCode": rpt.ref_state_code_nok(d),
            "refCountryCode": rpt.ref_citizenship_code_nok(d),
            "refContactTypeCode": "02",
            "contactInfo": str(d.get("NOK_MOBILE_PHONE", "")),
        }
        m = {
            "rn": str(d.get("ACCOUNT_NO", "")),
            "mrn": str(d.get("PRN", "")),
            "eventDate": f"{d.get('REGISTRATION_DATE', '')} {d.get('REGISTRATION_TIME', '')}:00",
            "isPoliceCase": "02",
            "internalReferral": "false",
            "refReferralSourceCode": rpt.ref_referral_source_code(d),
            "refGenderCode": rpt.ref_gender_code(d),
            "dob": str(d.get("DOB", "")),
            "refMaritalStatusCode": rpt.ref_marital_status_code(d),
            "refReligionCode": rpt.ref_religion_code(d),
            "refCitizenshipCode": rpt.ref_citizenship_code(d),
            "refEthnicCode": rpt.ref_ethnic_code(d),
            "height": _get_num(str(d.get("HEIGHT", "0"))),
            "weight": _get_num(str(d.get("WEIGHT", "0"))),
            "refForeignerOriginCountryCode": rpt.ref_foreigner_origin_country_code(d),
            "refForeignerResidenceCountryCode": rpt.ref_foreigner_residence_country_code(d),
            "refPersonCategoryCode": rpt.ref_person_category_code(d),
            "refRelationshipCode": rpt.ref_relationship_code(d),
            "totalDurationDay": "0",
            "refWardTransitionTypeCode": "A",
            "wardDateTime": f"{d.get('ADMISSION_DATE', '')} {d.get('ADMISSION_TIME', '')}:00",
            "wardCode": str(d.get("WARD_NO", "")),
            "refDisciplineCode": rpt.ref_discipline_code(d),
            "refSpecialityCode": rpt.ref_discipline_code(d),
            "refSubSpecialityCode": rpt.ref_discipline_code(d),
            "refWardClassCode": rpt.ref_ward_class_code(d),
            "refWardCategoryCode": "00",
            "person": person,
            "nextOfKins": nok,
        }
        forms.append(m)

    facility_code = config("facilityCode")
    filename = f"{facility_code}_{ds1}_{ds2}_PD101.json"
    data = {
        "filename": filename,
        "admissionFrom": datefrom,
        "admissionTo": dateto,
        "refServiceTypeCode": "01",
        "facilityCode": facility_code,
        "forms": forms,
    }
    jdata = json.dumps(data, indent=4)
    return Response(
        content=jdata,
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0",
            "filename": filename,
            "Content-Type": "application/json",
        },
    )


@router.get("/export/rpt1/xlsx")
def xlsx(vt: str = "0", datefrom: str = "", dateto: str = "", user=Depends(get_current_user)):
    username = user["username"]
    cli = get_mongo_client()
    col = _get_collection(cli, username, vt)
    lx = list(col.find({}))

    dt1 = datefrom.split("-")
    dt2 = dateto.split("-")
    ds1 = f"{dt1[2]}{dt1[1]}{dt1[0]}"
    ds2 = f"{dt2[2]}{dt2[1]}{dt2[0]}"
    pf = "RH101" if vt == "1" else "PD101"

    wb = Workbook()
    ws = wb.active
    ws.title = "Sheet1"
    
    # Write header
    for i, cx in enumerate(COLUMN_MAP_PD101):
        ws.cell(row=1, column=i + 1, value=cx["text"])
    
    # Write data
    for r, doc in enumerate(lx, start=2):
        for i, cx in enumerate(COLUMN_MAP_PD101):
            ws.cell(row=r, column=i + 1, value=str(doc.get(cx["field"], "")))
    
    # Auto-resize columns
    for column_cells in ws.columns:
        max_length = 0
        column_letter = column_cells[0].column_letter  # Get column letter
        for cell in column_cells:
            try:
                cell_value = str(cell.value) if cell.value is not None else ""
                max_length = max(max_length, len(cell_value))
            except Exception:
                pass
        adjusted_width = min(max_length + 2, 50)  # Limit max width to 50
        ws.column_dimensions[column_letter].width = adjusted_width

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)

    facility_code = config("facilityCode")
    filename = f"{facility_code}_{ds1}_{ds2}_{pf}.xlsx"
    return Response(
        content=buf.getvalue(),
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0",
            "filename": filename,
            "Content-Type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        },
    )


@router.get("/rpt1")
def list_rpt1(
    _page: str = "1", _limit: str = "20", vt: str = "0",
    datefrom: str = "", dateto: str = "", user=Depends(get_current_user),
):
    username = user["username"]
    cli = get_mongo_client()
    db = _get_db(cli, vt)
    col = db[f"__{username}__"]
    col2 = db[f"__{username}-q__"]

    total = col.count_documents({})
    date_from = datefrom
    date_to = dateto

    t2 = col2.count_documents({})
    if t2 > 0:
        ld = list(col2.find({}))
        date_from = str(ld[0].get("datefrom", datefrom))
        date_to = str(ld[0].get("dateto", dateto))

    pg = get_pager(int(total), _page, _limit)
    ls = list(col.find({}).skip(pg.get_lower_bound()).limit(pg.page_size))

    return {
        "columnmaps": COLUMN_MAP_PD101,
        "total_count": total,
        "total_page": pg.get_total_pages(),
        "page": pg.page_num,
        "data": process_doc(ls),
        "datefrom": date_from,
        "dateto": date_to,
    }


@router.post("/rpt1")
def search_list_rpt1(data: ReportQueryDto, user=Depends(get_current_user)):
    username = user["username"]
    md = _query_and_save(data, username)
    return md


@router.get("/rpt1/{item_id}")
def edit_rpt1(item_id: str, vt: str = "0", user=Depends(get_current_user)):
    username = user["username"]
    cli = get_mongo_client()
    col = _get_collection(cli, username, vt)
    from bson import ObjectId
    doc = col.find_one({"_id": ObjectId(item_id)})
    if doc is None:
        raise HTTPException(status_code=404, detail="Record not found")
    doc["_id"] = str(doc["_id"])
    return doc


@router.put("/rpt1/{item_id}")
def update_rpt1(item_id: str, data: dict, vt: str = "0", user=Depends(get_current_user)):
    username = user["username"]
    cli = get_mongo_client()
    col = _get_collection(cli, username, vt)
    from bson import ObjectId
    col.update_one({"_id": ObjectId(item_id)}, {"$set": data})
    return {"success": 1}


def _query_and_save(data: ReportQueryDto, username: str) -> dict:
    page = data._page
    limit = data._limit
    vt = str(data.vt)
    datefrom = data.datefrom
    dateto = data.dateto
    vs = "('INPATIENT')" if vt == "0" else "('DAY-SURGERY')"

    q = get_master_pd101(vs)
    db = get_dbrs()
    cur = db.cursor()
    cur.execute(q, [datefrom, dateto])
    lx, colnames = get_data_list(cur)
    cur.close()

    total = len(lx)
    pg = get_pager(total, str(page), str(limit))

    cli = get_mongo_client()
    db_name = "master_pd101" if vt == "0" else "master_rh101"
    prefix = config("mongodb.prefix")
    if prefix == "prod":
        db_name += "_prod"
    mongo_db = cli[db_name]
    col = mongo_db[f"__{username}__"]
    col.drop()
    if lx:
        col.insert_many(lx)

    col1 = mongo_db[f"__{username}-c__"]
    col1.drop()
    col1.insert_one({"columns": colnames})

    col2 = mongo_db[f"__{username}-q__"]
    col2.drop()
    col2.insert_one({"datefrom": datefrom, "dateto": dateto})

    ld = list(col.find({}).skip(pg.get_lower_bound()).limit(pg.page_size))

    return {
        "columnmaps": COLUMN_MAP_PD101,
        "total_count": total,
        "total_page": pg.get_total_pages(),
        "page": pg.page_num,
        "data": ld,
    }


def _get_num(s: str) -> float:
    import re
    r = re.sub(r"[^\d.]", "", s)
    try:
        return float(r)
    except ValueError:
        return 0.0
