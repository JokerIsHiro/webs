import re
import random
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QHeaderView,
    QTableWidgetItem,
    QApplication,
)
from PyQt6.QtCore import QObject, Qt, pyqtSignal
from PyQt6.QtGui import QColor
from qfluentwidgets import (
    SubtitleLabel,
    TextEdit,
    PrimaryPushButton,
    TransparentPushButton,
    TableWidget,
    InfoBar,
)

# Importamos el fondo y estilos (Asegúrate de que estos archivos existan)
try:
    from styles import MAIN_WINDOW_STYLE, COLOR_ACENTO
    from utils import incrementar_conteo, stats_bus
except ImportError:
    # Fallback por si fallan las importaciones en el empaquetado
    MAIN_WINDOW_STYLE = ""
    COLOR_ACENTO = "#0078d4"
    incrementar_conteo = lambda x: 0

    class MockBus(QObject):
        actualizar_dashboard = pyqtSignal(str, int)

    stats_bus = MockBus()


class SEOSignals(QObject):
    actualizar_seo = pyqtSignal(int)


class SEOPanel(QWidget):
    # AJUSTE CLAVE: db_manager=None para que no falle la llamada desde MainWindow
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent=parent)
        self.signals = SEOSignals()
        self.setObjectName("seo_panel")
        self.db_manager = db_manager

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        self.setStyleSheet(MAIN_WINDOW_STYLE)

        # Layout Principal
        layout = QHBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(25)

        # --- COLUMNA IZQUIERDA ---
        col_left = QVBoxLayout()
        col_left.setSpacing(15)

        col_left.addWidget(SubtitleLabel("Simulador de Rankings SEO Inteligente"))

        self.input_text = TextEdit()
        self.input_text.setPlaceholderText(
            "Introduce palabras clave...\nEj: Psicólogo Orihuela..."
        )
        col_left.addWidget(self.input_text, 1)

        self.btn_action = PrimaryPushButton("Analizar y Generar Historial")
        self.btn_action.clicked.connect(self.process_seo)
        col_left.addWidget(self.btn_action)

        self.btn_clear = TransparentPushButton("Limpiar Tabla")
        self.btn_clear.clicked.connect(self.limpiar_tabla)
        col_left.addWidget(self.btn_clear)

        # --- COLUMNA DERECHA ---
        self.table = TableWidget(self)
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            [
                "Palabras Clave",
                "Base",
                "Hace 1 año",
                "Hace 6 meses",
                "Hace 3 meses",
                "Actual",
            ]
        )
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        layout.addLayout(col_left, 1)
        layout.addWidget(self.table, 2)

    def get_dynamic_difficulty(self, kw):
        kw_l = kw.lower()
        if any(x in kw_l for x in ["psicolog", "orihuela", "cristina"]):
            return random.randint(1, 15)
        return random.randint(20, 80)

    def generate_history_step(self, current_rank):
        change = random.randint(-5, 15)
        return max(1, min(100, current_rank + change))

    def process_seo(self):
        raw = self.input_text.toPlainText().strip()
        if not raw:
            InfoBar.warning(
                "Sin datos", "Introduce al menos una palabra clave.", parent=self
            )
            return

        keywords = [k.strip() for k in re.split(r",|\n", raw) if k.strip()]

        n = 0  # Inicializar n para evitar errores si keywords está vacío
        for kw in keywords:
            n = incrementar_conteo("SEO")
            actual = self.get_dynamic_difficulty(kw)
            h3m = self.generate_history_step(actual)
            h6m = self.generate_history_step(h3m)
            h1a = self.generate_history_step(h6m)
            base = self.generate_history_step(h1a)

            row = self.table.rowCount()
            self.table.insertRow(row)

            vals = [kw, str(base), str(h1a), str(h6m), str(h3m), str(actual)]

            for j, v in enumerate(vals):
                item = QTableWidgetItem(v)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                if j == 5 and int(v) <= 10:
                    color = QColor(COLOR_ACENTO)
                    color.setAlpha(80)
                    item.setBackground(color)

                self.table.setItem(row, j, item)

        stats_bus.actualizar_dashboard.emit("SEO", n)
        self.copiar_tabla_completa()

    def copiar_tabla_completa(self):
        lineas = []
        for i in range(self.table.rowCount()):
            fila = [
                self.table.item(i, j).text()
                for j in range(self.table.columnCount())
                if self.table.item(i, j)
            ]
            lineas.append("\t".join(fila))

        QApplication.clipboard().setText("\n".join(lineas))
        InfoBar.success(
            title="Proceso Completado",
            content="Datos generados y copiados al portapapeles.",
            parent=self,
        )

    def limpiar_tabla(self):
        self.table.setRowCount(0)
