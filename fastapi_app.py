from modules.loader import load_public
from modules.qa_chain import build_qa_chain
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.openapi.utils import get_openapi
from pydantic import BaseModel
from datetime import datetime, timedelta
import jwt
import ollama 
from pyinstrument import Profiler
from pydantic import BaseModel 
#bch yarf fast api eli bch yraja3 json body 

from sqlalchemy import create_engine , text,Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base


#connect to db 
DATABASE_URL = "mysql+pymysql://root:root123@127.0.0.1:3306/stage"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
try:
    with engine.connect() as conn:
        print("✅ Connexion réussie à MySQL !")
except Exception as e:
    print("❌ Erreur de connexion :", e)



class Client(Base):
    __tablename__ = "clients"
    idclient = Column(Integer, primary_key=True)
    nom = Column(String(45))
    prenom = Column(String(45))
    email = Column(String(100))

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True)
    nom = Column(String(100))
    prix = Column(Float)

class Order(Base):
    __tablename__ = "orders"

    idorders = Column(Integer, primary_key=True, index=True)
    total = Column(String(45), nullable=False)
    client_id = Column(Integer, ForeignKey("clients.idclient"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.idproduct"), nullable=False)


class ClientRequest(BaseModel):
    idclient: int
    nom: str
    prenom: str
    email: str
    
class OrderRequest(BaseModel):
    idorders: int
    total: str
    client_id: int
    product_id: int


app = FastAPI()
SECRET_KEY = "MY_SECRET_KEY"




@app.get("/test-db")
def test_db():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
            return {"status": "success", "message": "Connexion MySQL OK ✅"}
    except Exception as e:
        return {"status": "error", "message": str(e)}
    

    
@app.get("/clients")
def get_clients():
    session = SessionLocal()
    clients = session.query(Client).all()
    session.close()
    return clients

@app.post("/clients")
def create_client(client_data: ClientRequest):
    session = SessionLocal()
    client = client = Client(
        idclient=client_data.idclient,
        nom=client_data.nom,
        prenom=client_data.prenom,
        email=client_data.email
    )
    session.add(client)
    session.commit()
    session.refresh(client)
    session.close()
    return client

@app.get("/orders")
def get_orders():
    session = SessionLocal()
    orders = session.query(Order).all()
    session.close()
    return orders

@app.post("/orders")
def create_order(order_data: OrderRequest):
    session = SessionLocal()

    # Vérifier que le client existe
    client = session.query(Client).filter(Client.idclient == order_data.client_id).first()
    if not client:
        session.close()
        raise HTTPException(status_code=404, detail="Client not found")

    order = Order(
        idorders=order_data.idorders,
        total=order_data.total,
        client_id=order_data.client_id,
        product_id=order_data.product_id
    )
    session.add(order)
    session.commit()
    session.refresh(order)
    session.close()
    return order

# 📦 Modèles
class LoginRequest(BaseModel):
    username: str
    password: str

class AssistantRequest(BaseModel):
    question: str

# 🎟️ Route de login → Génère un JWT
@app.post("/login")
def login(req: LoginRequest):
    if req.username == "admin" and req.password == "admin123":
        token = jwt.encode({
            "sub": req.username,
            "exp": datetime.utcnow() + timedelta(hours=1)
        }, SECRET_KEY, algorithm="HS256")
        return {"token": token}
    else:
        raise HTTPException(status_code=401, detail="Invalid credentials")

# 🛡️ Vérification du token depuis header Authorization
def verify_token(authorization: str = Header(...)):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Bad Authorization header")
    token = authorization.split(" ")[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload["sub"]
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

# 📥 Chargement des docs et construction de la chaîne LLM
docs, api_url = load_public()

# 🤖 Assistant sécurisé
@app.post("/ask")
def ask_assistant(req: AssistantRequest, user: str = Depends(verify_token), authorization: str = Header(...)):
    with Profiler() as profiler:
        try:
            
            token = authorization.split(" ")[1]
            content = build_qa_chain(docs=docs, api_url=api_url, req=req)
            return content

        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
        
    profiler.print()

# 🔐 Swagger UI: bouton "Authorize"
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title="Assistant Auth API",
        version="1.0.0",
        description="Assistant avec authentification JWT",
        routes=app.routes,
    )
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
    }
    for path in openapi_schema["paths"]:
        for method in openapi_schema["paths"][path]:
            if method in ["post", "get", "put", "delete"]:
                openapi_schema["paths"][path][method]["security"] = [{"BearerAuth": []}]
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi
