# ==========================================
# PALETA DE COLORES (Variables maestras)
# ==========================================
COLOR_FONDO_APP = "#121212"
COLOR_SUPERFICIE = "#1A1A1A"
COLOR_INPUTS = "#0A0A0A"
COLOR_ACENTO = "#0078D4"
COLOR_TEXTO = "#D0D0D0"
COLOR_BORDE = "#252525"
COLOR_ERROR = "#e81123"

# ==========================================
# 1. ESTILOS GENERALES (Limpieza de picos y textos)
# ==========================================
MAIN_WINDOW_STYLE = f"""
    QWidget {{
        background-color: {COLOR_FONDO_APP};
        color: {COLOR_TEXTO};
        border: none;
        outline: none;
    }}
    /* ELIMINA RECUADROS NEGROS EN TEXTOS */
    QLabel, QCheckBox, QRadioButton, QPushButton, StrongBodyLabel, SubtitleLabel, CaptionLabel {{
        background-color: transparent !important;
        border: none;
    }}
"""

TITLEBAR_BUTTONS_STYLE = f"""
    TitleBarButton {{
        color: white;
        background-color: transparent;
    }}
    TitleBarButton:hover {{
        background-color: rgba(255, 255, 255, 0.1);
    }}
    #closeBtn:hover {{
        background-color: {COLOR_ERROR};
    }}
"""

# ==========================================
# 2. COMPONENTES DE NAVEGACIÓN
# ==========================================
TABS_STYLE = f"""
    QTabWidget::pane {{ 
        border: none; 
        background-color: transparent; 
        top: -1px; 
    }}
    QTabBar::tab {{
        background-color: {COLOR_SUPERFICIE};
        color: #888;
        padding: 10px 25px;
        border: 1px solid {COLOR_BORDE};
        border-bottom: none;
        border-top-left-radius: 8px;
        border-top-right-radius: 8px;
        margin-right: 2px;
    }}
    QTabBar::tab:selected {{
        background-color: {COLOR_FONDO_APP};
        color: {COLOR_ACENTO};
        border-bottom: 2px solid {COLOR_ACENTO};
    }}
"""

# ==========================================
# 3. COMPONENTES CRM Y LISTAS
# ==========================================
LISTA_CRM_STYLE = f"""
    QListWidget {{
        background-color: {COLOR_INPUTS};
        border: 1px solid {COLOR_BORDE};
        color: {COLOR_TEXTO};
        outline: none;
        border-radius: 8px;
    }}
    QListWidget::item {{ 
        padding: 12px; 
        border-bottom: 1px solid {COLOR_BORDE}; 
    }}
    QListWidget::item:selected {{
        background-color: #004578;
        color: white;
    }}
"""

DIALOG_INPUTS_STYLE = f"""
    LineEdit {{ 
        background-color: {COLOR_SUPERFICIE}; 
        border: 1px solid {COLOR_BORDE}; 
        color: white; 
        padding: 8px;
        border-radius: 4px;
    }}
"""

# ==========================================
# 4. CONSOLAS (SQL, LOGS, SEO)
# ==========================================
CONSOLA_RETRO_STYLE = f"""
    TextEdit, QPlainTextEdit {{
        background-color: {COLOR_INPUTS};
        color: #FFFFFF;
        font-family: 'Consolas';
        border: 1px solid {COLOR_BORDE};
        border-radius: 4px;
    }}
"""

CONSOLA_LOGS_STYLE = CONSOLA_RETRO_STYLE # Reutilizamos para evitar errores

# ==========================================
# 5. DASHBOARD
# ==========================================
CARD_DASHBOARD_STYLE = f"""
    QFrame#activity_frame {{
        background-color: {COLOR_SUPERFICIE};
        border: 1px solid {COLOR_BORDE};
        border-radius: 12px;
    }}
"""