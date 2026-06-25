import threading
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QListWidget, 
                             QTabWidget, QCalendarWidget, QFrame)
from PyQt6.QtCore import Qt, QTimer
from qfluentwidgets import (StrongBodyLabel, TextEdit, InfoBar, MessageBoxBase, 
                            SubtitleLabel, LineEdit, PrimaryPushButton, PushButton, FluentIcon)

# Importamos estilos y componentes
from styles import (MAIN_WINDOW_STYLE, TABS_STYLE, LISTA_CRM_STYLE, 
                    DIALOG_INPUTS_STYLE, CONSOLA_RETRO_STYLE, COLOR_FONDO_APP, 
                    COLOR_SUPERFICIE)
from components.calendar import CustomCalendar
from utils import guardar_ultima_conexion, stats_bus

# ============================================================
# 1. DIÁLOGO DE ADICIÓN DE USUARIOS
# ============================================================
class AddUserDialog(MessageBoxBase):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.titleLabel = SubtitleLabel("Añadir Nuevo Usuario", self)
        
        # Parámetros según tu procedimiento SQL
        self.user_name_input = LineEdit(self)
        self.first_name_input = LineEdit(self)
        self.last_name_input = LineEdit(self)

        for inp in [self.user_name_input, self.first_name_input, self.last_name_input]:
            inp.setStyleSheet(DIALOG_INPUTS_STYLE)

        self.user_name_input.setPlaceholderText("Usuario (input_user_name)")
        self.first_name_input.setPlaceholderText("Nombre")
        self.last_name_input.setPlaceholderText("Apellidos")

        self.viewLayout.addWidget(self.titleLabel)
        self.viewLayout.addWidget(self.user_name_input)
        self.viewLayout.addWidget(self.first_name_input)
        self.viewLayout.addWidget(self.last_name_input)

        self.yesButton.setText("Crear Usuario")
        self.cancelButton.setText("Cancelar")
        self.widget.setMinimumWidth(400)

# ============================================================
# 2. DIÁLOGO DE LOGIN (CONEXIÓN INICIAL)
# ============================================================
class LoginDatabaseDialog(MessageBoxBase):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.titleLabel = SubtitleLabel("Conexión a CRM", self)
        self.host_input = LineEdit(self)
        self.user_input = LineEdit(self)
        self.pass_input = LineEdit(self)

        for inp in [self.host_input, self.user_input, self.pass_input]:
            inp.setStyleSheet(DIALOG_INPUTS_STYLE)

        self.host_input.setPlaceholderText("Hostname")
        self.user_input.setPlaceholderText("Usuario")
        self.pass_input.setPlaceholderText("Contraseña")
        self.pass_input.setEchoMode(LineEdit.EchoMode.Password)

        self.viewLayout.addWidget(self.titleLabel)
        self.viewLayout.addWidget(self.host_input)
        self.viewLayout.addWidget(self.user_input)
        self.viewLayout.addWidget(self.pass_input)

        self.yesButton.setText("Conectar")
        self.cancelButton.setText("Cancelar")
        self.widget.setMinimumWidth(350)

