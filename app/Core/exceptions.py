from uuid import UUID

from fastapi import HTTPException, status


class AppError(Exception):
    """
    Base exception for application-level errors.

    Attributes:
        status_code: HTTP status code associated with the error.
        details: Human-readable error description.

    Usage:
        raise AppError(
            status_code=400,
            details="Something went wrong."
        )

        # Convert to FastAPI HTTPException:
        error.raise_http()
    """

    def __init__(
        self,
        *args: object,
        status_code: int,
        details: str,
    ) -> None:
        super().__init__(*args)
        self.status_code = status_code
        self.details = details

    def raise_http(self) -> None:
        """Raise this application error as an HTTPException."""
        raise HTTPException(
            status_code=self.status_code,
            detail=self.details,
        )


# ============================================================
# RESOURCE ERRORS
# ============================================================


class EntityNotFoundError(AppError):
    """
    Raised when a requested entity does not exist.

    HTTP: 404 Not Found

    Use cases:
        - Retrieving an entity by UUID.

    Format:
        EntityNotFoundError(id=user_id, entity="entity")
    """

    def __init__(self, *args: object, id: UUID, entity: str = "entity") -> None:
        super().__init__(
            *args,
            status_code=status.HTTP_404_NOT_FOUND,
            details=f"The {entity} with id={id} is not found!",
        )


class UserNotFoundError(EntityNotFoundError):
    """
    Raised when a requested user does not exist.

    HTTP: 404 Not Found

    Use cases:
        - Retrieving a user by UUID.
        - Updating or deleting a user.
        - Approving or suspending a user.

    Format:
        UserNotFoundError(id=user_id)
    """

    def __init__(self, *args: object, id: UUID) -> None:
        super().__init__(
            *args,
            id=id,
            entity="user",
        )


class PermissionNotFoundError(EntityNotFoundError):
    """
    Raised when a requested permission does not exist.

    HTTP: 404 Not Found

    Use cases:
        - Adding a permission to a role.
        - Retrieving a permission by UUID.

    Format:
        PermissionNotFoundError(id=permission_id)
    """

    def __init__(self, *args: object, id: UUID) -> None:
        super().__init__(*args, id=id, entity="permission")


class RoleNotFoundError(EntityNotFoundError):
    """
    Raised when a requested role does not exist.

    HTTP: 404 Not Found

    Use cases:
        - Assigning a role to a user.
        - Updating or deleting a role.
        - Retrieving a role by UUID.

    Format:
        RoleNotFoundError(id=role_id)
    """

    def __init__(self, *args: object, id: UUID) -> None:
        super().__init__(*args, id=id, entity="role")


class RoleByNameNotFoundError(AppError):
    """
    Raised when a requested role does not exist.

    HTTP: 404 Not Found

    Use cases:
        - Assigning a role to a user.
        - Updating or deleting a role.
        - Retrieving a role by UUID.

    Format:
        RoleNotFoundError(name=role_name)
    """

    def __init__(self, *args: object, name: str) -> None:
        super().__init__(
            *args,
            status_code=status.HTTP_404_NOT_FOUND,
            details=f"The role with name={name} is not found!",
        )


# ============================================================
# AUTHENTICATION ERRORS
# ============================================================


class AuthError(AppError):
    """
    Raised when authentication fails.

    HTTP: 401 Unauthorized by default.

    Use cases:
        - Invalid username or password.
        - Invalid JWT.
        - Expired JWT.
        - Missing or invalid authentication credentials.
        - User no longer exists.

    Format:
        AuthError(reason="Invalid credentials.")

    Optional:
        AuthError(
            reason="Invalid token.",
            status_code=401
        )
    """

    def __init__(
        self,
        *args: object,
        reason: str,
        status_code: int = status.HTTP_401_UNAUTHORIZED,
    ) -> None:
        super().__init__(
            *args,
            status_code=status_code,
            details=f"Cannot authenticate: {reason}!",
        )


class InvalidCredentialsError(AuthError):
    """
    Raised when a username/password combination is incorrect.

    HTTP: 401 Unauthorized

    Use cases:
        - Login with an incorrect username.
        - Login with an incorrect password.

    Format:
        InvalidCredentialsError()
    """

    def __init__(self, *args: object) -> None:
        super().__init__(
            *args,
            reason="Invalid username or password.",
        )


class InvalidTokenError(AuthError):
    """
    Raised when a JWT is invalid, malformed, or expired.

    HTTP: 401 Unauthorized

    Use cases:
        - JWT signature verification fails.
        - JWT has expired.
        - JWT payload is malformed.

    Format:
        InvalidTokenError()
    """

    def __init__(self, *args: object) -> None:
        super().__init__(
            *args,
            reason="Invalid or expired token.",
        )


# ============================================================
# AUTHORIZATION ERRORS
# ============================================================


class NotAdminError(AppError):
    """
    Raised when an operation requires an super-admin role.

    HTTP: 403 Forbidden
    Format:
        NotAdminError()
    """

    def __init__(self, *args: object) -> None:
        super().__init__(
            *args,
            status_code=status.HTTP_403_FORBIDDEN,
            details="Not the SuperAdmin!",
        )


