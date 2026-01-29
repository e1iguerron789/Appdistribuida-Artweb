from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import engine, Base, get_db
from fastapi.middleware.cors import CORSMiddleware
import models, schemas, auth_utils

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Auth Service")

ACCESS_TOKEN_EXPIRE_MINUTES = 10080

# services/auth_service/main.py
@app.post("/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(
        (models.User.email == user.email) | (models.User.username == user.username)
    ).first()
    
    if db_user:
        raise HTTPException(status_code=400, detail="Email o username ya registrado")

    hashed_pass = auth_utils.get_password_hash(user.password)

    new_user = models.User(
        name=user.name,
        username=user.username,
        email=user.email,
        password=hashed_pass,
        edad=user.edad,
        ciudad=user.ciudad,
       
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post("/login", response_model=schemas.Token)
def login(login_data: schemas.LoginRequest, db: Session = Depends(get_db)):
    # Buscar usuario por username
    user = db.query(models.User).filter(models.User.username == login_data.username).first()
    
    # Verificar existencia y contraseña
    if not user or not auth_utils.verify_password(login_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos"
        )

    # Crear el Token
    access_token = auth_utils.create_access_token(
        data={"sub": user.username, "id": user.id, "rol": user.rol}
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permite cualquier origen (para desarrollo)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)