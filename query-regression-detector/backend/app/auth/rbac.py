from fastapi import Header, HTTPException, status
from typing import Optional
from pydantic import BaseModel

class CurrentUser(BaseModel):
    email: str
    role: str
    organisation_id: Optional[str] = None

# Mock user database mapping for prototype authorization
MOCK_USERS = {
    "admin@example.local": CurrentUser(email="admin@example.local", role="Platform Admin", organisation_id=None),
    "org1@example.local": CurrentUser(email="org1@example.local", role="Organisation Admin", organisation_id="ORG_001"),
    "developer@example.local": CurrentUser(email="developer@example.local", role="Developer", organisation_id="ORG_001"),
    "partner@example.local": CurrentUser(email="partner@example.local", role="External Partner / Read-only", organisation_id="ORG_001"),
}

def get_current_user(x_user_email: Optional[str] = Header("admin@example.local")) -> CurrentUser:
    if not x_user_email or x_user_email not in MOCK_USERS:
        # Default to admin for seamless testing, or validate
        return MOCK_USERS.get(x_user_email, MOCK_USERS["admin@example.local"])
    return MOCK_USERS[x_user_email]

def enforce_org_access(user: CurrentUser, requested_org_id: Optional[str]) -> bool:
    if user.role == "Platform Admin":
        return True
    if requested_org_id and user.organisation_id != requested_org_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied: User with role '{user.role}' in '{user.organisation_id}' cannot access organization '{requested_org_id}'."
        )
    return True