class NoPermissionError(AppError):
    """
    Raised when a user lacks permission to perform an operation.

    HTTP: 403 Forbidden

    Use cases:
        - Creating a user without user.create.
        - Suspending a user without user.suspend.
        - Managing roles without the required permission.

    Format:
        NoPermissionError(action="user.create")
    """

    def __init__(self, *args: object, action: str) -> None:
        super().__init__(
            *args,
            status_code=status.HTTP_403_FORBIDDEN,
            details=f"No permission: {action}!",
        )


class CantCreateUser(AppError):
    """
    Raised when a user creation request violates account-creation policy.

    HTTP: 403 Forbidden

    Use cases:
        - Attempting to create a protected administrator.
        - Assigning a restricted role.
        - Violating user creation restrictions.

    Format:
        CantCreateUser(reason="Cannot assign this role.")
    """

    def __init__(self, *args: object, reason: str) -> None:
        super().__init__(
            *args,
            status_code=status.HTTP_403_FORBIDDEN,
            details=f"Can't Create: {reason}!",
        )


class AccountStatusError(AppError):
    """
    Raised when an account's current status prevents an operation.

    HTTP: 403 Forbidden

    Use cases:
        - A pending user attempts a restricted operation.
        - A suspended user attempts an operation.
        - An inactive account is used for an assignment.

    Format:
        AccountStatusError(status_name="pending")
    """

    def __init__(
        self,
        *args: object,
        status_name: str,
    ) -> None:
        super().__init__(
            *args,
            status_code=status.HTTP_403_FORBIDDEN,
            details=f"Account status '{status_name}' does not allow this operation!",
        )


class AccountNotApprovedError(AppError):
    """
    Raised when an operation requires an approved account.

    HTTP: 403 Forbidden

    Use cases:
        - An unapproved account attempts an approval-restricted operation.
        - An unapproved user is assigned to a protected operation.

    Format:
        AccountNotApprovedError()
    """

    def __init__(self, *args: object) -> None:
        super().__init__(
            *args,
            status_code=status.HTTP_403_FORBIDDEN,
            details="Account has not been approved!",
        )


# ============================================================
# ACCOUNT WORKFLOW ERRORS
# ============================================================


class UserAlreadyApprovedError(AppError):
    """
    Raised when an already-approved user is submitted for approval again.

    HTTP: 409 Conflict

    Use cases:
        - Approving an already-approved account.

    Format:
        UserAlreadyApprovedError()
    """

    def __init__(self, *args: object) -> None:
        super().__init__(
            *args,
            status_code=status.HTTP_409_CONFLICT,
            details="User is already approved!",
        )


class UserAlreadySuspendedError(AppError):
    """
    Raised when an already-suspended user is suspended again.

    HTTP: 409 Conflict

    Use cases:
        - Suspending an already-suspended account.

    Format:
        UserAlreadySuspendedError()
    """

    def __init__(self, *args: object) -> None:
        super().__init__(
            *args,
            status_code=status.HTTP_409_CONFLICT,
            details="User is already suspended!",
        )


class InvalidAccountStateError(AppError):
    """
    Raised when an account attempts an invalid state transition.

    HTTP: 409 Conflict

    Use cases:
        - Approving an account in an incompatible state.
        - Performing an operation that violates account-state rules.

    Format:
        InvalidAccountStateError(reason="Cannot approve this account.")
    """

    def __init__(self, *args: object, reason: str) -> None:
        super().__init__(
            *args,
            status_code=status.HTTP_409_CONFLICT,
            details=f"Invalid account state: {reason}!",
        )


# ============================================================
# DUPLICATE / CONFLICT ERRORS
# ============================================================


class UsernameAlreadyExistsError(AppError):
    """
    Raised when attempting to register an existing username.

    HTTP: 409 Conflict

    Use cases:
        - Creating a user with a duplicate username.
        - Changing a username to one already in use.

    Format:
        UsernameAlreadyExistsError(username="example")
    """

    def __init__(self, *args: object, username: str) -> None:
        super().__init__(
            *args,
            status_code=status.HTTP_409_CONFLICT,
            details=f"The username '{username}' is already taken!",
        )


class RoleAlreadyExistsError(AppError):
    """
    Raised when attempting to create a role with an existing name.

    HTTP: 409 Conflict

    Use cases:
        - Creating a duplicate role.

    Format:
        RoleAlreadyExistsError(name="moderator")
    """

    def __init__(self, *args: object, name: str) -> None:
        super().__init__(
            *args,
            status_code=status.HTTP_409_CONFLICT,
            details=f"The role '{name}' already exists!",
        )


# ============================================================
# VALIDATION ERRORS
# ============================================================


class InvalidOperationError(AppError):
    """
    Raised when a requested operation is invalid.

    HTTP: 400 Bad Request

    Use cases:
        - Removing a permission that is not assigned.
        - Supplying incompatible operation parameters.
        - Requesting an unsupported state transition.

    Format:
        InvalidOperationError(reason="Permission is not assigned.")
    """

    def __init__(self, *args: object, reason: str) -> None:
        super().__init__(
            *args,
            status_code=status.HTTP_400_BAD_REQUEST,
            details=f"Invalid operation: {reason}!",
        )