# ============================================================
# 3. PANEL PRINCIPAL CRM
# ============================================================
class CRMPanel(QWidget):
    def __init__(self, db_manager, parent=None):
        super().__init__(parent=parent)
        self.db_manager = db_manager
        self.setObjectName("crm_panel")
        
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(f"background-color: {COLOR_FONDO_APP}; border: none;")

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(30, 30, 30, 30)

        self.tabs = QTabWidget()
        self.tabs.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.tabs.setStyleSheet(TABS_STYLE)

        # --- TAB USUARIOS CLOUD ---
        self.tab_usuarios = QWidget()
        self.tab_usuarios.setStyleSheet("background: transparent;")
        
        layout_horizontal = QHBoxLayout(self.tab_usuarios)
        layout_horizontal.setContentsMargins(0, 20, 0, 10)
        layout_horizontal.setSpacing(20)

        # Columna 1: Lista de Usuarios
        self.lista_usuarios = QListWidget()
        self.lista_usuarios.setFixedWidth(250)
        self.lista_usuarios.setStyleSheet(LISTA_CRM_STYLE)
        layout_horizontal.addWidget(self.lista_usuarios)

        # Columna 2: Calendarios e Historial
        layout_centro = QVBoxLayout()
        
        h_cal_box = QHBoxLayout()
        # Inicio
        v_inicio = QVBoxLayout()
        v_inicio.addWidget(StrongBodyLabel("FECHA INICIO"))
        self.frame_inicio = self._crear_contenedor_calendario()
        self.cal_inicio = CustomCalendar(self.frame_inicio)
        self.frame_inicio.layout().addWidget(self.cal_inicio)
        v_inicio.addWidget(self.frame_inicio)
        h_cal_box.addLayout(v_inicio)

        # Fin
        v_fin = QVBoxLayout()
        v_fin.addWidget(StrongBodyLabel("FECHA FIN"))
        self.frame_fin = self._crear_contenedor_calendario()
        self.cal_fin = CustomCalendar(self.frame_fin)
        self.frame_fin.layout().addWidget(self.cal_fin)
        v_fin.addWidget(self.frame_fin)
        h_cal_box.addLayout(v_fin)

        layout_centro.addLayout(h_cal_box)
        
        layout_acciones = QHBoxLayout()
        layout_acciones.setContentsMargins(0, 15, 0, 15)
        layout_acciones.setSpacing(15)
        
        self.btn_add_user = PushButton(FluentIcon.ADD, "Añadir Usuario")
        self.btn_add_user.setFixedWidth(200)
        self.btn_add_user.clicked.connect(self.abrir_dialogo_add_user)
        
        self.btn_generar = PrimaryPushButton(FluentIcon.COMPLETED, "Generar Log")
        self.btn_generar.setFixedWidth(200)
        self.btn_generar.clicked.connect(self.procesar_generacion_log)
        
        layout_acciones.addWidget(self.btn_generar)
        layout_acciones.addWidget(self.btn_add_user)
        
        layout_acciones.addStretch()
        
        layout_centro.addLayout(layout_acciones)

        # Consola integrada
        layout_centro.addWidget(StrongBodyLabel("LOGS DE PROCESO"))
        self.console = TextEdit()
        self.console.setReadOnly(True)
        self.console.setStyleSheet(CONSOLA_RETRO_STYLE)
        layout_centro.addWidget(self.console)
        
        layout_horizontal.addLayout(layout_centro)
        
        
        self.btn_new_connection = PushButton(FluentIcon.CONNECT, "Nueva Conexión")
        self.btn_new_connection.setFixedWidth(200)
        self.btn_new_connection.clicked.connect(self.solicitar_conexion)
        
        #layout_acciones.addWidget(self.btn_add_user)
        # layout_acciones.addWidget(self.btn_new_connection)
        # layout_acciones.addStretch()
        # layout_horizontal.addLayout(layout_acciones)

        # Tabs
        self.tabs.addTab(self.tab_usuarios, "Usuarios CRM")
        layout_principal.addWidget(self.btn_new_connection)
        layout_principal.addWidget(self.tabs)

        # Conexiones
        self.db_manager.usuarios_listos.connect(self.llenar_lista_usuarios)
        self.db_manager.error_ocurrido.connect(self.mostrar_error)
        self.db_manager.mensaje_log.connect(self.console.append)
        self.db_manager.proceso_completado.connect(self.finalizar_proceso)

    def _crear_contenedor_calendario(self):
        frame = QFrame()
        frame.setStyleSheet(f"background-color: {COLOR_SUPERFICIE}; border: 1px solid #252525; border-radius: 8px;")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(5, 5, 5, 5)
        return frame

    def llenar_lista_usuarios(self, nombres):
        """Filtra 'None' y carga la lista"""
        self.lista_usuarios.clear()
        filtrados = [str(n).strip() for n in nombres if n and str(n).strip().lower() != "none"]
        filtrados.sort()
        self.lista_usuarios.addItems(filtrados)

    def abrir_dialogo_add_user(self):
        d = AddUserDialog(self)
        if d.exec():
            u, f, l = d.user_name_input.text(), d.first_name_input.text(), d.last_name_input.text()
            if all([u, f, l]):
                threading.Thread(target=self.db_manager.crear_usuario_cloud, args=(u, f, l), daemon=True).start()

    def procesar_generacion_log(self):
        item = self.lista_usuarios.currentItem()
        if not item:
            InfoBar.warning("Error", "Selecciona un usuario", parent=self)
            return
        
        self.btn_generar.setEnabled(False)
        threading.Thread(
            target=self.db_manager.insertar_log_usuario,
            args=(item.text(), self.cal_inicio.selectedDate(), self.cal_fin.selectedDate(), self.cal_inicio.excluidos),
            daemon=True
        ).start()

    def finalizar_proceso(self):
        self.btn_generar.setEnabled(True)
        InfoBar.success("Éxito", "Operación terminada", parent=self)
        self.llenar_lista_usuarios

    def mostrar_error(self, e):
        self.btn_generar.setEnabled(True)
        InfoBar.error("Error", str(e), parent=self)

    def showEvent(self, event):
        super().showEvent(event)
        if not self.db_manager.connection:
            QTimer.singleShot(200, self.solicitar_conexion)

    def solicitar_conexion(self):
        w = LoginDatabaseDialog(self)
        if w.exec():
            h, u, p = w.host_input.text(), w.user_input.text(), w.pass_input.text()
            if h:
                # 1. Guardamos el Hostname en el disco (shelve)
                guardar_ultima_conexion(h)
                
                # 2. Emitimos la señal para que el Dashboard se actualice al instante
                stats_bus.conexion_cambiada.emit(h)
                
                # Lanzamos el hilo de conexión original
                threading.Thread(target=self.db_manager.conectar, args=(h, u, p), daemon=True).start()
