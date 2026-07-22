import os 
from pathlib import Path
from supabase import create_client,Client
from dotenv import load_dotenv


load_dotenv(dotenv_path=Path(__file__).parent.parent.parent / ".env")

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")


def get_client(jwt_token: str  = None) -> Client :
    """
    Returns a Supabase client.
    - If jwt_token provided → uses user's JWT (RLS enforced)
    - If no jwt_token → uses service role (bypasses RLS, admin only)
    """
    if jwt_token :
        client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)    
        client.auth.set_session(jwt_token, "")
        return client
    return create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
   