# services/core_service/main.py
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from typing import List
import models
import schemas
import auth_middleware  # <-- Importamos el middleware
from database import engine, get_db
from fastapi.middleware.cors import CORSMiddleware

models.Base.metadata.create_all(bind=engine)
app = FastAPI(title="Core Service - Gestión")

# Rutas Públicas (Cualquiera las ve para elegir sus intereses)


@app.get("/categorias", response_model=List[schemas.CategoriaResponse])
def get_categorias(db: Session = Depends(get_db)):
    return db.query(models.CategoriaInteres).all()


@app.get("/opciones", response_model=List[schemas.OpcionResponse])
def get_todas_las_opciones(db: Session = Depends(get_db)):
    return db.query(models.OpcionInteres).all()


@app.get("/mis-intereses", response_model=List[schemas.OpcionResponse])
def get_mis_intereses(
    db: Session = Depends(get_db),
    current_user: dict = Depends(auth_middleware.get_current_user)
):
    # Hacemos un JOIN para traer los datos de la opción y la categoría
    results = db.query(models.OpcionInteres).join(
        models.UserInteres, models.UserInteres.opcion_id == models.OpcionInteres.id
    ).filter(
        models.UserInteres.user_id == current_user["id"]
    ).all()
    return results

# Ruta Protegida: Usuario Logueado


@app.post("/mis-intereses")
def guardar_intereses(
    opciones_ids: List[int],
    db: Session = Depends(get_db),
    current_user: dict = Depends(auth_middleware.get_current_user),
):
    db.query(models.UserInteres).filter(models.UserInteres.user_id == current_user["id"]).delete()
    for opt_id in opciones_ids:
        nuevo = models.UserInteres(user_id=current_user["id"], opcion_id=opt_id)
        db.add(nuevo)
    db.commit()
    return {"msg": "Intereses actualizados"}

# RUTAS DE ADMINISTRADOR (Solo rol == 'admin')


@app.post("/admin/categorias", response_model=schemas.CategoriaResponse)
def create_category(
    cat: schemas.CategoriaCreate,
    db: Session = Depends(get_db),
    admin: dict = Depends(auth_middleware.get_admin_user),
):
    new_cat = models.CategoriaInteres(nombre=cat.nombre)
    db.add(new_cat)
    db.commit()
    db.refresh(new_cat)
    return new_cat


@app.post("/admin/opciones", response_model=schemas.OpcionResponse)
def create_option(
    opt: schemas.OpcionCreate,
    db: Session = Depends(get_db),
    admin: dict = Depends(auth_middleware.get_admin_user),
):
    new_opt = models.OpcionInteres(nombre=opt.nombre, categoria_id=opt.categoria_id)
    db.add(new_opt)
    db.commit()
    db.refresh(new_opt)
    return new_opt


@app.delete("/admin/categorias/{id}")
def delete_category(id: int, db: Session = Depends(get_db), admin: dict = Depends(auth_middleware.get_admin_user)):
    db.query(models.CategoriaInteres).filter(models.CategoriaInteres.id == id).delete()
    db.commit()
    return {"status": "borrado"}


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
