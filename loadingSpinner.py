from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QProgressBar, QGraphicsDropShadowEffect, QFrame,QSizePolicy
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QTimer, QRect, QPointF
from PySide6.QtGui import QFont, QColor, QPainter, QPen
from colors import Colors
import math
from time import time

class WaitingSpinner(QWidget):
    """Spinner rotatif personnalisé pour PySide6"""
    def __init__(self, parent=None, lines=12, line_length=20, line_width=4,
                 inner_radius=20, color=None, speed=1.0):
        super().__init__(parent)
        
        # Configuration
        self._lines = lines
        self._line_length = line_length
        self._line_width = line_width
        self._inner_radius = inner_radius
        self._color = color or QColor(Qt.blue)
        self._speed = speed
        self._current_counter = 0
        
        # Timer pour l'animation
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._rotate)
        
        # Taille du widget
        size = (inner_radius + line_length) * 2 + 10
        self.setFixedSize(size, size)
    
    def start(self):
        """Démarre l'animation du spinner"""
        self._timer.start(int(1000 / (self._lines * self._speed)))
        self.show()
    
    def stop(self):
        """Arrête l'animation"""
        self._timer.stop()
        self.hide()
    
    def _rotate(self):
        """Fait tourner le spinner"""
        # self._current_counter += 1
        # if self._current_counter >= self._lines:
        #     self._current_counter = 0
        self._current_counter = (self._current_counter + 1) % self._lines
        self.update()
    
    def paintEvent(self, event):
        """Dessine le spinner"""
        # with QPainter(self) as painter:
            
        painter = QPainter(self)
        try:
            painter.setRenderHint(QPainter.Antialiasing)
        
            # Centre du widget
            center = QPointF(self.width() / 2, self.height() / 2)
            
            # Dessiner chaque ligne
            for i in range(self._lines):
                # Calculer l'opacité (effet de trail)
                distance = (i - self._current_counter + self._lines) % self._lines
                opacity = 1.0 - (distance / self._lines) * 0.8
                
                # Calculer l'angle
                angle = (360 / self._lines) * i
                
                # Position de départ et de fin de la ligne
                angle_rad = math.radians(angle)
                start_x = center.x() + self._inner_radius * math.cos(angle_rad)
                start_y = center.y() + self._inner_radius * math.sin(angle_rad)
                end_x = center.x() + (self._inner_radius + self._line_length) * math.cos(angle_rad)
                end_y = center.y() + (self._inner_radius + self._line_length) * math.sin(angle_rad)
                
                # Dessiner la ligne
                color = QColor(self._color)
                color.setAlphaF(opacity)
                
                pen = QPen(color, self._line_width, Qt.SolidLine, Qt.RoundCap)
                painter.setPen(pen)
                painter.drawLine(int(start_x), int(start_y), int(end_x), int(end_y))
                
        finally:
            painter.end()
            # painter.end()
        
        

