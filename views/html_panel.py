import re
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QHeaderView, 
                             QTableWidgetItem, QApplication)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from qfluentwidgets import (SubtitleLabel, TextEdit, PrimaryPushButton, 
                            TransparentPushButton, TableWidget, InfoBar)

# Importamos estilos globales
from styles import MAIN_WINDOW_STYLE

class HTMLPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setObjectName("html_panel")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)

        col_left = QVBoxLayout()
        col_left.addWidget(SubtitleLabel("Entrada de Datos (Historial)"))
        self.input = TextEdit()
        self.input.setPlaceholderText("Nombre 45 30 20 10 5...")
        col_left.addWidget(self.input, 3)

        btn_layout = QHBoxLayout()
        self.btn_gen = PrimaryPushButton("Añadir al HTML")
        self.btn_gen.clicked.connect(self.procesar_input_inicial)
        self.btn_clear = TransparentPushButton("Limpiar Todo")
        self.btn_clear.clicked.connect(self.limpiar_todo)
        btn_layout.addWidget(self.btn_gen)
        btn_layout.addWidget(self.btn_clear)
        col_left.addLayout(btn_layout)

        col_left.addSpacing(20)
        col_left.addWidget(SubtitleLabel("Código HTML Acumulado"))
        self.output = TextEdit()
        self.output.setReadOnly(True)
        col_left.addWidget(self.output, 2)

        self.btn_copy = PrimaryPushButton("Copiar Todo el HTML")
        self.btn_copy.clicked.connect(
            lambda: QApplication.clipboard().setText(self.output.toPlainText())
        )
        col_left.addWidget(self.btn_copy)

        self.table = TableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(
            ["Palabras Clave", "Volumen", "Base", "Hace 1 año", "Hace 6 meses", "Hace 3 meses", "Actual"]
        )
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        
        # CONEXIÓN CRUCIAL: Detectar cambios en las celdas
        self.table.itemChanged.connect(self.actualizar_html_desde_tabla)

        layout.addLayout(col_left, 1)
        layout.addWidget(self.table, 2)

        self._bloquear_senales = False # Para evitar bucles infinitos al insertar filas

    def procesar_input_inicial(self):
        """Procesa el texto pegado y rellena la tabla"""
        texto = self.input.toPlainText().strip()
        if not texto: return
        
        self._bloquear_senales = True # Bloqueamos para que no recalcule el HTML por cada celda nueva
        lineas = texto.split("\n")
        
        for linea in lineas:
            linea = linea.strip()
            if not linea: continue
            
            numeros = re.findall(r"\b\d+\b", linea)
            match_nombre = re.search(r"^(.*?)\d", linea)
            kw = match_nombre.group(1).strip() if match_nombre else linea
            
            # Datos: KW, Vol, Base, 1a, 6m, 3m, Actual
            datos = [kw, "100"] + (numeros[:5] if len(numeros) >= 5 else (numeros + ["1"]*5)[:5])
            
            row = self.table.rowCount()
            self.table.insertRow(row)
            for j, val in enumerate(datos):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row, j, item)
        
        self._bloquear_senales = False
        self.actualizar_html_desde_tabla() # Calculamos el HTML una sola vez al final
        self.input.clear()

    def actualizar_html_desde_tabla(self):
        """Lee toda la tabla y genera el bloque HTML completo"""
        if self._bloquear_senales: return
        
        html_final = ""
        for i in range(self.table.rowCount()):
            # Extraer datos de la fila
            kw = self.table.item(i, 0).text() if self.table.item(i, 0) else ""
            volumen = self.table.item(i, 1).text() if self.table.item(i, 1) else ""
            
            # Valores históricos (Base a Actual)
            vals = []
            for j in range(2, 7):
                txt = self.table.item(i, j).text()
                # Limpiar flechas si el usuario editó la celda que ya tenía tendencia
                num_limpio = re.sub(r'[^\d]', '', txt)
                vals.append(num_limpio if num_limpio else "1")

            celdas_html = ""
            for idx, val_str in enumerate(vals):
                val_actual = int(val_str)
                style_attr = ""
                content_html = f'<span class="rb-a-text rb-cc">{val_str}</span>'
                color_fondo_qt = QColor(45, 45, 45)

                # --- Lógica de Colores de Fondo ---
                if 1 <= val_actual < 10:
                    style_attr = ' style="background-color: rgb(201, 234, 189)"'
                    color_fondo_qt = QColor(30, 80, 50)
                elif val_actual == 10:
                    style_attr = ' style="background-color: rgb(209, 228, 246)"'
                    color_fondo_qt = QColor(40, 60, 100)
                else:
                    if idx > 0:
                        val_ant = int(vals[idx-1])
                        if 1 <= val_ant <= 10:
                            if val_actual > val_ant:
                                style_attr = ' style="background-color: rgb(250, 219, 216)"'
                                color_fondo_qt = QColor(120, 40, 40)
                            elif val_actual < val_ant:
                                style_attr = ' style="background-color: rgb(209, 228, 246)"'
                                color_fondo_qt = QColor(40, 60, 100)

                # --- Lógica de Flechas (Columna Actual vs 3 meses) ---
                if idx == 4: # Actual
                    h3m = int(vals[3])
                    if val_actual != h3m:
                        diff = abs(val_actual - h3m)
                        color_tnd = "rgb(0, 136, 69)" if val_actual < h3m else "rgb(215, 60, 45)"
                        flecha_icon = "arrow_drop_up" if val_actual < h3m else "arrow_drop_down"
                        
                        content_html = (
                            f'<span class="rb-a-text rb-cc">{val_str}</span>'
                            f'<i class="rb-a-m-icon notranslate material-icons rb-cc" style="color: {color_tnd}" translate="no">{flecha_icon}</i>'
                            f'<span class="rb-a-text rb-cc" style="margin-left: 0px; color: {color_tnd}">{diff}</span>'
                        )
                
                # Actualizar el fondo de la celda en la UI
                self._bloquear_senales = True
                self.table.item(i, idx + 2).setBackground(color_fondo_qt)
                self._bloquear_senales = False
                
                celdas_html += f'  <td class="rb-td rb-td_nowrap rb-pb_i-a"{style_attr}>{content_html}</td>\n'

            html_final += f'\n<tr class="rb-tr">\n  <td class="rb-td rb-pb_i-a" style="padding-left: 28px"><span class="rb-a-text rb-cc">{kw}</span></td>\n  <td class="rb-td rb-pb_i-a"><span class="rb-a-text rb-cc">{volumen}</span></td>\n{celdas_html}</tr>\n'

        self.output.setPlainText(html_final)

    def limpiar_todo(self):
        self._bloquear_senales = True
        self.table.setRowCount(0)
        self.output.clear()
        self._bloquear_senales = False