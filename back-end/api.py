import os
from fastapi import FastAPI, HTTPException, Header, Depends, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from dotenv import load_dotenv
from services import create_data, add_usage, add_rest, reset, get_data, reverse, get_history, add_lot, get_lot, create_user, authenticate_user
from schemas import ModeloRegistro, ModeloLot, UserLogin, UserRegister, TokenResponse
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
    
app = FastAPI()
create_data()

@app.exception_handler(ValueError)
def ValueError_handler(request: Request, exc: ValueError):
    return JSONResponse(status_code=400, content={'detail': str(exc)})

@app.api_route('/health', methods=['GET', 'HEAD'])
def check_health(): return JSONResponse(status_code=200)

@app.get('/estoque')
def rote_show_data(user = Depends(get_current_user)):
    return get_data()

@app.get('/historico')
def rote_show_history(user = Depends(get_current_user)):
    return get_history()

@app.get('/allestoque')
def rote_show_lot(user = Depends(get_current_user)):
    return get_lot()

@app.post('/add-estoque')
def rote_add_lot(data: ModeloLot, user = Depends(get_current_user)):
    return add_lot(name=data.name, value=data.value, expiration_date=data.expiration_date)

@app.post('/uso')
def rote_uso(data: ModeloRegistro, user = Depends(get_current_user)):
    return add_usage(data.name, data.value)
    
@app.post('/sobra')
def rote_sobra(data: ModeloRegistro, user = Depends(get_current_user)):
    return add_rest(name=data.name, value=data.value)
    
@app.post('/reset')
def rote_reset(user = Depends(get_current_user)):
    file = reset()
    return FileResponse(path=file, filename=f'Backup{date.today()}.pdf', media_type='application/pdf')

@app.post('/reverse')
def reverse_value(user = Depends(get_current_user)):
    return reverse()

@app.post('/register', status_code=201)
def register(data: UserRegister):
    return create_user(data.username, data.password)

@app.post('/login', response_model=TokenResponse)
def login(data: UserLogin):
    return authenticate_user(data.username, data.password)





