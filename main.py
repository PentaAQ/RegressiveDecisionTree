import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeRegressor, plot_tree
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.preprocessing import LabelEncoder
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# ------------------ VENTANA PARA PREDICCIÓN DE UNA FERIA ------------------ #
class VentanaPrediccion(tk.Toplevel):
    def __init__(self, parent, modelo, columnas_modelo, df_original, encoders, columnas_categoricas):
        super().__init__(parent)
        self.title("Predicción para una feria específica")
        self.geometry("1100x700")

        self.modelo = modelo
        self.columnas_modelo = columnas_modelo
        self.df_original = df_original
        self.encoders = encoders
        self.columnas_categoricas = columnas_categoricas

        self.widgets_por_columna = {}

        main = ttk.Frame(self, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        texto = (
            "Complete los datos de una feria específica usando las mismas variables\n"
            "que se usaron para entrenar el modelo. Luego, el sistema estimará\n"
            "el IngresoTotal (ventas en soles) para esa feria."
        )
        ttk.Label(main, text=texto, justify="left", wraplength=550).pack(anchor="w", pady=(0, 10))

        frame_campos = ttk.LabelFrame(main, text="Variables de entrada", padding=10)
        frame_campos.pack(fill=tk.BOTH, expand=True)

        # Frame con canvas + scroll para los campos
        canvas = tk.Canvas(frame_campos)
        scroll_y = ttk.Scrollbar(frame_campos, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scroll_y.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

        cont_campos = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=cont_campos, anchor="nw")

        cont_campos.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        # Crear un campo por cada columna del modelo
        for col in self.columnas_modelo:
            fila = ttk.Frame(cont_campos)
            fila.pack(fill=tk.X, pady=3)

            ttk.Label(fila, text=col + ":", width=25, anchor="w").pack(side=tk.LEFT)

            if col in self.columnas_categoricas:
                # Combobox con las categorías originales
                valores = sorted(self.df_original[col].unique().tolist())
                cb = ttk.Combobox(fila, values=valores, state="readonly", width=25)
                cb.pack(side=tk.LEFT, padx=5)
                self.widgets_por_columna[col] = cb
            else:
                # Entrada numérica
                entrada = ttk.Entry(fila, width=28)
                entrada.pack(side=tk.LEFT, padx=5)
                self.widgets_por_columna[col] = entrada

        # Botón de predicción
        ttk.Button(main, text="Calcular predicción",
                   command=self.calcular_prediccion).pack(pady=10)

        # Resultado
        self.label_resultado = ttk.Label(
            main,
            text="Resultado: aún no se ha calculado la predicción.",
            foreground="blue"
        )
        self.label_resultado.pack(anchor="w", pady=(5, 0))

    def calcular_prediccion(self):
        # Construimos un diccionario con una fila
        fila = {}

        try:
            for col in self.columnas_modelo:
                widget = self.widgets_por_columna[col]

                if col in self.columnas_categoricas:
                    valor = widget.get().strip()
                    if valor == "":
                        messagebox.showwarning("Datos incompletos", f"Seleccione un valor para '{col}'.")
                        return
                    le = self.encoders[col]
                    valor_cod = le.transform([valor])[0]
                    fila[col] = valor_cod
                else:
                    texto = widget.get().strip().replace(",", ".")
                    if texto == "":
                        messagebox.showwarning("Datos incompletos", f"Ingrese un valor numérico para '{col}'.")
                        return
                    valor_num = float(texto)
                    fila[col] = valor_num

            # Convertimos a DataFrame con una sola fila
            df_nuevo = pd.DataFrame([fila], columns=self.columnas_modelo)

            pred = self.modelo.predict(df_nuevo)[0]

            self.label_resultado.config(
                text=f"Resultado: IngresoTotal estimado ≈ S/ {pred:,.2f}",
                foreground="green"
            )

        except ValueError as ve:
            messagebox.showerror("Error en los datos", f"Revisa los valores ingresados.\n\nDetalle: {ve}")
        except Exception as e:
            messagebox.showerror("Error en la predicción", str(e))


# ------------------ VENTANA DE RESULTADOS ------------------ #
class VentanaResultados(tk.Toplevel):
    def __init__(self, parent, metricas, importancias, y_test, y_pred,
                 modelo, columnas_modelo, df_original, encoders, columnas_categoricas):
        super().__init__(parent)
        self.title("Resultados del modelo")
        self.geometry("1100x700")

        self.metricas = metricas
        self.importancias = importancias
        self.y_test = y_test
        self.y_pred = y_pred
        self.modelo = modelo
        self.columnas_modelo = columnas_modelo
        self.df_original = df_original
        self.encoders = encoders
        self.columnas_categoricas = columnas_categoricas

        main_frame = ttk.Frame(self, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        explicacion = (
            "Se entrenó un Árbol de Decisión de Regresión con profundidad máxima 4.\n"
            "Se usaron las columnas seleccionadas como variables independientes para\n"
            "predecir 'IngresoTotal' a partir de los datos históricos de ferias."
        )
        ttk.Label(main_frame, text=explicacion, justify="left").pack(anchor="w", pady=(0, 8))

        # Métricas
        frame_metricas = ttk.LabelFrame(main_frame, text="Métricas de evaluación", padding=10)
        frame_metricas.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(frame_metricas, text=f"R²:  {metricas['r2']:.4f}").pack(anchor="w")
        ttk.Label(frame_metricas, text=f"MAE: {metricas['mae']:.2f}").pack(anchor="w")
        ttk.Label(frame_metricas, text=f"RMSE: {metricas['rmse']:.2f}").pack(anchor="w")

        # Importancia de variables
        frame_imp = ttk.LabelFrame(main_frame, text="Importancia de variables", padding=10)
        frame_imp.pack(fill=tk.BOTH, expand=False, pady=(0, 10))

        if importancias:
            for nombre, valor in importancias:
                ttk.Label(frame_imp, text=f"{nombre}: {valor*100:.2f}%").pack(anchor="w")
        else:
            ttk.Label(frame_imp, text="El árbol no asignó importancia a ninguna variable.").pack(anchor="w")

        # Botones de gráficos y predicción
        frame_botones = ttk.Frame(main_frame)
        frame_botones.pack(pady=5)

        ttk.Button(frame_botones, text="Ver árbol",
                   command=self.mostrar_arbol).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Predicciones vs reales",
                   command=self.mostrar_predicciones).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Gráfico de importancia",
                   command=self.mostrar_importancias).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Nueva predicción",
                   command=self.abrir_prediccion).pack(side=tk.LEFT, padx=5)

    def mostrar_arbol(self):
        ventana = tk.Toplevel(self)
        ventana.title("Árbol de decisión (4 niveles)")
        ventana.geometry("1100x700")

        fig, ax = plt.subplots(figsize=(12, 8))
        plot_tree(self.modelo,
                  feature_names=self.columnas_modelo,
                  filled=True,
                  rounded=True,
                  fontsize=8,
                  ax=ax)
        ax.set_title("Árbol de decisión de regresión")

        canvas = FigureCanvasTkAgg(fig, master=ventana)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def mostrar_predicciones(self):
        ventana = tk.Toplevel(self)
        ventana.title("Predicciones vs valores reales")
        ventana.geometry("1100x700")

        fig, ax = plt.subplots(figsize=(8, 6))
        ax.scatter(self.y_test, self.y_pred, alpha=0.7)
        minimo = min(self.y_test.min(), self.y_pred.min())
        maximo = max(self.y_test.max(), self.y_pred.max())
        ax.plot([minimo, maximo], [minimo, maximo], "r--", linewidth=2)
        ax.set_xlabel("Valores reales (IngresoTotal)")
        ax.set_ylabel("Predicciones")
        ax.set_title("Comparación entre predicciones y valores reales")
        ax.grid(True, alpha=0.3)

        canvas = FigureCanvasTkAgg(fig, master=ventana)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def mostrar_importancias(self):
        ventana = tk.Toplevel(self)
        ventana.title("Importancia de variables")
        ventana.geometry("1100x700")

        nombres = [n for n, _ in self.importancias]
        valores = [v for _, v in self.importancias]

        fig, ax = plt.subplots(figsize=(8, 6))
        ax.barh(nombres, valores)
        ax.set_xlabel("Importancia")
        ax.set_title("Importancia de cada variable en el árbol")
        ax.grid(True, alpha=0.3)

        canvas = FigureCanvasTkAgg(fig, master=ventana)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def abrir_prediccion(self):
        VentanaPrediccion(
            self,
            self.modelo,
            self.columnas_modelo,
            self.df_original,
            self.encoders,
            self.columnas_categoricas
        )


