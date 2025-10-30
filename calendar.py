from PySide6.QtWidgets import QApplication, QWidget, QLabel, QLineEdit, QGridLayout, QVBoxLayout, QHBoxLayout, QScrollArea, QPushButton, QGraphicsDropShadowEffect
from PySide6.QtCore import Qt, QDate, Signal, QTimer, QEvent
from PySide6.QtGui import QFont, QColor

from colors import Colors
        
class CustomCalendar(QWidget):
    dayClicked = Signal(QDate)
    clickedOutside = Signal()

    def __init__(self, color_palette=None, parent=None):
        super().__init__(parent)
        
        self.color_palette = color_palette
        self.container = QWidget(self)  # Widget contenant tout le calendrier
        self.container.setStyleSheet(f"""
            width: 50px;
            background-color: transparent;
        """)
        self.selected_day = QDate.currentDate().day()
        self.day_labels = {}
        
        if not color_palette:
            self.colors = {
                "BUTTON_PRIMARY" : Colors.BUTTON_PRIMARY,
                "BUTTON_PRIMARY_HOVER": Colors.SAPIN_GREEN,
                "HEADER_BACKGROUND": Colors.ACCENT_GREEN,
                "HEADER_TEXT": Colors.TEXT,
                "ACCENT_GREEN": Colors.ACCENT_GREEN,
                "GOLD_ACCENT": Colors.GOLD_ACCENT,
                "ARROW_COLOR": Colors.TEXT,
                "ARROW_HOVER": Colors.BUTTON_PRIMARY_HOVER,
            }
        else:
            self.colors = color_palette
            
        self.init_ui()
        
        # Appliquer l'effet au conteneur
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(10)
        shadow.setColor(QColor(0, 0, 0, 80))
        shadow.setOffset(0, 2)
        self.container.setGraphicsEffect(shadow)

        # Layout global pour encapsuler le conteneur avec ombre
        layout = QVBoxLayout(self)
        # layout.setContentsMargins(10,10,10,10)
        layout.setSpacing(0)
        layout.setSizeConstraint(QVBoxLayout.SetFixedSize)
        layout.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.container)
        
        self.setFocusPolicy(Qt.StrongFocus)
        self._event_filter_installed = False
        self.handle_day_click(self.selected_day)
        
        
        
        

    def init_ui(self):
        
        
        # Layout principal
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0,0,0,0)
        main_layout.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        main_layout.setSpacing(0)
        
       
        # Partie supérieure : Mois et jour
        header_layout = QVBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(5)

        
        # Bouton précédent (mois -1)
        self.prev_button = QPushButton("◀")
        self.prev_button.setFixedSize(30, 30)
        print(self.colors)
        self.prev_button.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {self.colors['ARROW_COLOR']};
                font-size: 18px;
                border: none;
                font-weight: bold;
            }}
            QPushButton:hover {{
                color: {self.colors["ARROW_HOVER"]};
            }}
        """)            
                
        
        # Bouton suivant (mois +1)
        self.next_button = QPushButton("▶")
        self.next_button.setFixedSize(30, 30)
        self.next_button.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {self.colors["ARROW_COLOR"]};
                font-size: 18px;
                border: none;
                font-weight: bold;
            }}
            QPushButton:hover {{
                color: {self.colors["ARROW_HOVER"]};
            }}
        """)
        
        self.prev_year_button = QPushButton("«")
        self.prev_year_button.setFixedSize(30, 30)
        self.prev_year_button.setStyleSheet(self.prev_button.styleSheet())  # même style que prev_button
        self.prev_year_button.clicked.connect(lambda: self.change_year(-1))

        self.next_year_button = QPushButton("»")
        self.next_year_button.setFixedSize(30, 30)
        self.next_year_button.setStyleSheet(self.next_button.styleSheet())  # même style que next_button
        self.next_year_button.clicked.connect(lambda: self.change_year(1))
        
        self.prev_button.clicked.connect(lambda: self.change_month(-1))
        self.next_button.clicked.connect(lambda: self.change_month(1))

        # Date courante
        self.date_label = QLabel()
        self.date_label.setFont(QFont("Arial", 48, QFont.Bold))
        self.date_label.setStyleSheet(f"color: {self.colors["HEADER_TEXT"]}; border: transparent;")

        # Nom du mois
        self.month_label = QLabel()
        self.month_label.setFont(QFont("Arial", 24))
        self.month_label.setStyleSheet(f"color: {self.colors["HEADER_TEXT"]}; border: transparent;")

        # Layout horizontal pour les boutons
        buttons_layout = QHBoxLayout()       
        
        buttons_layout.addWidget(self.prev_year_button)
        buttons_layout.addWidget(self.prev_button)
        buttons_layout.addStretch()
        buttons_layout.addWidget(self.next_button)
        buttons_layout.addWidget(self.next_year_button)
        
        header_layout.addLayout(buttons_layout)
        header_layout.addWidget(self.date_label, alignment=Qt.AlignCenter)
        header_layout.addWidget(self.month_label, alignment=Qt.AlignCenter)

        
        header_widget = QWidget()
        header_widget.setLayout(header_layout)
        
        # Partie inférieure : Semaine et jours
        self.grid_layout = QGridLayout()
        self.grid_layout.setContentsMargins(5, 5, 5, 5)
        self.grid_layout.setHorizontalSpacing(4)
        self.grid_layout.setVerticalSpacing(10)


        # Ajouter les jours du mois
        self.current_date = QDate.currentDate()
        year = self.current_date.year()
        month = self.current_date.month()
        first_day = QDate(year, month, 1)
        days_in_month = first_day.daysInMonth()
        
       

        # Calculer le premier jour du mois (lundi = 1, dimanche = 7)
        first_day_of_month = first_day.dayOfWeek()
        row = 1
        col = first_day_of_month - 1

        for day in range(1, days_in_month + 1):
            label = QLabel(str(day))
            label.setFont(QFont("Arial", 12))
            label.setProperty("day", day)
            self.day_labels[day] = label

            if day == self.current_date.day():
                label.setStyleSheet(f"""
                                    color: white; 
                                    background-color: white; 
                                    border-radius: 12px;""")
                self.selected_day = day
                
            else:
                label.setStyleSheet("""color: black;""")

            label.mousePressEvent = lambda e, d=day: self.start_loading_process(d)
            self.grid_layout.addWidget(label, row, col, alignment=Qt.AlignCenter)

            col += 1
            if col == 7:
                col = 0
                row += 1
        
        # Mettre à jour la date et le mois
        self._perform_calendar_update(self.current_date)
        
        # Widget and Layout for the grid and validate button
        grid_and_button_widget = QWidget()
        grid_and_button_layout = QVBoxLayout(grid_and_button_widget)
        grid_and_button_layout.setContentsMargins(0, 0, 0, 0)
        grid_and_button_layout.setSpacing(10)
        
        grid_widget = QWidget()
        grid_widget.setLayout(self.grid_layout)
        grid_widget.setStyleSheet("""
            background-color: white;
            border-bottom-left-radius: 10px;
            border-bottom-right-radius: 10px;
        """)
        
        

        grid_and_button_layout.addWidget(grid_widget)

        
        
        # Ajout du bouton Valider
        self.validate_button = QPushButton("Valider")
        
        self.validate_button.setEnabled(False)
        self.validate_button.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.colors["BUTTON_PRIMARY"]};
                color: white;
                font-size: 16px;
                border: none;
                border-radius: 10px;
                padding: 5px;
                margin-bottom: 10px;
            }}
            QPushButton:hover {{
                background-color: {self.colors["BUTTON_PRIMARY_HOVER"]};
            }}
        """)
        self.validate_button.clicked.connect(self.validate_selection)
        grid_and_button_layout.addWidget(self.validate_button, alignment=Qt.AlignCenter)
        
        # # Widget conteneur pour la grille
        # grid_widget = QWidget()
        # grid_widget.setLayout(self.grid_layout)

        # Assembler les deux parties
        main_layout.addWidget(header_widget, stretch=1)
        main_layout.addWidget(grid_and_button_widget, stretch=3)
   
        
        
        
        header_widget.setStyleSheet(f"""
            background-color: {self.colors["ACCENT_GREEN"]};
            border-top-left-radius: 10px;
            border-top-right-radius: 10px;
        """)
        grid_and_button_widget.setStyleSheet(f"""
            background-color: white;
            border-bottom-left-radius: 10px;
            border-bottom-right-radius: 10px;
        """)
        
        # Appliquer le layout principal
        self.container.setLayout(main_layout)
                
    # Ajouter la méthode change_year similaire à change_month
    def change_year(self, delta):
        year = self.current_date.year() + delta
        month = self.current_date.month()
        self.current_date = QDate(year, month, 1)
        self._perform_calendar_update(self.current_date)
            
                
    def validate_selection(self):
        selected_date = QDate(self.current_date.year(), self.current_date.month(), self.selected_day)
        self.dayClicked.emit(selected_date)

        # if self.parent() and self.parent().parent():
        #     main_window = self.parent().parent()
        #     QTimer.singleShot(100, lambda: main_window.show_calendar())
            
    def start_loading_process(self, day):
        self.handle_day_click(day)


    
    def _perform_calendar_update(self, new_date):
        """Effectue la mise à jour du calendrier"""
        if new_date:
            self.current_date = new_date
            self.date_label.setText(str(self.current_date.day()))
        
        month_names_fr = {
            1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril", 
            5: "Mai", 6: "Juin", 7: "Juillet", 8: "Août",
            9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"
        }
        self.month_label.setText(month_names_fr[self.current_date.month()] + " " + str(self.current_date.year()))

        # Nettoyer la grille actuelle
        while self.grid_layout.count():
            child = self.grid_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        # JOUR DE LA SEMAINE
        days_of_week = ["LUN", "MAR", "MER", "JEU", "VEN", "SAM", "DIM"]
        for col, day in enumerate(days_of_week):
            label = QLabel(day)
            label.setFont(QFont("Arial", 12, QFont.Bold))
            label.setStyleSheet(f"color: {self.colors["HEADER_TEXT"]};")
            self.grid_layout.addWidget(label, 0, col, alignment=Qt.AlignCenter)
            
        # self.generate_days(self.current_date.year(), self.current_date.month(), self.current_date.day())
        # Générer les jours du mois
        year = self.current_date.year()
        month = self.current_date.month()
        first_day = QDate(year, month, 1)
        days_in_month = first_day.daysInMonth()

        first_day_of_month = first_day.dayOfWeek()
        row = 1
        col = first_day_of_month - 1  # Lundi = 1, dimanche = 7
        
        fixed_size = 30

        for day in range(1, days_in_month + 1):
            
                 
            label = QLabel(str(day))
            label.setFont(QFont("Arial", 12))
            label.setFixedSize(fixed_size, fixed_size)
            label.setAlignment(Qt.AlignCenter)
      

            
            label.mousePressEvent = lambda e, d=day: self.start_loading_process(d)
            
            self.grid_layout.addWidget(label, row, col, alignment=Qt.AlignCenter)

            col += 1
            if col == 7:
                col = 0
                row += 1     
                
            

            if day == self.selected_day:
                label.setStyleSheet(f"""
                    background-color: {self.colors["GOLD_ACCENT"]};  /* Vert émeraude */
                    color: white;
                    font-weight: bold;
                    border-radius: 15px;
                    padding: 0px;
                    margin: 0px;
                """)
            else:
                label.setStyleSheet("""
                    color: #20332d;
                    padding: 0px;
                    margin: 0px;
                """)
           
    def handle_day_click(self, day):
        # Mettre à jour le jour sélectionné
        self.selected_day = day
        
        # Créer la nouvelle date sélectionnée
        selected_date = QDate(self.current_date.year(), self.current_date.month(), day)
        
        # Mettre à jour le calendrier avec la nouvelle date
        self._perform_calendar_update(selected_date)
        
    
                    
        self.validate_button.setEnabled(True)
        self.validate_button.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.colors["BUTTON_PRIMARY"]};
                color: white;
                font-size: 16px;
                border: none;
                border-radius: 10px;
                padding: 5px;
                margin-bottom: 10px;
            }}
            QPushButton:hover {{
                background-color: {self.colors["BUTTON_PRIMARY_HOVER"]};
            }}
            
        """)
                
        
        # self.dayClicked.emit(selected_date)  # Émettre le signal
        # # Fermer le calendrier
        # if self.parent() and self.parent().parent():
        #     main_window = self.parent().parent()
        #     QTimer.singleShot(100, lambda: main_window.toggle_calendar())


    def change_month(self, delta):
        # Changer de mois (-1 ou +1)
        month = self.current_date.month() + delta
        year = self.current_date.year()

        if month < 1:
            month = 12
            year -= 1
        elif month > 12:
            month = 1
            year += 1

        self.current_date = QDate(year, month, 1)
        self._perform_calendar_update(self.current_date)
        
    def showEvent(self, event):
        """Appelé quand le widget devient visible"""
        super().showEvent(event)
        if not self._event_filter_installed:
            QApplication.instance().installEventFilter(self)
            self._event_filter_installed = True

    def hideEvent(self, event):
        """Appelé quand le widget est caché"""
        super().hideEvent(event)
        if self._event_filter_installed:
            QApplication.instance().removeEventFilter(self)
            self._event_filter_installed = False

    def eventFilter(self, obj, event):
        if event.type() == QEvent.MouseButtonPress:
            # Vérifier si le clic est en dehors du calendrier
            if not self.geometry().contains(event.globalPos()):
                # Vérifier aussi que ce n'est pas un descendant (ex: boutons, labels)
                if not self.underMouse():
                    self.clickedOutside.emit()
                    return True  # Optionnel : empêcher la propagation
        return super().eventFilter(obj, event)
        
