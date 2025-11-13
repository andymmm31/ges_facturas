import tkinter as tk
from tkinter import ttk, messagebox
import database
from company_management_tab import CompanyManagementTab
from invoice_form_tab import InvoiceFormTab
from report_tab import ReportTab
from login_screen import LoginScreen
from change_password_window import ChangePasswordWindow
import styles

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gestión de Facturas")
        self.geometry("1280x720")
        self.logged_in = False
        self.current_user_email = None

        # Aplicar estilos
        styles.setup_styles()

        database.create_tables()
        self._create_widgets()
        self._update_login_status()

    def _create_widgets(self):
        # Frame principal
        main_frame = ttk.Frame(self)
        main_frame.pack(fill="both", expand=True)

        # Notebook para las pestañas
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill="both", expand=True)

        # --- Refactorización: Instanciar todas las pestañas al inicio ---
        self.invoice_form_tab = InvoiceFormTab(self.notebook)
        self.company_tab = CompanyManagementTab(self.notebook)
        self.report_tab = ReportTab(self.notebook)

        # Añadir solo la pestaña de facturas que es siempre visible
        self.notebook.add(self.invoice_form_tab, text='Registrar Factura')

        # Configurar bindings/eventos de la aplicación una sola vez
        self.bind("<<InvoiceSaved>>", self.report_tab.handle_invoice_saved)
        self.bind("<<CompaniesUpdated>>", self.invoice_form_tab.handle_companies_updated)
        self.bind("<<CompaniesUpdated>>", self.report_tab.handle_companies_updated, add='+')
        # --- Fin de la Refactorización ---

        # Barra de estado
        self.status_bar = ttk.Frame(self)
        self.status_bar.pack(side="bottom", fill="x")
        self.login_status_label = ttk.Label(self.status_bar, text="No ha iniciado sesión")
        self.login_status_label.pack(side="left", padx=10)

        self.change_password_button = ttk.Button(self.status_bar, text="Cambiar Contraseña", command=self._show_change_password_window)
        # El botón se mostrará/ocultará en _update_login_status

        self.login_button = ttk.Button(self.status_bar, text="Iniciar Sesión", command=self._show_login_screen)
        self.login_button.pack(side="right", padx=10)

    def _update_login_status(self):
        if self.logged_in:
            self.login_status_label.config(text=f"Sesión iniciada como: {self.current_user_email}")
            self.login_button.config(text="Cerrar Sesión", command=self._logout)
            self.change_password_button.pack(side="right", padx=5)
            self._enable_protected_tabs()
        else:
            self.current_user_email = None
            self.login_status_label.config(text="No ha iniciado sesión")
            self.login_button.config(text="Iniciar Sesión", command=self._show_login_screen)
            self.change_password_button.pack_forget()
            self._disable_protected_tabs()

    def _show_login_screen(self):
        login_window = tk.Toplevel(self)
        login_window.title("Iniciar Sesión")
        login_window.geometry("400x300")
        # Pasamos el email a on_login_success
        login_screen = LoginScreen(login_window, on_login_success=lambda email: self._on_login_success(login_window, email))

    def _on_login_success(self, login_window, email):
        login_window.destroy()
        self.logged_in = True
        self.current_user_email = email
        self._update_login_status()

    def _logout(self):
        self.logged_in = False
        self._update_login_status()

    def _show_change_password_window(self):
        if self.current_user_email:
            ChangePasswordWindow(self, self.current_user_email)
        else:
            messagebox.showwarning("No ha iniciado sesión", "Debe iniciar sesión para cambiar la contraseña.")

    def _enable_protected_tabs(self):
        """Añade las pestañas protegidas al notebook."""
        self.notebook.insert(1, self.company_tab, text='Empresas')
        self.notebook.insert(2, self.report_tab, text='Reportes')
        self.notebook.select(0) # Opcional: asegurar que la primera pestaña esté activa

    def _disable_protected_tabs(self):
        """Quita las pestañas protegidas del notebook."""
        # Usamos .forget() que es más limpio que deshabilitar
        # Iteramos para evitar errores si una pestaña no existe por alguna razón
        for i in range(self.notebook.index('end') -1, 0, -1):
             self.notebook.forget(i)

if __name__ == '__main__':
    app = App()
    app.mainloop()
