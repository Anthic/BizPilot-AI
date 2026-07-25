from fastapi import APIRouter, HTTPException
from schemas.data_models import LoginRequest, RegisterRequest
from services.supabase import get_client


router = APIRouter()

@router.post('/register')
def register(req: RegisterRequest):
    """
    1. Create Supabase Auth user
    2. Create businesses row
    3. Create users row linking user ↔ business
    """
    client = get_client()

    try: 
        #create auth user
        auth_res  = client.auth.admin.create_user({
            "email" : req.email,
            "password" : req.password,
            "email_confirm" : True
        })
        user_id = auth_res.user.id

        #create business
        biz = client.table("businesses").insert({
            "name" : req.business_name,
            "owner_id" : user_id,
            "currency": req.currency.upper()
        }).execute().data[0]

        #crate user profile 
        client.table("users").insert({
            "id" : user_id,
            "business_id" : biz["id"],
            "role" : "owner",
            "email" : req.email
        }).execute()
        return {
            "message": "Business registered successfully",
            "business_id": biz["id"],
            "user_id": user_id,            
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

#login
@router.post('/login')
def login(req: LoginRequest):
    """
    Sign in with email + password.
    Returns access_token — frontend stores this and sends it in every request.
    """    
    client = get_client()
    try:
        res = client.auth.sign_in_with_password({
            "email" : req.email,
            "password" : req.password
        })
        return {
            "access_token" : res.session.access_token,
            "user_id" : res.user.id
        }
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid email or password")