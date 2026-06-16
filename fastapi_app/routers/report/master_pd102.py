import json
import re
from io import BytesIO

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from openpyxl import Workbook
from bson import ObjectId

from fastapi_app.config import config
from fastapi_app.utils import process_doc, get_num
from fastapi_app.database.db import get_mongo_client
from fastapi_app.database.dbrs import get_dbrs
from fastapi_app.database.utils import get_data_list
from fastapi_app.middleware.jwt import get_current_user
from fastapi_app.models import ReportQueryDto, get_pager
from fastapi_app.services.report import master_pd101 as rpt
from fastapi_app.sql.sql import get_master_pd102
from fastapi_app.routers.report.column_maps import COLUMN_MAP_PD102

router = APIRouter(prefix="/smrp/api/master-pd102", tags=["Report/MasterPD102"])


def _get_collection(cli, username: str):
    prefix = config("mongodb.prefix")
    db_name = "master_pd102"
    if prefix == "prod":
        db_name += "_prod"
    return cli[db_name][f"__{username}__"]


def _get_db(cli):
    prefix = config("mongodb.prefix")
    db_name = "master_pd102"
    if prefix == "prod":
        db_name += "_prod"
    return cli[db_name]


@router.get("/export/rpt1")
def json_pd101(datefrom: str = "", dateto: str = "", user=Depends(get_current_user)):
    username = user["username"]
    cli = get_mongo_client()
    col = _get_collection(cli, username)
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
            "height": get_num(str(d.get("PERSON_HEIGHT", "0"))),
            "weight": get_num(str(d.get("PERSON_WEIGHT", "0"))),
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
            "refForeignerOriginCountryCode": rpt.ref_foreigner_origin_country_code(d),
            "refForeignerResidenceCountryCode": rpt.ref_foreigner_residence_country_code(d),
            "refPersonCategoryCode": rpt.ref_person_category_code(d),
            "refRelationshipCode": rpt.ref_relationship_code(d),
            "refWardTransitionTypeCode": "A",
            "wardDateTime": f"{d.get('ADMISSION_DATE', '')} {d.get('ADMISSION_TIME', '')}:00",
            "wardCode": str(d.get("WARD_NO", "")),
            "refDisciplineCode": rpt.ref_discipline_code1(d),
            "refSpecialityCode": rpt.ref_discipline_code1(d),
            "refSubSpecialityCode": rpt.ref_discipline_code1(d),
            "refWardClassCode": rpt.ref_ward_class_code(d),
            "refWardCategoryCode": "00",
            "gravida": str(d.get("GRAVIDA", "")),
            "para": str(d.get("PARITY", "")),
            "periodOfGestationDay": get_num(str(d.get("GESTATION_PERIOD", "0"))) * 7,
            "periodOfGestationWeek": str(d.get("GESTATION_PERIOD", "")),
            "isMotherAlive": d.get("ISMOTHERALIVE", ""),
            "refAntenatalCareCode": str(d.get("REFANTENATALCARECODE", "")),
            "refLabourStatusCode": str(d.get("LABOUR_METHOD", "")),
            "labourDateTime": f"{d.get('DELIVERY_DATE', '')} 00:00:00",
            "bornBeforeArrival": "N/A",
            "isBabyAlive": str(d.get("RESULT_OF_BIRTH", "")),
            "refLabourTypeCode": "N/A",
            "refLabourModeCode": rpt.ref_labour_mode_code(d),
            "refGenderCode1": rpt.ref_gender_code1(d),
            "birthWeight": get_num(str(d.get("WEIGHT", "0"))),
            "birthLength": get_num(str(d.get("LENGTH", "0"))),
            "birthHeadCircumference": "N/A",
            "refBloodTypeCode": "N/A",
            "refRhesusCode": "N/A",
            "refMin1ApgarScoreCode": "N/A",
            "refMin5ApgarScoreCode": "N/A",
            "refLabourComplicationCodes": "N/A",
            "person": person,
            "nextOfKins": nok,
        }
        forms.append(m)

    facility_code = config("facilityCode")
    filename = f"{facility_code}_{ds1}_{ds2}_PD102.json"
    data = {
        "filename": filename,
        "birthDateFrom": datefrom,
        "birthDateTo": dateto,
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
            "Pragma": "no-cache", "Expires": "0", "filename": filename,
            "Content-Type": "application/json",
        },
    )


