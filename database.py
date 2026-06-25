import os
import threading
import traceback
import pymysql
import uuid
import random
from datetime import datetime, date, time, timedelta
from PyQt6.QtCore import QObject, pyqtSignal


class DatabaseManager(QObject):
    mensaje_log = pyqtSignal(str)
    usuarios_listos = pyqtSignal(list)
    error_ocurrido = pyqtSignal(str)
    proceso_completado = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.connection = None
        # --- EL CANDADO PARA EVITAR EL ERROR DE HILOS ---
        self.lock = threading.Lock()

    def conectar(self, host, user, password):
        def tarea():
            try:
                conn = pymysql.connect(
                    host=host + ".dspyme.com",
                    user=user,
                    password=password,
                    database=host,
                    connect_timeout=7,
                    cursorclass=pymysql.cursors.DictCursor,
                )
                self.connection = conn
                self.mensaje_log.emit("✅ Conexión establecida con éxito.")

                # Al conectar, cargamos los usuarios inmediatamente
                self.obtener_usuarios()
            except Exception as e:
                self.error_ocurrido.emit(str(e))

        threading.Thread(target=tarea, daemon=True).start()

    def obtener_usuarios(self):
        """Consulta y refresca la lista de usuarios con seguridad de hilos"""
        if not self.connection:
            return

        def tarea():
            with self.lock:  # Solo un hilo a la vez usa la conexión
                try:
                    with self.connection.cursor() as cursor:
                        query = "SELECT first_name FROM users WHERE deleted = 0"
                        cursor.execute(query)
                        resultados = cursor.fetchall()
                        # Acceso por nombre de columna (DictCursor)
                        nombres = [str(fila["first_name"]) for fila in resultados]
                        self.usuarios_listos.emit(nombres)
                except Exception as e:
                    self.error_ocurrido.emit(f"Error al obtener usuarios: {str(e)}")

        threading.Thread(target=tarea, daemon=True).start()

    def crear_usuario_cloud(self, user_name, first_name, last_name):
        """Inserta un usuario y refresca la lista"""
        if not self.connection:
            self.error_ocurrido.emit("No hay conexión activa.")
            return

        def tarea():
            with self.lock:
                try:
                    with self.connection.cursor() as cursor:
                        query = """
                        INSERT INTO users (
                            id, user_name, user_hash, system_generated_password, pwd_last_changed, 
                            authenticate_id, sugar_login, first_name, last_name, is_admin, 
                            external_auth_only, receive_notifications, description, date_entered, 
                            date_modified, modified_user_id, created_by, status, employee_status, 
                            deleted, portal_only, show_on_employees
                        ) VALUES (
                            UUID(), %s, NULL, NULL, NULL, 
                            NULL, 1, %s, %s, 1, 
                            0, 1, NULL, NOW(), 
                            NOW(), '1', '1', 'Active', 'Active', 
                            0, 0, 1
                        )
                        """
                        cursor.execute(query, (user_name, first_name, last_name))
                        self.connection.commit()

                    self.mensaje_log.emit(
                        f"👤 Usuario '{user_name}' creado correctamente."
                    )
                    self.proceso_completado.emit()

                    # Refrescamos la lista dentro del mismo Lock
                    with self.connection.cursor() as cursor:
                        cursor.execute("SELECT first_name FROM users WHERE deleted = 0")
                        nombres = [str(r["first_name"]) for r in cursor.fetchall()]
                        self.usuarios_listos.emit(nombres)

                except Exception as e:
                    if self.connection:
                        self.connection.rollback()
                    self.error_ocurrido.emit(f"Error al crear usuario: {str(e)}")

        threading.Thread(target=tarea, daemon=True).start()

    def insertar_log_usuario(self, user_name, fecha_inicio, fecha_fin, dias_excluidos):
        if not self.connection:
            return

        def tarea():
            try:
                # 1. Primero bloqueamos solo para obtener los datos del usuario
                with self.lock:
                    with self.connection.cursor() as cursor:
                        cursor.execute(
                            "SELECT id, first_name, last_name FROM users WHERE first_name = %s",
                            (user_name,),
                        )
                        u = cursor.fetchone()

                if not u:
                    self.error_ocurrido.emit(f"No se encontró el usuario: {user_name}")
                    return

                user_id = u["id"]
                fullname = f"{u['first_name']} {u['last_name']}"
                curr = date(
                    fecha_inicio.year(), fecha_inicio.month(), fecha_inicio.day()
                )
                limit = date(fecha_fin.year(), fecha_fin.month(), fecha_fin.day())

                self.mensaje_log.emit(f"⚙️ Iniciando generación para {fullname}...")

                # 2. El bucle ahora entra y sale del lock en cada vuelta
                while curr <= limit:
                    fecha_str_md = curr.strftime("%m-%d")
                    if curr.weekday() < 5 and fecha_str_md not in dias_excluidos:

                        # BLOQUEAMOS SOLO PARA LA INSERCIÓN DE ESTE DÍA
                        with self.lock:
                            with self.connection.cursor() as cursor:
                                ip = self._generar_ip_publica()
                                h, m, s = (
                                    random.randint(9, 16),
                                    random.randint(0, 59),
                                    random.randint(0, 59),
                                )
                                login_dt = datetime.combine(
                                    curr, time(9, random.randint(0, 59), s)
                                )
                                segundos = random.randint(3600, 10800)
                                logout_dt = login_dt + timedelta(seconds=segundos)
                                session_time = str(timedelta(seconds=segundos))

                                query = """
                                INSERT INTO ht_login_tracker (
                                    id, name, date_entered, date_modified, modified_user_id, created_by,
                                    deleted, assigned_user_id, login_timestamp, logout_timestamp,
                                    user_session_time, ip_address, operating_system, browser
                                ) VALUES (UUID(), %s, NOW(), NOW(), %s, %s, 0, %s, %s, %s, %s, %s, 'Windows', 'Chrome')
                                """
                                cursor.execute(
                                    query,
                                    (
                                        fullname,
                                        user_id,
                                        user_id,
                                        user_id,
                                        login_dt,
                                        logout_dt,
                                        session_time,
                                        ip,
                                    ),
                                )
                                self.connection.commit()  # Commit inmediato para liberar la tabla

                        # Emitimos el log FUERA del with self.lock
                        self.mensaje_log.emit(f"✅ {curr} -> Insertado ({ip})")

                    curr += timedelta(days=1)

                self.mensaje_log.emit("✨ Proceso finalizado.")
                self.proceso_completado.emit()

            except Exception as e:
                self.error_ocurrido.emit(f"Error en generación: {str(e)}")
                desktop = os.path.join(os.path.expanduser("~"), "Desktop")
                with open(os.path.join(desktop, "sql_debug.txt"), "a") as f:
                    f.write(f"Fallo de conexión: {str(e)}\n")
                    f.write(traceback.format_exc() + "\n")

            self.error_ocurrido.emit(str(e))

        threading.Thread(target=tarea, daemon=True).start()

    def _generar_ip_publica(self):
        while True:
            o1, o2, o3, o4 = (
                random.randint(1, 254),
                random.randint(0, 255),
                random.randint(0, 255),
                random.randint(0, 255),
            )
            if (
                o1 == 10
                or (o1 == 172 and 16 <= o2 <= 31)
                or (o1 == 192 and o2 == 168)
                or o1 == 127
            ):
                continue
            return f"{o1}.{o2}.{o3}.{o4}"
