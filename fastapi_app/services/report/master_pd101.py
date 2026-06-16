from fastapi_app.services.common_setup import find_by_desc
from fastapi_app.constants import NO_INFO


def ref_referral_source_code(doc: dict) -> str:
    return _get_code("REFERRAL", doc, "referral")


def ref_person_title_code(doc: dict) -> str:
    return _get_code("TITLE", doc, "title")


def ref_gender_code(doc: dict) -> str:
    return _get_code("GENDER", doc, "gender")


def ref_gender_code1(doc: dict) -> str:
    return _get_code("CHILD_SEX", doc, "gender")


def ref_marital_status_code(doc: dict) -> str:
    return _get_code("MARITAL_STATUS", doc, "marital_status")


def ref_religion_code(doc: dict) -> str:
    return _get_code("RELIGION", doc, "religion")


def ref_citizenship_code(doc: dict) -> str:
    return _get_code("NATIONALITY", doc, "country")


def ref_citizenship_code_nok(doc: dict) -> str:
    return _get_code("NOK_NATIONALITY", doc, "country")


def ref_ethnic_code(doc: dict) -> str:
    return _get_code("ETHNIC_GROUP", doc, "ethnic_group")


def ref_foreigner_origin_country_code(doc: dict) -> str:
    return _get_code("COUNTRY_OF_BIRTH", doc, "country")


def ref_foreigner_residence_country_code(doc: dict) -> str:
    return _get_code("REFFOREIGNRCOUNTRYCODE", doc, "country")


def ref_person_category_code(doc: dict) -> str:
    return _get_code("REFPERSONCATEGORYCODE", doc, "person_category_code")


def ref_identification_type_code(doc: dict) -> str:
    return _get_code("DOCUMENT_TYPE", doc, "id_type")


def ref_city_code(doc: dict) -> str:
    return _get_code("CITYCODE", doc, "city")


def ref_city_code_nok(doc: dict) -> str:
    return _get_code("NOK_CITYCODE", doc, "city")


def ref_state_code(doc: dict) -> str:
    return _get_code("OCITY", doc, "state")


def ref_state_code_nok(doc: dict) -> str:
    return _get_code("NOK_OCITY", doc, "state")


def ref_person_title_code_nok(doc: dict) -> str:
    return _get_code("NOK_TITLE", doc, "title")


def ref_relationship_code(doc: dict) -> str:
    return _get_code("RELATION_DESCRIPTION", doc, "relationship")


def ref_identification_type_code_nok(doc: dict) -> str:
    return _get_code("NOK_ID_TYPE", doc, "id_type")


def ref_discipline_code(doc: dict) -> str:
    return _get_code("PRIMARY_SPECIALITY", doc, "speciality")


def ref_discipline_code1(doc: dict) -> str:
    return _get_code("PRIMARY_SPECIALTY", doc, "speciality")


def ref_ward_class_code(doc: dict) -> str:
    return _get_code("PAYMENT_CLASS_CODE", doc, "ward_class")


def ref_discharge_type_code(doc: dict) -> str:
    return _get_code("DISCHARGE_REASON", doc, "discharge_type")


def ref_diagnosis_item_type_code(doc: dict) -> str:
    return _get_code("DIAGNOSIS_DESC", doc, "diag_item_type")


def ref_labour_mode_code(doc: dict) -> str:
    return _get_code("DELIVERY_TYPE", doc, "delivery_type")


def _get_code(key: str, doc: dict, table: str) -> str:
    x = NO_INFO
    s = _get(doc, key)
    if s:
        o = find_by_desc(s, table)
        if o is not None:
            x = o["code"] or NO_INFO
    return x


def _get(doc: dict, key: str) -> str:
    s = doc.get(key, "")
    if s is not None:
        s = str(s).strip()
    else:
        s = ""
    return s
