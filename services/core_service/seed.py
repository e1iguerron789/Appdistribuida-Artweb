import models
from database import SessionLocal, engine

# Datos de Arte para ArtConnects
data_to_seed = {
    "Artes Visuales": ["Pintura", "Escultura", "Fotografía", "Instalaciones", "Arte Digital"],
    "Artes Escénicas": ["Teatro", "Danza Contemporánea", "Ballet", "Performance", "Circo"],
    "Música": ["Conciertos", "Festivales", "Recitales", "Jazz / Blues", "Música Clásica"],
    "Cine y Literatura": ["Cine Independiente", "Documentales", "Poesía", "Lanzamiento de Libros"],
    "Diseño y Arquitectura": ["Ferias de Diseño", "Moda", "Recorridos Arquitectónicos"]
}

def run_seed():
    print("🎨 Iniciando carga del catálogo de ArtConnects...")
    
    # Crear sesión directa con la base de datos
    db = SessionLocal()
    
    try:
        for cat_nombre, opciones in data_to_seed.items():
            # 1. Buscar o Crear Categoría
            categoria = db.query(models.CategoriaInteres).filter_by(nombre=cat_nombre).first()
            
            if not categoria:
                categoria = models.CategoriaInteres(nombre=cat_nombre)
                db.add(categoria)
                db.commit()
                db.refresh(categoria)
                print(f"✅ Categoría creada: {cat_nombre}")
            else:
                print(f"ℹ️ {cat_nombre} ya existe.")

            # 2. Crear sus Opciones
            for opt_nombre in opciones:
                existe_opt = db.query(models.OpcionInteres).filter_by(nombre=opt_nombre, categoria_id=categoria.id).first()
                
                if not existe_opt:
                    nueva_opt = models.OpcionInteres(nombre=opt_nombre, categoria_id=categoria.id)
                    db.add(nueva_opt)
                    print(f"   🔹 Opción agregada: {opt_nombre}")
        
        db.commit()
        print("\n✨ ¡Catálogo de Arte cargado con éxito!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    run_seed()