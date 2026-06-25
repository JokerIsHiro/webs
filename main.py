import datetime
import sys
import os
import traceback
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from qfluentwidgets import FluentWindow, Theme, setTheme, FluentIcon

from database import DatabaseManager
from styles import MAIN_WINDOW_STYLE, TITLEBAR_BUTTONS_STYLE

# Importamos desde el __init__.py de la carpeta views
from views import DashboardPanel, CRMPanel, SQLPanel, SEOPanel, HTMLPanel

from utils import stats_bus
from views.config_panel import ConfigPanel

# CONFIGURACIÓN DE RUTAS PARA EJECUTABLE
if getattr(sys, 'frozen', False):
    # Si es un ejecutable, el directorio raíz es sys._MEIPASS
    base_path = sys._MEIPASS
else:
    # Si es el script .py, el directorio es el actual
    base_path = os.path.dirname(os.path.abspath(__file__))

# Añadir el directorio base al path de Python para que encuentre views, utils, etc.
sys.path.append(base_path)

class MainWindow(FluentWindow):
    def __init__(self):
        super().__init__()
        # Importante para el renderizado limpio
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        
        setTheme(Theme.DARK)
        self.db_manager = DatabaseManager()

        # Estilo de la barra de título
        for btn in [self.titleBar.minBtn, self.titleBar.maxBtn, self.titleBar.closeBtn]:
            btn.setStyleSheet(TITLEBAR_BUTTONS_STYLE)

        # Inicializar interfaces
        self.dashboard_interface = DashboardPanel(self.db_manager, self)
        self.crm_interface = CRMPanel(self.db_manager, self)
        self.sql_interface = SQLPanel(self.db_manager, self)
        self.seo_interface = SEOPanel(self.db_manager, self)
        self.html_interface = HTMLPanel(self)
        self.config_interface = ConfigPanel(self)

        self.init_navigation()
        self.init_window()
        
        # --- CONEXIONES DE SEÑALES GLOBALES ---
        # 1. Escuchar actualizaciones de contadores (SQL, SEO, etc)
        stats_bus.actualizar_dashboard.connect(self.actualizar_stats_interfaz)
        
        # 2. Escuchar cambios de servidor desde el CRMPanel
        stats_bus.conexion_cambiada.connect(self.actualizar_servidor_interfaz)

    def actualizar_servidor_interfaz(self, nombre_servidor):
        """Actualiza la tarjeta especial de conexión en el dashboard."""
        self.dashboard_interface.card_conn.actualizar_valor(nombre_servidor)

    def actualizar_stats_interfaz(self, id_contador, nuevo_valor):
        """Actualiza las tarjetas de conteo numérico."""
        if id_contador in self.dashboard_interface.cards:
            datos = self.dashboard_interface.cards[id_contador]
            tarjeta = datos["widget"]
            sufijo = datos["sufijo"]
            tarjeta.actualizar_valor(f"{nuevo_valor}{sufijo}")
            
    def init_navigation(self):
        # Estilos de navegación para evitar bordes blancos
        self.navigationInterface.setStyleSheet("background: transparent; border: none;")
        self.stackedWidget.setStyleSheet("background: transparent; border: none;")

        self.addSubInterface(self.dashboard_interface, FluentIcon.HOME, "Dashboard")
        self.addSubInterface(self.crm_interface, FluentIcon.PEOPLE, "Usuarios Cloud")
        self.addSubInterface(self.sql_interface, FluentIcon.LIBRARY, "Generador SQL")
        self.addSubInterface(self.seo_interface, FluentIcon.GLOBE, "Simulador SEO")
        self.addSubInterface(self.html_interface, FluentIcon.CODE, "Constructor HTML")
        self.addSubInterface(self.config_interface, FluentIcon.SETTING, "Generador Configuración")

    def init_window(self):
        self.resize(1350, 900)
        self.setWindowTitle("Herramientas Justificaciones")
        self.setStyleSheet(f"MainWindow {{ {MAIN_WINDOW_STYLE} }}")
        
        # Centrar ventana
        desktop = QApplication.primaryScreen().availableGeometry()
        self.move((desktop.width() - self.width()) // 2, (desktop.height() - self.height()) // 2)
        self.show()

def log_uncaught_exceptions(ex_cls, ex, tb):
    """Captura errores que harían que la app se cerrara de golpe"""
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    log_path = os.path.join(desktop, "error_log_asistente.txt")
    
    error_msg = "".join(traceback.format_exception(ex_cls, ex, tb))
    
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(f"\n--- ERROR DETECTADO: {datetime.now()} ---\n")
        f.write(error_msg)
        f.write("-" * 40 + "\n")

    # Opcional: mostrar un mensaje antes de morir
    print(error_msg) 

# Asignar el capturador al sistema
sys.excepthook = log_uncaught_exceptions

if __name__ == '__main__':
    app = QApplication(sys.argv)
    main_win = MainWindow()
    sys.exit(app.exec())