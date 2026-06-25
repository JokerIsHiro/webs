import threading
import uuid
import random
import time
from datetime import datetime, timedelta

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFileDialog,
    QScrollArea,
    QLabel,
    QFrame,
    QGraphicsOpacityEffect,
)
from PyQt6.QtCore import (
    Qt,
    QObject,
    QTimer,
    pyqtSignal,
    QPropertyAnimation,
    QEasingCurve,
    QRect,
    QPoint,
)
from qfluentwidgets import MessageBoxBase, SubtitleLabel, LineEdit, PrimaryPushButton, StrongBodyLabel

# Importamos estilos y componentes personalizados
from styles import MAIN_WINDOW_STYLE, COLOR_TEXTO, COLOR_SUPERFICIE
from components.calendar import CustomCalendar
from utils import incrementar_conteo, stats_bus

class CreateUserDialog(MessageBoxBase):
    """Diálogo moderno para configurar un nuevo usuario SQL."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.titleLabel = SubtitleLabel("Configurar Nuevo Usuario", self)
        
        # En MessageBoxBase, el contenido personalizado se añade a 'self.viewLayout'
        # Si 'viewLayout' no existe, lo creamos sobre el espacio disponible
        if not hasattr(self, 'viewLayout'):
            self.viewLayout = QVBoxLayout(self.viewWidget)
        
        self.viewLayout.setSpacing(10)
        self.viewLayout.setContentsMargins(0, 10, 0, 10)
        
        # Campo ID
        self.viewLayout.addWidget(StrongBodyLabel("ID del Usuario (Código):"))
        self.id_input = LineEdit(self)
        self.id_input.setPlaceholderText("Ej: 105")
        self.viewLayout.addWidget(self.id_input)

        # Campo Nombre
        self.viewLayout.addWidget(StrongBodyLabel("Nombre Completo:"))
        self.name_input = LineEdit(self)
        self.name_input.setPlaceholderText("Ej: Jose Manuel")
        self.viewLayout.addWidget(self.name_input)

        # Campo uNombre
        self.viewLayout.addWidget(StrongBodyLabel("uNombre (Username):"))
        self.uname_input = LineEdit(self)
        self.uname_input.setPlaceholderText("Ej: jmanuel")
        self.viewLayout.addWidget(self.uname_input)

        # Configuración de botones (vienen por defecto en MessageBoxBase)
        self.yesButton.setText('Generar Usuario y Logs')
        self.cancelButton.setText('Solo Logs')
        
        self.widget.setMinimumWidth(380)

    def get_data(self):
        return (
            self.id_input.text().strip(),
            self.name_input.text().strip(),
            self.uname_input.text().strip()
        )

class SQLSignals(QObject):
    """Sistema de señales para comunicación entre el hilo de trabajo y la UI."""

    escribir_linea = pyqtSignal(str)
    proceso_terminado = pyqtSignal()
    actualizar_contador = pyqtSignal(int)


class LogLine(QLabel):
    """Widget de línea individual para aplicar QPropertyAnimation."""

    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(
            """
            color: {COLOR_TEXTO}; 
            font-family: 'Consolas', 'Monospace'; 
            font-size: 13px; 
            background: transparent;
            border: none;
        """
        )
        self.setFixedHeight(34)
        self.setContentsMargins(5, 0, 5, 0)

        # Efecto de opacidad para la animación
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        self.opacity_effect.setOpacity(0)

    def animar_pop(self):
        """Efecto Fade + Slide lateral."""
        self.ani_fade = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.ani_fade.setDuration(150)
        self.ani_fade.setStartValue(0)
        self.ani_fade.setEndValue(1)

        self.ani_slide = QPropertyAnimation(self, b"pos")
        self.ani_slide.setDuration(250)
        self.ani_slide.setEasingCurve(QEasingCurve.Type.OutCubic)

        pos_final = self.pos()
        self.ani_slide.setStartValue(QPoint(pos_final.x() - 15, pos_final.y()))
        self.ani_slide.setEndValue(pos_final)

        self.ani_fade.start()
        self.ani_slide.start()


class SQLPanel(QWidget):
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent=parent)
        self.setObjectName("sql_panel")
        self.db_manager = db_manager

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self.setFocusPolicy(Qt.FocusPolicy.ClickFocus)

        # Inicializar señales
        self.signals = SQLSignals()
        self.signals.escribir_linea.connect(self.agregar_al_log)
        self.signals.proceso_terminado.connect(self.finalizar_interfaz)

        # Aplicar fondo principal
        self.setStyleSheet(MAIN_WINDOW_STYLE)

        # Layout Principal
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 40)
        layout.setSpacing(2)

        layout.addWidget(
            SubtitleLabel("Generador SQL - Selección de Rango de Usuarios")
        )

        # --- FILA SUPERIOR: INPUT Y BOTÓN ---
        input_btn_layout = QHBoxLayout()
        self.user_input = LineEdit()
        self.user_input.setPlaceholderText("ID o Rango (ej: 101-110)")

        self.btn_gen = PrimaryPushButton("Generar Archivo .SQL")
        self.btn_gen.setFixedWidth(200)
        self.btn_gen.clicked.connect(self.ejecutar)

        input_btn_layout.addWidget(self.user_input)
        input_btn_layout.addWidget(self.btn_gen)
        layout.addLayout(input_btn_layout)

        # --- CALENDARIOS ---
        cals_main_layout = QHBoxLayout()

        col_inicio = QVBoxLayout()
        col_inicio.addWidget(StrongBodyLabel("FECHA INICIO"))
        self.frame_start = self._crear_contenedor_calendario()
        self.cal_start = CustomCalendar(self.frame_start)
        self.frame_start.layout().addWidget(self.cal_start)
        col_inicio.addWidget(self.frame_start)

        col_fin = QVBoxLayout()
        col_fin.addWidget(StrongBodyLabel("FECHA FIN"))
        self.frame_end = self._crear_contenedor_calendario()
        self.cal_end = CustomCalendar(self.frame_end)
        self.frame_end.layout().addWidget(self.cal_end)
        col_fin.addWidget(self.frame_end)

        cals_main_layout.addLayout(col_inicio)
        cals_main_layout.addLayout(col_fin)
        layout.addLayout(cals_main_layout)

        # --- CONSOLA RETRO (SCROLLBAR SMOOTH Y ELEGANTE) ---
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)

        self.scroll_area.setStyleSheet(
            """
            QScrollArea {
                background-color: #0c0c0c;
                border: 1px solid #1a1a1a;
                border-radius: 4px;
            }
            QScrollBar:vertical {
                border: none;
                background: #0c0c0c;
                width: 6px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #333;
                min-height: 20px;
                border-radius: 3px;
            }
            QScrollBar::handle:vertical:hover {
                background: #00ff00;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: none; }
            QWidget { background-color: #0c0c0c; }
        """
        )

        self.container_log = QWidget()
        self.layout_log = QVBoxLayout(self.container_log)
        self.layout_log.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.layout_log.setContentsMargins(15, 15, 15, 15)
        self.layout_log.setSpacing(2)

        self.scroll_area.setWidget(self.container_log)
        layout.addWidget(self.scroll_area)

        # Motor de Smooth Scroll
        self.scroll_ani = QPropertyAnimation(
            self.scroll_area.verticalScrollBar(), b"value"
        )
        self.scroll_ani.setDuration(250)
        self.scroll_ani.setEasingCurve(QEasingCurve.Type.OutCubic)
        
    def generadorClave(self, numeroCaracteres=10):
        """Genera la clave alfanumérica para la tabla de usuarios."""
        chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890'
        return ''.join(random.choice(chars) for _ in range(numeroCaracteres))
        
    def _crear_contenedor_calendario(self):
        frame = QFrame()
        frame.setStyleSheet(f"background-color: {COLOR_SUPERFICIE}; border: 1px solid #252525; border-radius: 8px;")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(5, 5, 5, 5)
        return frame

    def agregar_al_log(self, texto):
        """Añade línea, anima y desliza el scroll suavemente."""
        linea = LogLine(texto)
        self.layout_log.addWidget(linea)

        QTimer.singleShot(10, linea.animar_pop)
        QTimer.singleShot(20, self.update_smooth_scroll)

    def update_smooth_scroll(self):
        v_bar = self.scroll_area.verticalScrollBar()
        self.scroll_ani.stop()
        self.scroll_ani.setStartValue(v_bar.value())
        self.scroll_ani.setEndValue(v_bar.maximum())
        self.scroll_ani.start()

    def finalizar_interfaz(self):
        """Reactiva el botón para nuevas generaciones."""
        self.btn_gen.setText("Generar Archivo .SQL")
        self.btn_gen.setEnabled(True)
    
    def ejecutar(self):     
        import os
        
        # 1. Validación de entrada principal
        val = self.user_input.text().strip()
        if not val:
            self.agregar_al_log("❌ Error: Introduce un Código o Rango.")
            return

        # 2. Configuración de la Ruta de Red
        network_path = r"\\192.168.1.131\e\KIT DIGITAL\SQL"
        
        # Comprobamos si la ruta de red existe para decidir la carpeta inicial
        if os.path.exists(network_path):
            initial_dir_logs = os.path.join(network_path, "historico_logins.sql")
            self.agregar_al_log("🔗 Conectado a la ruta de red del servidor.")
        else:
            initial_dir_logs = "historico_logins.sql"
            self.agregar_al_log("⚠️ Nota: Servidor no accesible. Se guardará en local.")

        # 3. Diálogo de Configuración de Usuario
        user_data = None
        dialog = CreateUserDialog(self)
        if dialog.exec():
            u_id, u_name, u_uname = dialog.get_data()
            if all([u_id, u_name, u_uname]):
                user_data = {"id": u_id, "nombre": u_name, "unombre": u_uname}
                self.user_input.setText(u_id) # Sincronizar ID

        # 4. Selección de archivo para LOGS
        path_logs, _ = QFileDialog.getSaveFileName(
            self, 
            "Guardar SQL de LOGS", 
            initial_dir_logs, 
            "Archivos SQL (*.sql)"
        )

        if not path_logs:
            self.agregar_al_log("🚫 Operación cancelada por el usuario.")
            return

        # 5. Selección de archivo para NUEVO USUARIO (Si aplica)
        path_user = None
        if user_data:
            # Sugerimos guardar también en la red si está disponible
            if os.path.exists(network_path):
                initial_dir_user = os.path.join(network_path, f"usuario_{user_data['id']}.sql")
            else:
                initial_dir_user = f"usuario_{user_data['id']}.sql"

            path_user, _ = QFileDialog.getSaveFileName(
                self, 
                "Guardar SQL de NUEVO USUARIO", 
                initial_dir_user, 
                "Archivos SQL (*.sql)"
            )

        # 6. Preparar Interfaz para el proceso
        self.btn_gen.setEnabled(False)
        self.btn_gen.setText("Generando...")

        # Limpiar consola visual
        while self.layout_log.count():
            item = self.layout_log.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # 7. Lanzar hilo de trabajo (Worker)
        threading.Thread(
            target=self.worker, 
            args=(path_logs, path_user, user_data), 
            daemon=True
        ).start()

    def worker(self, path_logs, path_user, user_data):
        try:
            import os
            import uuid
            import time
            from datetime import datetime, timedelta

            val = self.user_input.text().strip()
            if "-" in val:
                p1, p2 = val.split("-")
                codigos = list(range(int(p1), int(p2) + 1))
            else:
                codigos = [int(val)]

            qs, qe = self.cal_start.selectedDate(), self.cal_end.selectedDate()
            fecha_inicio = datetime(qs.year(), qs.month(), qs.day())
            fecha_fin = datetime(qe.year(), qe.month(), qe.day())

            # --- PARTE 1: GENERAR SQL DE USUARIO ---
            if user_data and path_user:
                clave_u = self.generadorClave()
                sql_usuario = (
                    f"INSERT INTO usuario (clave, codigo, nombre, unombre) VALUES "
                    f"('{clave_u}', '{user_data['id']}', '{user_data['nombre']}', '{user_data['unombre'].upper()}');"
                )
                with open(path_user, "w", encoding="utf-8") as f_u:
                    f_u.write(sql_usuario)
                self.signals.escribir_linea.emit(f"👤 SQL Usuario guardado en: {os.path.basename(path_user)}")

            # --- PARTE 2: GENERAR SQL DE LOGS ---
            consultas_logs = []
            resumen_verificacion = []
            fecha_actual = fecha_inicio

            while fecha_actual <= fecha_fin:
                # Filtrar fines de semana y días excluidos
                if (fecha_actual.weekday() < 5 and fecha_actual.strftime("%m-%d") not in self.cal_start.excluidos):
                    for usuario in codigos:
                        dt_obj = fecha_actual.replace(
                            hour=9,
                            minute=random.randint(0, 59),
                            second=random.randint(0, 59),
                        )
                        dt_str = dt_obj.strftime("%Y-%m-%d %H:%M:%S")
                        clave_log = str(uuid.uuid4())
                        
                        # Tu estructura específica de tabla 'historico'
                        consulta = (f"('{clave_log}', '{dt_str}', 'SRVEUROMETRICS', '192.168.1.159', "
                                   f"{usuario}, 0, 'login', 'login', 0, 'login', 0)")
                        consultas_logs.append(consulta)
                        resumen_verificacion.append(f"🟢 ID {usuario} | {dt_str}")

                fecha_actual += timedelta(days=1)

            if not consultas_logs:
                self.signals.escribir_linea.emit("⚠️ No hay registros para las fechas seleccionadas.")
                return

            # Escritura física del archivo de LOGS
            cabecera_logs = "INSERT INTO historico (clave, fecha, maquina, ip, usuario, tabla, nombre, unombre, accion, accnombre, baja) VALUES \n"
            cuerpo_logs = ",\n".join(consultas_logs)
            
            with open(path_logs, "w", encoding="utf-8") as f_l:
                f_l.write(f"{cabecera_logs}{cuerpo_logs};")
                
            # Actualizar contadores del Dashboard
            n = incrementar_conteo('SQL')
            stats_bus.actualizar_dashboard.emit('SQL', n)

            self.signals.escribir_linea.emit(f"📝 SQL Logs guardado exitosamente.")
            time.sleep(0.5)

            # Volcado visual en la consola retro
            for linea in resumen_verificacion:
                self.signals.escribir_linea.emit(linea)
                # Ajustar velocidad según volumen
                delay = 0.02 if len(resumen_verificacion) > 100 else 0.05
                time.sleep(delay)

            self.signals.escribir_linea.emit(f"\n✨ PROCESO COMPLETADO: {len(consultas_logs)} registros.")

        except Exception as e:
            self.signals.escribir_linea.emit(f"❌ Error en el hilo: {str(e)}")
        finally:
            self.signals.proceso_terminado.emit()