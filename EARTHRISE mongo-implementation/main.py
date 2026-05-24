import sys
from PyQt5.QtWidgets import QApplication
from main_window import MainWindow
from ui.login_page import LoginPage   

from ui.style import APP_STYLE


def main():
    app = QApplication(sys.argv)

    app.setStyleSheet(APP_STYLE)

    login_window = None

    def on_login_success(role, name, volunteer_id=None):
        nonlocal login_window
        window = MainWindow()
        window.on_login_success(role, name, volunteer_id)
        window.show()

        if login_window is not None:
            try:
                login_window.close()
                login_window.deleteLater()
            except:
                pass
            login_window = None

    login_window = LoginPage(on_login_success)
    login_window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
