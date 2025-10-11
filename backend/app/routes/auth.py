from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import RedirectResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select
from pydantic import BaseModel
from typing import Optional
from urllib.parse import urlencode

from app.db.base import get_session
from app.models.user import User
from app.core.security import create_access_token, get_current_user
from app.core.oauth import oauth
from app.core.config import get_settings
from app.schemas.user import UserRead, UserCreate

settings = get_settings()

router = APIRouter(
    prefix="/auth",
    tags=["authentication"]
)

# Helper to determine if cookies should be secure
def is_production() -> bool:
    return settings.ENVIRONMENT == "production"


class Token(BaseModel):
    """JWT token response"""
    access_token: str
    token_type: str = "bearer"
    user: UserRead


class TokenRequest(BaseModel):
    """Simple token request for development/testing"""
    user_id: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "00000000-0000-0000-0000-000000000000"
            }
        }


@router.post("/token", response_model=Token)
async def login(
    token_request: TokenRequest,
    session: Session = Depends(get_session)
):
    """
    Generate a JWT token for a user (development/testing endpoint)
    
    In production, this would be replaced with proper OAuth2 flow.
    For now, this allows you to get a token by providing a user_id.
    
    Args:
        token_request: Contains user_id
        session: Database session
        
    Returns:
        JWT token and user information
        
    Raises:
        HTTPException: 404 if user not found
        
    Example:
        POST /auth/token
        {
            "user_id": "00000000-0000-0000-0000-000000000000"
        }
    """
    # Get user from database
    user = session.get(User, token_request.user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Create access token
    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "email": user.email,
            "name": user.name
        }
    )
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserRead.model_validate(user)
    )


@router.post("/token/oauth2", response_model=Token)
async def login_oauth2(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session)
):
    """
    OAuth2 compatible token endpoint
    
    This endpoint follows the OAuth2 password flow specification and is
    compatible with FastAPI's automatic OAuth2 documentation.
    
    For development: Use email as username and any password (not validated yet).
    
    Args:
        form_data: OAuth2 form data (username/password)
        session: Database session
        
    Returns:
        JWT token and user information
        
    Raises:
        HTTPException: 401 if user not found
    """
    # Find user by email (using username field)
    statement = select(User).where(User.email == form_data.username)
    user = session.exec(statement).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # TODO: Verify password when implementing proper authentication
    # For now, accept any password for testing
    
    # Create access token
    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "email": user.email,
            "name": user.name
        }
    )
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserRead.model_validate(user)
    )


