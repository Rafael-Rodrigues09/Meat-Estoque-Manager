import os
from fastapi import FastAPI, HTTPException, Header, Depends, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from dotenv import load_dotenv
from services import create_data, add_usage, add_rest, reset, get_data, reverse, get_history, add_lot, get_lot, create_user, authenticate_user, get_users, update_user_role
from schemas import ModeloRegistro, ModeloLot, UserLogin, UserRegister, TokenResponse, UserResponse, UserRoleUpdate
from security import verify_access_token
from datetime import date

load_dotenv()
security_scheme = HTTPBearer()
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security_scheme)):
    token = credentials.credentials
    try:
        payload = verify_access_token(token)
        return payload
    except jwt.InvalidTokenError as e:      
        raise HTTPException(status_code=401, detail=str(e), headers={"WWW-Authenticate": "Bearer"})

def require_roles(allowed_roles: list[str]):
    def role_checker(user: dict = Depends(get_current_user)):
        if user.get("role") not in allowed_roles:
            raise HTTPException(status_code=403, detail="Permissão insuficiente para esta operação")  
        return user
    return role_checker
    
app = FastAPI()
create_data()

@app.exception_handler(ValueError)
def ValueError_handler(request: Request, exc: ValueError):
    return JSONResponse(status_code=400, content={'detail': str(exc)})

@app.api_route('/health', methods=['GET', 'HEAD'])
def check_health(): return JSONResponse(status_code=200)

@app.get('/estoque')
def rote_show_data(user: dict = Depends(require_roles(["operator", "storage", "admin"]))):
    return get_data()

@app.post('/uso')
def rote_uso(data: ModeloRegistro, user: dict = Depends(require_roles(["operator","storage", "admin"]))):
    return add_usage(data.name, data.value)

@app.post('/sobra')
def rote_sobra(data: ModeloRegistro, user: dict = Depends(require_roles(["operator", "storage", "admin"]))):
    return add_rest(data.name, data.value)

@app.post('/reverse')
def reverse_value(user: dict = Depends(require_roles(["operator", "storage", "admin"]))):
    return reverse()

@app.get('/allestoque')
def rote_show_lot(user: dict = Depends(require_roles(["storage", "admin"]))):
    return get_lot()

@app.post('/add-estoque', status_code=201)
def rote_add_lot(data: ModeloLot, user: dict = Depends(require_roles(["storage", "admin"]))):
    return add_lot(name=data.name, value=data.value, expiration_date=data.expiration_date)

@app.get('/historico')
def rote_show_history(user: dict = Depends(require_roles(["admin"]))):
    return get_history()

@app.post('/reset')
def rote_reset(user: dict = Depends(require_roles(["admin"]))):
    return reset()

@app.post('/register', status_code=201)
def register(data: UserRegister):
    return create_user(data.username, data.password)

@app.post('/login', response_model=TokenResponse)
def login(data: UserLogin):
    return authenticate_user(data.username, data.password)

@app.get('/users', response_model=list[UserResponse])
def route_list_users(admin: dict = Depends(require_roles(["admin"]))):
    return get_users()

@app.patch('/users/{user_name}/role', response_model=UserResponse)
def route_update_user_role(
    user_name: str,
    data: UserRoleUpdate,
    admin: dict = Depends(require_roles(["admin"]))
):
    return update_user_role(user_name=user_name, new_role=data.role)



