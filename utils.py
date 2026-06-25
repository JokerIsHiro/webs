import shelve
import os
import dbm.sqlite3
from PyQt6.QtCore import QObject, pyqtSignal


def obtener_ruta_db():
    # Buscamos la carpeta de datos de aplicación del usuario (AppData/Roaming)
    app_data = os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')), "SEO_Suite_Pro")
    
    # Si la carpeta no existe, la creamos
    if not os.path.exists(app_data):
        os.makedirs(app_data)
        
    return os.path.join(app_data, "contador_datos")


DB_PATH = obtener_ruta_db()


class ComunicadorGlobal(QObject):
    actualizar_dashboard = pyqtSignal(str, int)
    conexion_cambiada = pyqtSignal(str)


stats_bus = ComunicadorGlobal()

CLAVES = {"SQL": "cnt_sql_archivos", "SEO": "cnt_seo_keywords"}

def obtener_ruta_db():
    # Buscamos la carpeta de datos de aplicación del usuario (AppData/Roaming)
    app_data = os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')), "SEO_Suite_Pro")
    
    # Si la carpeta no existe, la creamos
    if not os.path.exists(app_data):
        os.makedirs(app_data)
        
    return os.path.join(app_data, "contador_datos")

# 4. FUNCIONES DE PERSISTENCIA
def obtener_conteo(id_contador):
    """Lee el valor del disco usando el ID (SQL, SEO, etc.)"""
    clave_real = CLAVES.get(id_contador, id_contador)
    with shelve.open(DB_PATH) as db:
        return db.get(clave_real, 0)


def incrementar_conteo(id_contador, cantidad=1):
    """Suma al disco y retorna el nuevo total"""
    clave_real = CLAVES.get(id_contador, id_contador)
    with shelve.open(DB_PATH) as db:
        nuevo_total = db.get(clave_real, 0) + cantidad
        db[clave_real] = nuevo_total
        return nuevo_total


def guardar_ultima_conexion(nombre):
    with shelve.open(DB_PATH) as db:
        db["ultima_db"] = nombre


def obtener_ultima_conexion():
    with shelve.open(DB_PATH) as db:
        return db.get("ultima_db", "Sin conexiones")
