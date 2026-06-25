from PyQt6.QtWidgets import QCalendarWidget
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

class CustomCalendar(QCalendarWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setGridVisible(False)
        self.setNavigationBarVisible(True)
        self.setVerticalHeaderFormat(
            QCalendarWidget.VerticalHeaderFormat.NoVerticalHeader
        )

        self.excluidos = {
            "01-01",
            "01-06",
            "03-19",
            "04-18",
            "04-21",
            "05-01",
            "06-24",
            "08-25",
            "10-09",
            "12-08",
            "12-25",
        }

        self.setFirstDayOfWeek(Qt.DayOfWeek.Monday)
        self.setStyleSheet(
            """
            Qt.DayOfWeek{
                background-color: #202020;
            }
            QCalendarWidget QAbstractItemView {
                background-color: #202020;
                color: #d0d0d0;
                selection-background-color: #005FB8;
                selection-color: white;
                gridline-color: #333333;
                outline: none;
            }
            QCalendarWidget QWidget{
                alternate-background-color:#555555;
            }
            #qt_calendar_prevmonth{
                color: white;
            }
            QCalendarWidget QWidget#qt_calendar_navigationbar {
                color: white;
                background-color: #1A1A1A;
                min-height: 42px;
            }
            QCalendarWidget QMenu {
  	            width: 150px;
  	            left: 20px;
  	            color: white;
  	            font-size: 18px;
  	            background-color: rgb(100, 100, 100);
            }
            QCalendarWidget QToolButton {
                color: white;
                background-color: transparent;
                font-weight: bold;
                font-size: 14px;
                padding: 4px;
            }
            QCalendarWidget::Head{ 
                background-color: #000;
            }
            QCalendarWidget QToolButton::menu-indicator { image: none; color: white; }
            QCalendarWidget QSpinBox {
                color: white;
                background-color: #262626;
                font-size: 14px;
            }
        """
        )
        self.clicked.connect(self.gestionar_seleccion)

    def gestionar_seleccion(self, date):
        mes_dia = date.toString("MM-dd")
        if date.dayOfWeek() >= 6 or mes_dia in self.excluidos:
            self.setSelectionMode(QCalendarWidget.SelectionMode.NoSelection)
            self.setSelectionMode(QCalendarWidget.SelectionMode.SingleSelection)
        else:
            self.setSelectionMode(QCalendarWidget.SelectionMode.SingleSelection)

    def paintCell(self, painter, rect, date):
        if date.month() != self.monthShown():
            painter.save()
            painter.fillRect(rect, QColor(32, 32, 32))
            painter.restore()
            return

        mes_dia = date.toString("MM-dd")
        if date.dayOfWeek() >= 6 or mes_dia in self.excluidos:
            painter.save()
            painter.fillRect(rect, QColor(28, 28, 28))
            painter.setPen(QColor(220, 60, 60))
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(date.day()))
            painter.restore()
        else:
            super().paintCell(painter, rect, date)