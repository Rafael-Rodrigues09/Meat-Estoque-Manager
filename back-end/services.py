from sqlalchemy import select, update
from models import Meats, History, Lot, User
from connect_database import Base, engine, SessionLocal
from reports import pdf_generate
from security import generate_hash, verify_hash, create_access_token

def create_data():
    meats_list = [
    ("ACEM", 0.0, 0.0),
    ("ALCATRA COMPLETA", 0, 0.0),
    ("ANCHO", 0.0, 0.0),
    ("ASA DE FRANGO", 0.0, 0.0),
    ("BABY BEEF", 0.0, 0.0),
    ("BIFE DO VAZIO", 0.0, 0.0),
    ("CAPA DO FILÉ", 0.0, 0.0),
    ("CARRÉ DE CARNEIRO", 0.0, 0.0),
    ("CHORIZO", 0.0, 0.0),
    ("CONTRA FILÉ", 0.0, 0.0),
    ("COPA LOMBO (JAVALI)", 0.0, 0.0),
    ("CORAÇÃO DE FRANGO", 0.0, 0.0),
    ("COSTELA DE CARNEIRO", 0.0, 0.0),
    ("COSTELA JANELA", 0.0, 0.0),
    ("COSTELA MINGA", 0.0, 0.0),
    ("COSTELA PRIME", 0.0, 0.0),
    ("COSTELA SUÍNA", 0.0, 0.0),
    ("COXA SOBRE COXA", 0.0, 0.0),
    ("COXÃO MOLE", 0.0, 0.0),
    ("CUPIM", 0.0, 0.0),
    ("FILÉ DE FRANGO", 0.0, 0.0),
    ("FILÉ MIGNON", 0.0, 0.0),
    ("FRALDINHA", 0.0, 0.0),
    ("LAGARTO", 0.0, 0.0),
    ("LINGUIÇA", 0.0, 0.0),
    ("LINGUIÇA APIMENTADA", 0.0, 0.0),
    ("PALETA CARNEIRO", 0.0, 0.0),
    ("PANCETA", 0.0, 0.0),
    ("PICANHA", 0.0, 0.0),
    ("PICANHA FATIADA", 0.0, 0.0),
    ("PONTA DE PEITO", 0.0, 0.0),
    ("PRIME", 0.0, 0.0),
    ("QUEIJO", 0.0, 0.0),
    ("SHOT RIBY", 0.0, 0.0),
    ("T BONE CARNEIRO", 0.0, 0.0),
    ("THIBON BOVINO", 0.0, 0.0),
    ("MAMINHA", 0.0, 0.0),
    ("LINGUIÇA CUIABANA", 0.0, 0.0),
    ("PERNIL DE CARNEIRO", 0.0, 0.0)
    ]
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        query = select(Meats)
        if not session.scalars(query).first():
            for meat, usage, rest in meats_list:
                session.add(Meats(name=meat, usage_kg=usage, rest_kg=rest))
            session.commit()

def create_user(username, password):
    with SessionLocal() as session:
        result = session.scalars(select(User).where(User.username == username)).first()
        if result: raise ValueError("Usuário ja existe")
        password_hash = generate_hash(password)
        new_user = User(username=username, hash_pass=password_hash, role="pending")
        session.add(new_user)
        session.commit()
        return {'created': True, 'user': username}

def authenticate_user(username, password):
    with SessionLocal() as session:
        user = session.scalars(select(User).where(User.username == username)).first()
        if not user or not verify_hash(password, user.hash_pass): raise ValueError("Usuário ou senha incorretos")
        token = create_access_token({"sub": user.username, "role": user.role})
        return {"access_token": token, "token_type": "bearer"}

def get_users():
    with SessionLocal() as session:
        results = session.scalars(select(User).order_by(User.id.desc())).all()
        return {{"username": result.username, "role": result.role} for result in results}

def update_user_role(username, new_role):
    with SessionLocal() as session:
        user = session.scalars(select(User).where(User.username == username)).first()
        if not user: raise ValueError("Usuário não encontrado")
        user.role = new_role
        session.commit()
