from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./blog.db" #blog.db will be created automatically & Now we use sqlite but later Postgress and we will change only this and the rest sould be ok

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread":False} # sqlite specific because FastAPI can operate on multiple threads
    )

# SQLite di default vieta di usare una connessione in un thread diverso da quello che l'ha creata. 
# FastAPI esegue le route normali (def) in un pool di thread, 
# quindi quel controllo darebbe errori anche quando non c'è nessun problema reale. 
# Lo disattivo perché ogni richiesta ha la sua sessione (con get_db), 
# quindi due thread non condividono mai la stessa connessione nello stesso momento. 
# Con PostgreSQL questa opzione non serve.

# a session is a transaction with the database, every request gets its own session
# autocommit to false to have control of every commit, standard FastAPI pattern 
# e qualcosa va storto a metà, per esempio crei il post ma l'utente non esiste, 
# non salvi niente di parziale e puoi fare db.rollback(). Decido io quando salvare.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)  #autoflush=false -> so that sqlalchemy does not send query to the database on its own 

# modern version of SQLAlchemy for better type checking support
#Pylance capisce i tipi: sa che post.title è str e che user.posts è list[Post], quindi ti dà il completamento e ti segnala gli errori.
class Base(DeclarativeBase): 
    pass

#this function provides sessions to our route
def get_db():
    with SessionLocal() as db: #get context like opening a file
        yield db

# in models.py we create the model of our database