class LoadingScreen(QWidget):
    """Écran de chargement moderne avec spinner et barre de progression."""
    
    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.title = title
        self._last_update_time = 0
        
        self.show()
        self.activateWindow()
        self.raise_()
        
        # Dimensions
        self.setFixedSize(500, 450)
        
        # Centrer sur l'écran
        self.center_on_screen()
        
        
        self.init_ui()
    
    def center_on_screen(self):
        """Centre le widget sur l'écran principal"""
        from PySide6.QtGui import QGuiApplication
        screen = QGuiApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)
    
    def init_ui(self):
        """Construit l'interface du loading screen"""        
        
        
        # Container avec fond arrondi
        self.content_frame = QFrame(self)
        self.content_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {Colors.CARD_BACKGROUND};
                border-radius: 20px;
                padding-right: 40px;
                padding-left: 40px;
                padding-bottom:10px;
            }}
        """)
        # Ombre portée
        # shadow = QGraphicsDropShadowEffect(self.content_frame)
        # shadow.setBlurRadius(40)
        # shadow.setColor(QColor(0, 0, 0, 120))
        # shadow.setOffset(0, 10)
        # self.content_frame.setGraphicsEffect(shadow)
        
        container_layout = QVBoxLayout(self)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.addWidget(self.content_frame)
        
        main_layout = QVBoxLayout(self.content_frame)
        # main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(30)
        main_layout.setAlignment(Qt.AlignCenter)
        
        
        
        # Logo / Titre de l'application
        app_title = QLabel(self.title)
        app_title.setFont(QFont("Segoe UI", 28, QFont.Bold))
        app_title.setStyleSheet(f"color: {Colors.MAIN_GREEN}; background: transparent;")
        app_title.setAlignment(Qt.AlignCenter)
        app_title.setWordWrap(True)
        main_layout.addWidget(app_title)
        # app_title.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Spinner rotatif
        self.spinner = WaitingSpinner(
            parent=self,
            lines=16,
            line_length=30,
            line_width=6,
            inner_radius=30,
            color=QColor(Colors.ACCENT_GREEN),
            speed=1.5
        )
        self.spinner.setFixedSize(150, 150)
        
        main_layout.addWidget(self.spinner, alignment=Qt.AlignCenter)
        
        
        # Label de statut
        self.status_label = QLabel("Initialisation...")
        self.status_label.setFont(QFont("Segoe UI", 12))
        self.status_label.setStyleSheet(f"""color: {Colors.TEXT}; 
                                        background: transparent;
                                        margin-top: 10px;
                                        """)
        self.status_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.status_label)
        
        # Barre de progression moderne
        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(12)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: {Colors.LIGHT_BACKGROUND};
                border-radius: 4px;
                border: none;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 {Colors.JADE_GREEN},
                    stop:1 {Colors.JADE_GREEN_CONTRAST}
                );
                border-radius: 4px;
            }}
        """)
        main_layout.addWidget(self.progress_bar)
        
        # Label de pourcentage
        self.percentage_label = QLabel("0%")
        self.percentage_label.setFont(QFont("Segoe UI", 10, QFont.DemiBold))
        self.percentage_label.setStyleSheet(f"color: {Colors.TEXT}; background: transparent;")
        self.percentage_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.percentage_label)
        
        # Animation d'apparition
        self.fade_in_animation()
    
    def fade_in_animation(self):
        """Animation d'apparition en fondu"""
        self.setWindowOpacity(0)
        self.animation = QPropertyAnimation(self, b"windowOpacity")
        self.animation.setDuration(500)
        self.animation.setStartValue(0)
        self.animation.setEndValue(1)
        self.animation.setEasingCurve(QEasingCurve.InOutQuad)
        self.animation.start()
    
    def fade_out_animation(self):
        """Animation de disparition en fondu"""
        self.animation = QPropertyAnimation(self, b"windowOpacity")
        self.animation.setDuration(500)
        self.animation.setStartValue(1)
        self.animation.setEndValue(0)
        self.animation.setEasingCurve(QEasingCurve.InOutQuad)
        self.animation.finished.connect(self.close)
        self.animation.start()
    
    def start_loading(self):
        """Démarre le spinner"""
        self.spinner.start()
        self.show()
        self.update_progress("Initialisation...", 0)
        
    
    def update_progress(self, message: str, percentage: int):
        """
        Met à jour le statut et la progression.
        
        Args:
            message: Message de statut (ex: "Chargement du Parquet...")
            percentage: Pourcentage de progression (0-100)
        """
        current_time = time()
        if current_time - self._last_update_time < 0.05:  # Limite à 20fps env.
            return
        self._last_update_time = current_time
        self.status_label.setText(message)
        self.progress_bar.setValue(percentage)
        self.percentage_label.setText(f"{percentage}%")
        
    
    def finish_loading(self):
        """Termine le chargement avec animation de sortie"""
        self.spinner.stop()
        self.update_progress("Chargement terminé !", 100)
        QTimer.singleShot(500, self.fade_out_animation)