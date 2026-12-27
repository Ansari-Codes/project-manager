from app.Models.UserModel import User
from app.Schemas.ContactSchemas import CompactContact, ContactCreate, ContactRead
from app.Schemas.PermissionSchemas import BasePermission, CompactPermission, Perm
from app.Schemas.RolesSchemas import AdminRole, BaseRole, CompactRole, RoleCreate
from app.Schemas.UserSchemas import (
    BaseUser,
    SuperAdmin,
    UserCreate,
    UserRead,
    UserStatus,
)

BaseUser.model_rebuild(_types_namespace=globals())
UserRead.model_rebuild(_types_namespace=globals())
BaseRole.model_rebuild(_types_namespace=globals())
BasePermission.model_rebuild(_types_namespace=globals())
AdminRole.model_rebuild(_types_namespace=globals())
SuperAdmin.model_rebuild(_types_namespace=globals())
ContactRead.model_rebuild(_types_namespace=globals())
