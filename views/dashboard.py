from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel
from qfluentwidgets import SubtitleLabel, StrongBodyLabel, CaptionLabel, IconWidget, FluentIcon
from styles import MAIN_WINDOW_STYLE, COLOR_SUPERFICIE, COLOR_BORDE, COLOR_ACENTO, CARD_DASHBOARD_STYLE
from utils import obtener_conteo, obtener_ultima_conexion

class StatCard(QFrame):
    def __init__(self, title, value, icon, parent=None):
        super().__init__(parent)
        self.setFixedSize(220, 100)
        
        # Estilo quirúrgico para la tarjeta
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {COLOR_SUPERFICIE};
                border: 1px solid {COLOR_BORDE};
                border-radius: 12px;
            }}
            QLabel {{
                background: transparent !important;
                border: none;
            }}
        """)
        
        layout = QHBoxLayout(self)
        
        # Icono
        icon_widget = IconWidget(icon, self)
        icon_widget.setFixedSize(30, 30)
        icon_widget.setProperty("tintColor", COLOR_ACENTO)
        
        # Textos
        v_layout = QVBoxLayout()
        self.val_label = QLabel(value)
        self.val_label.setStyleSheet("font-size: 18px; font-weight: bold; color: white;")
        
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet("font-size: 12px; color: #888;")
        
        v_layout.addWidget(self.val_label)
        v_layout.addWidget(self.title_label)
        
        layout.addWidget(icon_widget)
        layout.addLayout(v_layout)
        
    def actualizar_valor(self, nuevo_valor):
        """Permite cambiar el texto del valor desde fuera."""
        self.val_label.setText(nuevo_valor)

class DashboardPanel(QWidget):
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent=parent)
        self.setObjectName("dashboard_panel")
        self.db_manager = db_manager
        
        self.cards = {}
        
        self.setStyleSheet("background: transparent;") # Evita picos
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        
        # Header
        title = QLabel("Panel de Control")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: white; background: transparent;")
        layout.addWidget(title)
        
        configuracion_cards = [
            ('SQL', "Registros SQL", FluentIcon.LIBRARY, " Registros Generados"),
            ('SEO', "Keywords SEO", FluentIcon.GLOBE, " Palabras Procesadas"),
            ('HTML', "Reportes HTML", FluentIcon.CODE, " List."),
            ('CRM', "Usuarios Cloud", FluentIcon.PEOPLE, " Usu.")
        ]

        # Cards
        h_layout = QHBoxLayout()
        
        last_db = obtener_ultima_conexion()
        
        # Creamos la tarjeta de conexión (la guardamos en self para actualizarla por señal)
        self.card_conn = StatCard("Servidor CRM Actual", last_db, FluentIcon.LIBRARY)
        # Le damos un ancho un poco mayor si el hostname es largo
        self.card_conn.setFixedWidth(280) 
        h_layout.addWidget(self.card_conn)
        
        for id_cnt, titulo, icono, sufijo in configuracion_cards:
            # 1. Obtenemos el valor inicial del disco
            valor = obtener_conteo(id_cnt)
            
            # 2. Creamos la tarjeta
            card = StatCard(titulo, f"{valor}{sufijo}", icono)
            
            # 3. La guardamos en el diccionario para encontrarla luego
            # Guardamos la tarjeta Y su sufijo para saber cómo formatearla
            self.cards[id_cnt] = {"widget": card, "sufijo": sufijo}
            
            # 4. La añadimos a la interfaz
            h_layout.addWidget(card)
            
        h_layout.addStretch()
        layout.addLayout(h_layout)
        
        # Frame de actividad
        self.activity_frame = QFrame()
        self.activity_frame.setObjectName("activity_frame")
        self.activity_frame.setStyleSheet(CARD_DASHBOARD_STYLE)
        self.activity_frame.setFixedHeight(300)
        
        act_layout = QVBoxLayout(self.activity_frame)
        act_layout.addWidget(QLabel("Resumen de Herramientas Activas"))
        
        layout.addWidget(self.activity_frame)
        layout.addStretch()