@router.get("/me", response_model=UserRead)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    Get current authenticated user information
    
    This endpoint requires a valid JWT token in the Authorization header.
    
    Returns:
        Current user information
        
    Example:
        GET /auth/me
        Authorization: Bearer <token>
    """
    return current_user


@router.get("/validate")
async def validate_token(current_user: User = Depends(get_current_user)):
    """
    Validate a JWT token
    
    Returns user info if token is valid, 401 error otherwise.
    
    Returns:
        Token validation status and user information
    """
    return {
        "valid": True,
        "user_id": str(current_user.id),
        "email": current_user.email,
        "name": current_user.name
    }


# ============================================================================
# OAuth Routes (Google & GitHub)
# ============================================================================

@router.get("/login/google")
async def login_google(request: Request):
    """
    Initiate Google OAuth login
    
    Redirects user to Google's OAuth consent screen.
    After authorization, Google redirects back to /auth/callback/google
    """
    redirect_uri = request.url_for('auth_google_callback')
    return await oauth.google.authorize_redirect(request, redirect_uri)


@router.get("/callback/google")
async def auth_google_callback(
    request: Request,
    session: Session = Depends(get_session)
):
    """
    Google OAuth callback handler
    
    Receives authorization code from Google, exchanges it for user info,
    creates/updates user in database, and redirects to frontend with JWT token.
    """
    try:
        # Exchange authorization code for access token and get user info
        token = await oauth.google.authorize_access_token(request)
        user_info = token.get('userinfo')
        
        if not user_info:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to get user info from Google"
            )
        
        # Extract user data
        oauth_user_id = user_info.get('sub')
        email = user_info.get('email')
        name = user_info.get('name', email)
        profile_picture = user_info.get('picture')  # Google provides 'picture' field
        
        # Find or create user
        statement = select(User).where(
            User.oauth_provider == "google",
            User.oauth_user_id == oauth_user_id
        )
        user = session.exec(statement).first()
        
        if not user:
            # Create new user
            user = User(
                oauth_provider="google",
                oauth_user_id=oauth_user_id,
                name=name,
                email=email,
                profile_picture=profile_picture
            )
            session.add(user)
            session.commit()
            session.refresh(user)
        else:
            # Update existing user info
            user.name = name
            user.email = email
            user.profile_picture = profile_picture
            session.add(user)
            session.commit()
        
        # Generate JWT token
        access_token = create_access_token(
            data={
                "sub": str(user.id),
                "email": user.email,
                "name": user.name
            }
        )
        
        # Set httpOnly cookie with token
        response = RedirectResponse(url=f"{settings.FRONTEND_URL}/auth/callback")
        
        # Use samesite="none" in production for cross-site cookies (Vercel + Render)
        # Use samesite="lax" in development for localhost
        samesite_setting = "none" if is_production() else "lax"
        
        response.set_cookie(
            key="access_token",
            value=access_token,
            httponly=True,      # JavaScript can't access it (XSS protection)
            secure=is_production(),  # HTTPS only in production (required for samesite=none)
            samesite=samesite_setting,     # Cross-site cookies in production
            max_age=604800,     # 7 days (same as token expiration)
            path="/"
        )
        
        # Set individual user cookies (simpler than JSON encoding)
        response.set_cookie(
            key="user_id",
            value=str(user.id),
            httponly=False,
            secure=is_production(),
            samesite=samesite_setting,
            max_age=604800,
            path="/"
        )
        response.set_cookie(
            key="user_name",
            value=user.name,
            httponly=False,
            secure=is_production(),
            samesite=samesite_setting,
            max_age=604800,
            path="/"
        )
        response.set_cookie(
            key="user_email",
            value=user.email or "",
            httponly=False,
            secure=is_production(),
            samesite=samesite_setting,
            max_age=604800,
            path="/"
        )
        response.set_cookie(
            key="user_picture",
            value=user.profile_picture or "",
            httponly=False,
            secure=is_production(),
            samesite=samesite_setting,
            max_age=604800,
            path="/"
        )
        
        print(f"User logged in via Google: {user.name} ({user.email})")
        
        return response
        
    except Exception as e:
        print(f"Google OAuth error: {str(e)}")
        # Redirect to frontend with error
        error_url = f"{settings.FRONTEND_URL}/?error=oauth_failed"
        return RedirectResponse(url=error_url)


@router.get("/login/github")
async def login_github(request: Request):
    """
    Initiate GitHub OAuth login
    
    Redirects user to GitHub's OAuth consent screen.
    After authorization, GitHub redirects back to /auth/callback/github
    """
    redirect_uri = request.url_for('auth_github_callback')
    return await oauth.github.authorize_redirect(request, redirect_uri)


@router.get("/callback/github")
async def auth_github_callback(
    request: Request,
    session: Session = Depends(get_session)
):
    """
    GitHub OAuth callback handler
    
    Receives authorization code from GitHub, exchanges it for user info,
    creates/updates user in database, and redirects to frontend with JWT token.
    """
    try:
        # Exchange authorization code for access token
        token = await oauth.github.authorize_access_token(request)
        
        # Get user info from GitHub API
        resp = await oauth.github.get('user', token=token)
        user_info = resp.json()
        
        if not user_info:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to get user info from GitHub"
            )
        
        # Extract user data
        oauth_user_id = str(user_info.get('id'))
        name = user_info.get('name') or user_info.get('login')
        email = user_info.get('email')
        profile_picture = user_info.get('avatar_url')  # GitHub provides 'avatar_url' field
        
        # If email is private, try to get it from emails endpoint
        if not email:
            emails_resp = await oauth.github.get('user/emails', token=token)
            emails = emails_resp.json()
            # Get primary email
            for email_data in emails:
                if email_data.get('primary'):
                    email = email_data.get('email')
                    break
        
        # Find or create user
        statement = select(User).where(
            User.oauth_provider == "github",
            User.oauth_user_id == oauth_user_id
        )
        user = session.exec(statement).first()
        
        if not user:
            # Create new user
            user = User(
                oauth_provider="github",
                oauth_user_id=oauth_user_id,
                name=name,
                email=email,
                profile_picture=profile_picture
            )
            session.add(user)
            session.commit()
            session.refresh(user)
        else:
            # Update existing user info
            user.name = name
            user.email = email
            user.profile_picture = profile_picture
            session.add(user)
            session.commit()
        
        # Generate JWT token
        access_token = create_access_token(
            data={
                "sub": str(user.id),
                "email": user.email,
                "name": user.name
            }
        )
        
        # Set httpOnly cookie with token
        response = RedirectResponse(url=f"{settings.FRONTEND_URL}/auth/callback")
        
        # Use samesite="none" in production for cross-site cookies (Vercel + Render)
        # Use samesite="lax" in development for localhost
        samesite_setting = "none" if is_production() else "lax"
        
        response.set_cookie(
            key="access_token",
            value=access_token,
            httponly=True,
            secure=is_production(),  # HTTPS only in production
            samesite=samesite_setting,
            max_age=604800,
            path="/"
        )
        
        # Set individual user cookies (simpler than JSON encoding)
        response.set_cookie(
            key="user_id",
            value=str(user.id),
            httponly=False,
            secure=is_production(),
            samesite=samesite_setting,
            max_age=604800,
            path="/"
        )
        response.set_cookie(
            key="user_name",
            value=user.name,
            httponly=False,
            secure=is_production(),
            samesite=samesite_setting,
            max_age=604800,
            path="/"
        )
        response.set_cookie(
            key="user_email",
            value=user.email or "",
            httponly=False,
            secure=is_production(),
            samesite=samesite_setting,
            max_age=604800,
            path="/"
        )
        response.set_cookie(
            key="user_picture",
            value=user.profile_picture or "",
            httponly=False,
            secure=is_production(),
            samesite=samesite_setting,
            max_age=604800,
            path="/"
        )
        
        print(f"User logged in via GitHub: {user.name} ({user.email})")
        
        return response
        
    except Exception as e:
        print(f"GitHub OAuth error: {str(e)}")
        # Redirect to frontend with error
        error_url = f"{settings.FRONTEND_URL}/?error=oauth_failed"
        return RedirectResponse(url=error_url)

