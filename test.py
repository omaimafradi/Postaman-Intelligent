

from sqlalchemy import create_engine , text,Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base




objet={
  "idclient": 2,
  "nom": "oumaima",
  "prenom": "fradi",
  "email": "omaima.fradi@polytechnicien.tn"
 
}

DATABASE_URL = "mysql+pymysql://root:root123@127.0.0.1:3306/stage"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
class Client(Base):
    __tablename__ = "clients"
    idclient = Column(Integer, primary_key=True)
    nom = Column(String(45))
    prenom = Column(String(45))
    email = Column(String(100))
try:
    with engine.connect() as conn:
        print("✅ Connexion réussie à MySQL !")
except Exception as e:
    print("❌ Erreur de connexion :", e)
session = SessionLocal()
client = Client(idclient=objet['idclient'],nom=objet['nom'],prenom=objet['prenom'], email=objet['email'])
session.add(client)
session.commit()
session.refresh(client)
session.close()
