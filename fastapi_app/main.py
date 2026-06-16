from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from fastapi_app.config import config
from fastapi_app.database.db import connect_db, close_db, connect_mongo, close_mongo
from fastapi_app.database.dbrs import connect_dbrs, close_dbrs

from fastapi_app.routers.auth import router as auth_router
from fastapi_app.routers.user import router as user_router
from fastapi_app.routers.role import router as role_router

from fastapi_app.routers.common_setup import create_common_setup_router

from fastapi_app.routers.report.master_pd101 import router as master_pd101_router
from fastapi_app.routers.report.master_pd102 import router as master_pd102_router
from fastapi_app.routers.report.master_pd105 import router as master_pd105_router
from fastapi_app.routers.report.master_pd301 import router as master_pd301_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    connect_db()
    # connect_dbrs()
    connect_mongo()
    yield
    close_db()
    close_dbrs()
    close_mongo()


app = FastAPI(
    title="Swagger SMRP Backend API",
    version="1.0",
    description="SMRP Backend API description.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5000"],
    allow_credentials=True,
    expose_headers=["Authorization", "filename", "x-total-count", "x-total-page"],
)

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(role_router)
app.include_router(master_pd101_router)
app.include_router(master_pd102_router)
app.include_router(master_pd105_router)
app.include_router(master_pd301_router)

COMMON_SETUP_ENTITIES = [
    ("adm_status", "adm_status", "/lookup/adm-statuses", "/adm-statuses"),
    ("city", "city", "/lookup/cities", "/cities"),
    ("country", "country", "/lookup/countries", "/countries"),
    ("delivery_type", "delivery_type", "/lookup/delivery-types", "/delivery-types"),
    ("diag_item_type", "diag_item_type", "/lookup/diag-item-types", "/diag-item-types"),
    ("discharge_officer", "discharge_officer", "/lookup/discharge-officers", "/discharge-officers"),
    ("discharge_type", "discharge_type", "/lookup/discharge-types", "/discharge-types"),
    ("education", "education", "/lookup/educations", "/educations"),
    ("ethnic_group", "ethnic_group", "/lookup/ethnic-groups", "/ethnic-groups"),
    ("gender", "gender", "/lookup/genders", "/genders"),
    ("id_type", "id_type", "/lookup/id-types", "/id-types"),
    ("income", "income", "/lookup/incomes", "/incomes"),
    ("marital_status", "marital_status", "/lookup/marital-statuses", "/marital-statuses"),
    ("occupation", "occupation", "/lookup/occupations", "/occupations"),
    ("person_category_code", "person_category_code", "/lookup/person-category-codes", "/person-category-codes"),
    ("referral", "referral", "/lookup/referrals", "/referrals"),
    ("relationship", "relationship", "/lookup/relationships", "/relationships"),
    ("religion", "religion", "/lookup/religions", "/religions"),
    ("speciality", "speciality", "/lookup/specialities", "/specialities"),
    ("state", "state", "/lookup/states", "/states"),
    ("title", "title", "/lookup/titles", "/titles"),
    ("visit_type", "visit_type", "/lookup/visit-types", "/visit-types"),
    ("ward_class", "ward_class", "/lookup/ward-classes", "/ward-classes"),
]

for table, entity, lookup_path, list_path in COMMON_SETUP_ENTITIES:
    tag_name = entity.replace("_", " ").title().replace(" ", "/")
    r = create_common_setup_router(
        prefix="/smrp/api",
        table=table,
        lookup_path=lookup_path,
        list_path=list_path,
        tag=f"Setup/{tag_name}",
    )
    app.include_router(r)


@app.get("/smrp/healthz")
def healthz():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    port = int(config("port") or "8100")
    uvicorn.run("fastapi_app.main:app", host="0.0.0.0", port=port, reload=True)
