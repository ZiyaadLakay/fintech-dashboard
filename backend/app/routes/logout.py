from fastapi import APIRouter, Response
from app.core.config import get_settings

settings = get_settings()
router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/logout")
async def logout(response: Response):
    """
    Logout user by clearing cookies
    
    Returns:
        Success message
    """
    # Clear the access token cookie
    response.delete_cookie(
        key="access_token",
        path="/",
        samesite="lax"
    )
    
    # Clear the user cookies
    response.delete_cookie(
        key="user_id",
        path="/",
        samesite="lax"
    )
    response.delete_cookie(
        key="user_name",
        path="/",
        samesite="lax"
    )
    response.delete_cookie(
        key="user_email",
        path="/",
        samesite="lax"
    )
    
    return {"success": True, "message": "Logged out successfully"}

