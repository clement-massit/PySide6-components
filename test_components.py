from PySide6.QtWidgets import QApplication, QVBoxLayout, QWidget
from calendar import CustomCalendar
from loadingSpinner import LoadingScreen

if __name__ == "__main__":
    
    app = QApplication([])
    
    main_layout = QVBoxLayout()
    
    
    
    loading_screen = LoadingScreen("Chargement...")
    loading_screen.start_loading()
    
    main_layout.addWidget(CustomCalendar())
    main_layout.addWidget(loading_screen, 1)
    
    main_window = QWidget()
    main_window.setLayout(main_layout)
    main_window.show()
    
    app.exec()