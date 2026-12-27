from uuid import UUID

from fastapi import APIRouter

from app.API.dependencies.AuthDeps import FunctionalUserDep
from app.API.dependencies.ServiceDeps import ContactServiceDep
from app.Schemas.ContactSchemas import ContactRead, CompactContact, ContactCreate

cont_router = APIRouter(prefix="/contacts", tags=["CONTACTS"])

@cont_router.get("/", response_model=list[CompactContact])
async def get_contacts_of_user(
    user: FunctionalUserDep,
    contact_service: ContactServiceDep,
):
    return await contact_service.get_contacts_of_user(user.id)

@cont_router.post("/", response_model=ContactRead)
async def create_contact(
    contact: ContactCreate,
    user: FunctionalUserDep,
    contact_service: ContactServiceDep,
):
    return await contact_service.add_contact(contact, user.id)

@cont_router.get("/trigger_verify")
async def trggier_verify_contact(
    contact_id: UUID,
    user: FunctionalUserDep,
    contact_service: ContactServiceDep,
):
    await contact_service.request_verification(contact_id, user_id=user.id)
    return {"details": "Sent!"}


@cont_router.get("/verify", response_model=ContactRead)
async def verify_contact(
    contact_id: UUID,
    token: str,
    contact_service: ContactServiceDep,
):
    return await contact_service.verify_contact(contact_id, identifier=token)

@cont_router.get("/{id}", response_model=ContactRead)
async def get_contact(
    id: UUID,
    _: FunctionalUserDep,
    contact_service: ContactServiceDep,
):
    return await contact_service.get(id)
