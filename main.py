from fastapi import FastAPI, HTTPException, Depends
import models, schmemas, auth
from db import SessionLocal, engine
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session
from tasks import router as task_router
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(task_router)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl = "login")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@app.post('/create_user')
def regester(user: schmemas.UserCreate, db : Session= Depends(get_db)):
    existing_user = db.query(models.User).filter(models.User.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already exists")
    
    hash_pass = auth.hash_password(user.password)
    new_user = models.User(
        name = user.name,
        email = user.email,
        password = hash_pass
    )
    db.add(new_user)
    db.commit()

    return {"message": "User Created Succesfully"}


@app.post("/login",response_model=schmemas.Tocken)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session=Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form.username).first()

    if not user or not auth.verify_password(form.password, user.password):
        raise HTTPException(status_code=400, detail="Invalid Credentials")
    
    tocken = auth.create_access_tocketn(data={"sub": user.email})

    return {"access_tocken": tocken}


def get_current_user(tocken: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    user_email = auth.get_current_user_email(tocken)
    user = db.query(models.User).filter(models.User.email == user_email).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    return user