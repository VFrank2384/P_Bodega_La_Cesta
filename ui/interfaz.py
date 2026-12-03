import tkinter as tk
from tkinter import ttk, messagebox
from database.conexion import obtener_inventario_db, actualizar_stock_db, agregar_producto_db
from config.db_config import STOCK_MINIMO_GLOBAL

class AppBodega:
    def __init__(self, root):
        self.root = root
        self.root.title("Bodega La Cesta - Sistema de Control de Stock")
        self.root.geometry("750x550")
        self.root.config(padx=20, pady=20, bg="#f4f4f4")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", 
                        background="white", foreground="black",
                        rowheight=25, fieldbackground="white",
                        font=("Segoe UI", 10))
        style.configure("Treeview.Heading", 
                        font=("Segoe UI", 10, "bold"), background="#e0e0e0")
        style.map('Treeview', background=[('selected', '#0078D7')])

        style.configure("TButton", font=("Segoe UI", 10), padding=5)
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), foreground="white", background="#0078D7")

        tk.Label(root, text="🛒 Inventario de Bodega La Cesta", 
                 font=("Segoe UI", 18, "bold"), bg="#f4f4f4", fg="#333333").pack(pady=(0, 15))

        frame_tabla = tk.Frame(root, bg="#f4f4f4")
        frame_tabla.pack(fill="both", expand=True)

        columnas = ("ID", "PRODUCTO", "STOCK", "ESTADO")
        self.tabla = ttk.Treeview(frame_tabla, columns=columnas, show="headings", height=12)
        
        self.tabla.heading("ID", text="ID")
        self.tabla.column("ID", width=50, anchor="center")
        self.tabla.heading("PRODUCTO", text="PRODUCTO")
        self.tabla.column("PRODUCTO", width=250, anchor="w")
        self.tabla.heading("STOCK", text="STOCK")
        self.tabla.column("STOCK", width=80, anchor="center")
        self.tabla.heading("ESTADO", text="ESTADO")
        self.tabla.column("ESTADO", width=120, anchor="center")

        scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scrollbar.set)
        self.tabla.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        frame_botones = tk.Frame(root, bg="#f4f4f4")
        frame_botones.pack(pady=20)

        ttk.Button(frame_botones, text="🔄 Actualizar", command=self.cargar_datos).grid(row=0, column=0, padx=5)
        ttk.Button(frame_botones, text="📉 Vender", command=self.accion_vender).grid(row=0, column=1, padx=5)
        ttk.Button(frame_botones, text="📦 Reabastecer", command=self.accion_reabastecer).grid(row=0, column=2, padx=5)
        ttk.Button(frame_botones, text="➕ Nuevo Producto", command=self.accion_agregar).grid(row=0, column=3, padx=5)

        self.cargar_datos()

    def cargar_datos(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)
            
        productos = obtener_inventario_db()
        for prod in productos:
            id_p, nombre, stock, min_stock = prod
            if stock <= min_stock:
                estado = "⚠️ CRÍTICO"
                self.tabla.insert("", "end", values=(id_p, nombre, stock, estado), tags=("critico",))
            else:
                estado = "✅ OK"
                self.tabla.insert("", "end", values=(id_p, nombre, stock, estado), tags=("ok",))

        self.tabla.tag_configure("critico", background="#ffcccc")
        self.tabla.tag_configure("ok", background="white")

    def obtener_producto_seleccionado(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Selecciona un producto de la tabla.")
            return None
        item = self.tabla.item(seleccion[0])
        valores = item['values']
        productos = obtener_inventario_db()
        for prod in productos:
            if prod[0] == valores[0]:
                return prod
        return None

    def accion_vender(self):
        prod = self.obtener_producto_seleccionado()
        if prod:
            id_p, nombre, stock, _ = prod
            if stock <= 0:
                messagebox.showwarning("Sin Stock", f"No hay unidades de {nombre}.")
                return
            
            self.ventana_cantidad_venta(id_p, nombre, stock)

    def ventana_cantidad_venta(self, id_p, nombre, stock_actual):
        ventana = tk.Toplevel(self.root)
        ventana.title("Vender Producto")
        ventana.geometry("320x180")
        ventana.config(bg="white")
        ventana.transient(self.root)
        ventana.grab_set()

        tk.Label(ventana, text=f"Producto: {nombre}\nStock actual: {stock_actual}", 
                 bg="white", font=("Segoe UI", 10)).pack(pady=10)
        
        tk.Label(ventana, text="¿Cuántas unidades desea vender?", bg="white", font=("Segoe UI", 10)).pack()
        
        entry_cantidad = ttk.Entry(ventana, width=15, font=("Segoe UI", 12))
        entry_cantidad.pack(pady=5)
        entry_cantidad.focus()

        def confirmar_venta():
            try:
                cantidad = int(entry_cantidad.get())
                if cantidad <= 0:
                    messagebox.showwarning("Error", "La cantidad debe ser mayor a 0.")
                    return
                if cantidad > stock_actual:
                    messagebox.showerror("Error", f"No hay suficiente stock. Solo quedan {stock_actual}.")
                    return
                
                if actualizar_stock_db(id_p, stock_actual - cantidad):
                    messagebox.showinfo("Venta Exitosa", f"Se vendieron {cantidad} unidades de {nombre}.")
                    ventana.destroy()
                    self.cargar_datos()
            except ValueError:
                messagebox.showerror("Error", "Ingrese un número entero válido.")

        ttk.Button(ventana, text="Confirmar Venta", command=confirmar_venta).pack(pady=10)
        ventana.bind('<Return>', lambda event: confirmar_venta())

    def accion_reabastecer(self):
        prod = self.obtener_producto_seleccionado()
        if prod:
            id_p, nombre, stock, _ = prod
            self.ventana_reabastecer(id_p, nombre, stock)

    def ventana_reabastecer(self, id_p, nombre, stock_actual):
        ventana = tk.Toplevel(self.root)
        ventana.title("Reabastecer Producto")
        ventana.geometry("320x180")
        ventana.config(bg="white")
        ventana.transient(self.root)
        ventana.grab_set()

        tk.Label(ventana, text=f"Producto: {nombre}", bg="white", font=("Segoe UI", 10)).pack(pady=10)
        tk.Label(ventana, text="¿Cuántas unidades llegaron?", bg="white", font=("Segoe UI", 10)).pack()
        
        entry_cantidad = ttk.Entry(ventana, width=15, font=("Segoe UI", 12))
        entry_cantidad.pack(pady=5)
        entry_cantidad.focus()

        def confirmar_reabastecer():
            try:
                cantidad = int(entry_cantidad.get())
                if cantidad <= 0:
                    messagebox.showwarning("Error", "La cantidad debe ser mayor a 0.")
                    return
                
                if actualizar_stock_db(id_p, stock_actual + cantidad):
                    messagebox.showinfo("Éxito", f"Se agregaron {cantidad} unidades de {nombre}.")
                    ventana.destroy()
                    self.cargar_datos()
            except ValueError:
                messagebox.showerror("Error", "Ingrese un número entero válido.")

        ttk.Button(ventana, text="Confirmar Reabastecimiento", command=confirmar_reabastecer).pack(pady=10)
        ventana.bind('<Return>', lambda event: confirmar_reabastecer())

    def accion_agregar(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Registrar Nuevo Producto")
        ventana.geometry("400x320")
        ventana.config(bg="white")
        ventana.transient(self.root)
        ventana.grab_set()

        tk.Label(ventana, text="➕ Nuevo Producto", bg="white", fg="#333333", 
                 font=("Segoe UI", 14, "bold")).pack(pady=15)
        tk.Frame(ventana, bg="#e0e0e0", height=2).pack(fill="x", padx=20, pady=(0, 10))

        frame_form = tk.Frame(ventana, bg="white")
        frame_form.pack(pady=10, padx=20, fill="x")

        tk.Label(frame_form, text="Nombre del Producto:", bg="white", font=("Segoe UI", 10)).pack(anchor="w", pady=(5,0))
        entry_nombre = ttk.Entry(frame_form, width=40, font=("Segoe UI", 10))
        entry_nombre.pack(fill="x", pady=(2, 10))

        tk.Label(frame_form, text="Stock Inicial:", bg="white", font=("Segoe UI", 10)).pack(anchor="w", pady=(5,0))
        entry_stock = ttk.Entry(frame_form, width=40, font=("Segoe UI", 10))
        entry_stock.pack(fill="x", pady=(2, 10))

        tk.Label(frame_form, text="Stock Mínimo (para alerta):", bg="white", font=("Segoe UI", 10)).pack(anchor="w", pady=(5,0))
        entry_minimo = ttk.Entry(frame_form, width=40, font=("Segoe UI", 10))
        entry_minimo.pack(fill="x", pady=(2, 10))

        def guardar_producto():
            nombre = entry_nombre.get().strip().title()
            stock = entry_stock.get().strip()
            minimo = entry_minimo.get().strip()

            if not nombre or not stock or not minimo:
                messagebox.showerror("Error", "Todos los campos son obligatorios.")
                return

            try:
                stock = int(stock)
                minimo = int(minimo)
                if stock < 0 or minimo < 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Error", "El Stock y el Mínimo deben ser números positivos.")
                return

            if agregar_producto_db(nombre, stock, minimo):
                messagebox.showinfo("Éxito", f"Producto '{nombre}' registrado correctamente.")
                ventana.destroy()
                self.cargar_datos()
            else:
                messagebox.showerror("Error", "No se pudo agregar. ¿El producto ya existe?")

        btn_guardar = ttk.Button(ventana, text="Guardar Producto", command=guardar_producto, style="Accent.TButton")
        btn_guardar.pack(pady=20, ipadx=20, ipady=5)
        
        entry_nombre.focus() 
        ventana.bind('<Return>', lambda event: guardar_producto())

if __name__ == "__main__":
    root = tk.Tk()
    app = AppBodega(root)
    root.mainloop()