# ------------------ VENTANA PRINCIPAL ------------------ #
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Predicción de ingresos en ferias ecológicas")
        self.geometry("1100x700")

        # Estilo básico (un poquito mejor diseño)
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except:
            pass
        style.configure("TLabel", font=("Arial", 10))
        style.configure("Titulo.TLabel", font=("Arial", 16, "bold"))
        style.configure("Subtitulo.TLabel", font=("Arial", 12, "bold"))

        self.datos = self.cargar_datos()
        self.encoders = {}
        self.columnas_categoricas = []

        # Contenedor con scroll
        self._crear_contenedor_scroll()
        self.crear_interfaz()

    # ----- Scroll en ventana principal ----- #
    def _crear_contenedor_scroll(self):
        contenedor = ttk.Frame(self)
        contenedor.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(contenedor)
        # scrollbar = ttk.Scrollbar(contenedor, orient="vertical", command=self.canvas.yview)
        # self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        # scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.frame_principal = ttk.Frame(self.canvas)
        self.canvas.create_window((0, 0), window=self.frame_principal, anchor="nw")

        self.frame_principal.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # ----- Carga y verificación de datos ----- #
    def cargar_datos(self):
        try:
            return pd.read_csv("ferias_ecologicas.csv")
        except Exception as e:
            messagebox.showerror("Error al cargar datos", f"No se pudo leer 'ferias_ecologicas.csv'.\n{e}")
            return pd.DataFrame()

    def verificar_datos(self):
        if self.datos.empty:
            messagebox.showerror("Error de datos", "No se pudieron cargar datos. Revisa el CSV.")
            return False

        if "IngresoTotal" not in self.datos.columns:
            messagebox.showerror("Error de datos", "Falta la columna 'IngresoTotal' en el CSV.")
            return False

        if self.datos.isnull().any().any():
            messagebox.showerror(
                "Error de datos",
                "Hay valores faltantes en los datos. Límpialos antes de entrenar."
            )
            return False

        return True

    def preprocesar_datos(self):
        df = self.datos.copy()
        self.columnas_categoricas = df.select_dtypes(include=["object"]).columns.tolist()
        self.encoders = {}

        for col in self.columnas_categoricas:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col])
            self.encoders[col] = le

        return df

    # ----- Interfaz gráfica ----- #
    def crear_interfaz(self):
        ttk.Label(
            self.frame_principal,
            text="Sistema de predicción de ingresos en ferias ecológicas",
            style="Titulo.TLabel"
        ).pack(pady=10)

        # # Descripción del problema
        # frame_exp = ttk.LabelFrame(self.frame_principal, text="Descripción del problema", padding=10)
        # frame_exp.pack(fill=tk.X, padx=15, pady=5)

        # texto = (
        #     "Una empresa de productos ecológicos vende sus productos en ferias itinerantes y desea "
        #     "predecir el ingreso total por ventas (en soles) en una feria específica, en función de "
        #     "diversas condiciones de esa feria.\n\n"
        #     "Se cuenta con datos históricos de varias ferias. Con este programa se entrena un "
        #     "Árbol de Decisión de Regresión de 4 niveles. El usuario puede elegir qué columnas "
        #     "usar como variables independientes (excepto 'IngresoTotal', que es la variable objetivo)."
        # )
        # ttk.Label(frame_exp, text=texto, justify="left", wraplength=900).pack(anchor="w")

        # Info del dataset
        frame_info = ttk.LabelFrame(self.frame_principal, text="Información del conjunto de datos", padding=10)
        frame_info.pack(fill=tk.X, padx=15, pady=5)

        if not self.datos.empty:
            n_filas, n_columnas = self.datos.shape
            ttk.Label(frame_info, text=f"Número de ferias (filas): {n_filas}",
                      style="Subtitulo.TLabel").pack(anchor="w")
            ttk.Label(frame_info, text=f"Número de columnas: {n_columnas}").pack(anchor="w")
            ttk.Label(frame_info, text="Columnas: " + ", ".join(self.datos.columns)).pack(anchor="w")
        else:
            ttk.Label(frame_info, text="No se pudieron cargar datos.").pack(anchor="w")

        # Vista previa de datos
        frame_tabla = ttk.LabelFrame(self.frame_principal, text="Vista previa de los datos", padding=10)
        frame_tabla.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)

        if not self.datos.empty:
            columnas = list(self.datos.columns)
            tree = ttk.Treeview(frame_tabla, columns=columnas, show="headings", height=8)
            for col in columnas:
                tree.heading(col, text=col)
                tree.column(col, width=100, anchor="center")

            for _, fila in self.datos.head(20).iterrows():
                tree.insert("", tk.END, values=list(fila))

            scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical", command=tree.yview)
            tree.configure(yscrollcommand=scroll_y.set)
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        else:
            ttk.Label(frame_tabla, text="Sin datos para mostrar.").pack(anchor="w")

        # Selección de variables
        frame_vars = ttk.LabelFrame(self.frame_principal, text="Selección de variables independientes", padding=10)
        frame_vars.pack(fill=tk.X, padx=15, pady=5)

        ttk.Label(
            frame_vars,
            text="Selecciona las columnas que quieres usar para predecir 'IngresoTotal' "
                 "(puedes elegir varias):",
            justify="left"
        ).pack(anchor="w", pady=(0, 5))

        # Listbox con scroll propio
        frame_listbox = ttk.Frame(frame_vars)
        frame_listbox.pack(fill=tk.X)

        self.listbox = tk.Listbox(
            frame_listbox,
            selectmode=tk.MULTIPLE,
            height=7,
            exportselection=False
        )
        if not self.datos.empty:
            for col in self.datos.columns:
                if col != "IngresoTotal":
                    self.listbox.insert(tk.END, col)

        scroll_lb = ttk.Scrollbar(frame_listbox, orient=tk.VERTICAL, command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=scroll_lb.set)

        self.listbox.pack(side=tk.LEFT, fill=tk.X, expand=True)
        scroll_lb.pack(side=tk.RIGHT, fill=tk.Y)

        ttk.Button(frame_vars, text="Entrenar modelo (profundidad 4)",
                   command=self.entrenar_modelo).pack(pady=8)

        # Estado
        self.label_estado = ttk.Label(
            self.frame_principal,
            text="Estado: esperando entrenamiento...",
            foreground="blue"
        )
        self.label_estado.pack(anchor="w", padx=15, pady=(5, 15))

    # ----- Entrenamiento del modelo ----- #
    def entrenar_modelo(self):
        if not self.verificar_datos():
            return

        indices = self.listbox.curselection()
        if not indices:
            messagebox.showwarning("Selección incompleta", "Debes seleccionar al menos una columna.")
            return

        columnas_seleccionadas = [self.listbox.get(i) for i in indices]

        try:
            df_proc = self.preprocesar_datos()

            X = df_proc[columnas_seleccionadas]
            y = df_proc["IngresoTotal"]

            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )

            modelo = DecisionTreeRegressor(max_depth=4, random_state=42)
            modelo.fit(X_train, y_train)

            y_pred = modelo.predict(X_test)

            if np.isnan(y_pred).any() or np.isinf(y_pred).any():
                messagebox.showerror("Error en predicciones", "Las predicciones contienen valores no válidos.")
                return

            metricas = {
                "r2": r2_score(y_test, y_pred),
                "mae": mean_absolute_error(y_test, y_pred),
                "rmse": np.sqrt(mean_squared_error(y_test, y_pred)),
            }

            importancias = list(zip(columnas_seleccionadas, modelo.feature_importances_))
            importancias.sort(key=lambda x: x[1], reverse=True)

            self.label_estado.config(
                text=f"Estado: modelo entrenado correctamente. R² en prueba = {metricas['r2']:.4f}",
                foreground="green"
            )

            # Ventana de resultados con métricas, gráficos y opción de predicción
            VentanaResultados(
                self,
                metricas,
                importancias,
                y_test.values,
                y_pred,
                modelo,
                columnas_seleccionadas,
                self.datos,
                self.encoders,
                self.columnas_categoricas
            )

        except Exception as e:
            messagebox.showerror("Error al entrenar modelo", str(e))
            self.label_estado.config(
                text="Estado: ocurrió un error al entrenar el modelo.",
                foreground="red"
            )


# ------------------ MAIN ------------------ #
if __name__ == "__main__":
    app = App()
    app.mainloop()
