from pydantic import BaseModel
from typing import Optional

#auth 
class LoginRequest(BaseModel) :
    email : str
    password : str

class RegisterRequest(BaseModel): 
    email : str
    password : str
    business_name : str
    currency : str = "USD"

# connectors 
class UploadResult (BaseModel) :
    rows_processed : int
    rows_failed : int 
    errors : list[str]

#agent 
# NOTE: business_id is NOT in this model — it is extracted from the JWT
# by the get_business_id dependency in the router, not sent by the frontend.
class ChatRequest(BaseModel): 
    message : str
    response_mode : str = "chat"
class ChatResponse(BaseModel):
    reply : str
    agent_used : str
    data : Optional[dict] =None

# dashboard
class DashboardStats(BaseModel):
    today_revenue: float
    currency: str
    pending_payments: int
    low_stock_count: int