@router.get("/export/rpt1/xlsx")
def xlsx(datefrom: str = "", dateto: str = "", user=Depends(get_current_user)):
    username = user["username"]
    cli = get_mongo_client()
    col = _get_collection(cli, username)
    lx = list(col.find({}))

    dt1 = datefrom.split("-")
    dt2 = dateto.split("-")
    ds1 = f"{dt1[2]}{dt1[1]}{dt1[0]}"
    ds2 = f"{dt2[2]}{dt2[1]}{dt2[0]}"

    wb = Workbook()
    ws = wb.active
    
    # Write header
    for i, cx in enumerate(COLUMN_MAP_PD102):
        ws.cell(row=1, column=i + 1, value=cx["text"])
    
    # Write data
    for r, doc in enumerate(lx, start=2):
        for i, cx in enumerate(COLUMN_MAP_PD102):
            ws.cell(row=r, column=i + 1, value=str(doc.get(cx["field"], "")))
    
    # Auto-resize columns
    for column_cells in ws.columns:
        max_length = 0
        column_letter = column_cells[0].column_letter
        for cell in column_cells:
            try:
                cell_value = str(cell.value) if cell.value is not None else ""
                max_length = max(max_length, len(cell_value))
            except Exception:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)

    facility_code = config("facilityCode")
    filename = f"{facility_code}_{ds1}_{ds2}_PD102.xlsx"
    return Response(
        content=buf.getvalue(),
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache", "Expires": "0", "filename": filename,
            "Content-Type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        },
    )


@router.get("/rpt1")
def list_rpt1(_page: str = "1", _limit: str = "20", datefrom: str = "", dateto: str = "", user=Depends(get_current_user)):
    username = user["username"]
    cli = get_mongo_client()
    db = _get_db(cli)
    col = db[f"__{username}__"]
    col2 = db[f"__{username}-q__"]
    total = col.count_documents({})
    date_from, date_to = datefrom, dateto
    t2 = col2.count_documents({})
    if t2 > 0:
        ld = list(col2.find({}))
        date_from = str(ld[0].get("datefrom", datefrom))
        date_to = str(ld[0].get("dateto", dateto))
    pg = get_pager(int(total), _page, _limit)
    ls = list(col.find({}).skip(pg.get_lower_bound()).limit(pg.page_size))
    return {
        "columnmaps": COLUMN_MAP_PD102,
        "total_count": total,
        "total_page": pg.get_total_pages(),
        "page": pg.page_num,
        "data": process_doc(ls),
        "datefrom": date_from,
        "dateto": date_to
    }


@router.post("/rpt1")
def search_list_rpt1(data: ReportQueryDto, user=Depends(get_current_user)):
    return _query_and_save(data, user["username"])


@router.get("/rpt1/{item_id}")
def edit_rpt1(item_id: str, user=Depends(get_current_user)):
    col = _get_collection(get_mongo_client(), user["username"])
    doc = col.find_one({"_id": ObjectId(item_id)})
    if not doc:
        raise HTTPException(status_code=404, detail="Record not found")
    doc["_id"] = str(doc["_id"])
    return doc


@router.put("/rpt1/{item_id}")
def update_rpt1(item_id: str, data: dict, user=Depends(get_current_user)):
    col = _get_collection(get_mongo_client(), user["username"])
    col.update_one({"_id": ObjectId(item_id)}, {"$set": data})
    return {"success": 1}


def _query_and_save(data: ReportQueryDto, username: str) -> dict:
    q = get_master_pd102()
    db = get_dbrs()
    cur = db.cursor()
    cur.execute(q, [data.datefrom, data.dateto])
    lx, colnames = get_data_list(cur)
    cur.close()
    total = len(lx)
    pg = get_pager(total, str(data._page), str(data._limit))
    cli = get_mongo_client()
    prefix = config("mongodb.prefix")
    db_name = "master_pd102" + ("_prod" if prefix == "prod" else "")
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
    col2.insert_one({"datefrom": data.datefrom, "dateto": data.dateto})
    ld = list(col.find({}).skip(pg.get_lower_bound()).limit(pg.page_size))
    return {
        "columnmaps": COLUMN_MAP_PD102,
        "total_count": total,
        "total_page": pg.get_total_pages(),
        "page": pg.page_num,
        "data": ld,
    }