def get_data():
    with SessionLocal() as session:
        results = session.scalars(select(Meats)).all()      
        return {result.name: {'usage_kg': result.usage_kg, 'rest_kg': result.rest_kg} for result in results}

def get_lot():
    with SessionLocal() as session:
        results = session.scalars(select(Lot).order_by(Lot.expiration_date.asc())).all()
        return [{'name':result.name,'initial_kg':result.initial_kg,'current_kg':result.current_kg,'entry_date':result.entry_date,'expiration_date':result.expiration_date,'is_active':result.is_active} for result in results]

def get_history():
    with SessionLocal() as session:
        results = session.scalars(select(History)).all()
        return [{'name': meat.name, 'value': meat.value, 'type': meat.type, 'date': meat.date, 'revertido': meat.is_reversed} for meat in results]

def add_lot(name, value, expiration_date):
    with SessionLocal() as session:
        meat = session.scalars(select(Meats).where(Meats.name == name)).first()
        if not meat: raise ValueError('Nome invalido')
        new_lot = Lot(name=name, initial_kg=value, current_kg=value, expiration_date=expiration_date)
        session.add(new_lot)
        session.commit()
        session.refresh(new_lot)
        return{'id': new_lot.id, 'name': new_lot.name, 'initial_kg': new_lot.initial_kg, 'current_kg': new_lot.current_kg, 'expiration_date': new_lot.expiration_date}
        
def add_usage(name, value):
    with SessionLocal() as session:
        meat = session.scalars(select(Meats).where(Meats.name == name)).first()
        if not meat: raise ValueError('Nome invalido')
        query = session.scalars(select(Lot).where(Lot.name == name, Lot.is_active == True).order_by(Lot.expiration_date.asc())).all()
        if not query: raise ValueError('Lote indisponivel')
        result = sum(lot.current_kg for lot in query)
        if value > result: raise ValueError('Valor insuficiente no estoque')
        remain = value
        for lot in query:
            if lot.current_kg <= remain:
                session.add(History(name=name, type='usado', value=lot.current_kg, lot_id=lot.id))
                remain -= lot.current_kg        
                lot.current_kg = 0
                lot.is_active = False         
            elif lot.current_kg > remain:
                session.add(History(name=name, type='usado', value=remain, lot_id=lot.id))
                lot.current_kg -= remain
                remain = 0
                break
        meat.usage_kg += value
        session.commit()
        return {'name': name, 'value': value}
              
def add_rest(name, value):
    with SessionLocal() as session:
        meat = session.scalars(select(Meats).where(Meats.name == name)).first()
        if not meat: raise ValueError('Nome invalido')          
        meat.rest_kg += value
        session.add(History(name=name, type='sobra', value=value))
        session.commit()
        return {'name': name, 'value': value}
            
def reset():
    with SessionLocal() as session:
        query_values = select(Meats.name, Meats.usage_kg, Meats.rest_kg)
        values = session.execute(query_values).all()
        file = pdf_generate(values)
        session.execute(
            update(Meats).values(
                usage_kg=0.0,
                rest_kg=0.0
            )
        )
        session.commit()
        return file
def reverse():
    with SessionLocal() as session:
        last = session.scalars(select(History).where(History.is_reversed == False).order_by(History.id.desc())).first()
        if last:
            meat = session.scalars(select(Meats).where(Meats.name == last.name)).first()
            if last.type == 'usado':
                query_lot = session.scalars(select(Lot).where(Lot.id == last.lot_id)).first()
                if not query_lot: raise ValueError('Item invalido no estoque')
                query_lot.current_kg += last.value
                if query_lot.current_kg > 0: query_lot.is_active = True
                meat.usage_kg = meat.usage_kg - last.value
            elif last.type == 'sobra':
                meat.rest_kg = meat.rest_kg - last.value
            last.is_reversed = True
            session.commit()
            return {'name': last.name, 'value': last.value}
        raise ValueError('Nenhum item no historico')



            

    
          
               

     
        




