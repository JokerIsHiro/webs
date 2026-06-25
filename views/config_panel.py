import os
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFileDialog,
    QSpacerItem,
    QSizePolicy,
)
from PyQt6.QtCore import Qt
from qfluentwidgets import (
    FluentIcon,
    SubtitleLabel,
    LineEdit,
    PrimaryPushButton,
    TextEdit,
    InfoBar,
    CaptionLabel,
)


class ConfigPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setObjectName("instalador_panel")
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(12)

        layout.addWidget(SubtitleLabel("Generador de Ficheros SuiteCRM (Lógica U1/U2)"))
        
        # --- INPUTS ---
        # U1: Subdominio
        self.input_u1 = LineEdit()
        self.input_u1.setPlaceholderText("Subdominio (ej: cliente123)")
        layout.addWidget(CaptionLabel("Subdominio (u1):"))
        layout.addWidget(self.input_u1)

        # U2: Usuario (puede ser igual o distinto a u1)
        self.input_u2 = LineEdit()
        self.input_u2.setPlaceholderText("Usuario FTP/DB (dejar igual que u1 si es el mismo)")
        layout.addWidget(CaptionLabel("Usuario FTP/DB (u2):"))
        layout.addWidget(self.input_u2)

        # PASSWD: Contraseña
        self.input_pass = LineEdit()
        self.input_pass.setPlaceholderText("Contraseña para los accesos")
        layout.addWidget(CaptionLabel("Contraseña (passwd):"))
        layout.addWidget(self.input_pass)

        layout.addSpacing(10)

        # --- BOTONES ---
        btn_layout = QHBoxLayout()
        self.btn_preview = PrimaryPushButton("Generar Vista Previa")
        self.btn_preview.clicked.connect(self.actualizar_vista_previa)
        
        self.btn_save = PrimaryPushButton("Guardar Fichero")
        self.btn_save.setIcon(FluentIcon.SAVE)
        self.btn_save.clicked.connect(self.guardar_fichero)
        
        btn_layout.addWidget(self.btn_preview)
        btn_layout.addWidget(self.btn_save)
        layout.addLayout(btn_layout)

        # --- PREVIEW ---
        self.preview_text = TextEdit()
        self.preview_text.setReadOnly(True)
        layout.addWidget(self.preview_text)

    def construir_plantilla(self):
        u1 = self.input_u1.text().strip()
        u2_raw = self.input_u2.text().strip()
        passwd = self.input_pass.text().strip()

        if not all([u1, u2_raw, passwd]):
            return None

        # LÓGICA: Si u2 es igual a u1, usamos u1, si no u2.
        user_final = u1 if u2_raw == u1 else u2_raw

        return f"""{u1}.dspyme.com

ACCESO FTP
Usuario--> {user_final}
Contraseña-->  {passwd}

----------------------------------

Nombre de la base de datos-->  {u1}
Nombre de usuario de la base de datos--> {user_final}
Contraseña del usuario de la base de datos--> {passwd}
---------------------------------------------

URL OF SUITECRM INSTANCE-->https://{u1}.dspyme.com/public/

DATABASE CONFIGURATION
SuiteCRM Database User--> {user_final}
SuiteCRM Database User Password--> {passwd}
Host Name-->localhost
Database Name--> {u1}
Database Port-->3306

SITE CONFIGURATION
SuiteCRM Application Admin Name-->admin
SuiteCRM Admin User Password-->P1l4r@2014@"""

    def actualizar_vista_previa(self):
        contenido = self.construir_plantilla()
        if contenido:
            self.preview_text.setPlainText(contenido)
        else:
            InfoBar.warning("Campos vacíos", "Rellena u1, u2 y passwd.", parent=self)

    def guardar_fichero(self):
        contenido = self.construir_plantilla()
        if not contenido: return

        u1 = self.input_u1.text().strip()
        ruta, _ = QFileDialog.getSaveFileName(self, "Guardar TXT", f"CRM.txt", "Text (*.txt)")

        if ruta:
            try:
                with open(ruta, 'w', encoding='utf-8') as f:
                    f.write(contenido)
                InfoBar.success("Éxito", "Archivo guardado correctamente.", parent=self)
            except Exception as e:
                InfoBar.error("Error", str(e), parent=self)