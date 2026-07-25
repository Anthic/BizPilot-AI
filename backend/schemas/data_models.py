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
class ChatRequest(BaseModel): 
    message : str
    business_id : str
    response_mode : str = "chat"
class ChatResponse(BaseModel):
    reply : str
    agent_used : str
    data : Optional[dict] =None