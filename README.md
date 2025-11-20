# Predicción de ingresos en ferias ecológicas (Aplicación con Árbol de Decisión)

Este documento explica, con palabras sencillas, qué hace el programa de `main.py`, cómo usarlo y qué significa cada parte.
Está pensado para una persona que **no sabe programar**, pero quiere entender **qué hace el sistema y cómo lo hace**.

---

## 1. ¿Qué problema intenta resolver este programa?

La idea del programa es ayudar a una empresa que vende productos ecológicos en **ferias** (mercados, eventos, etc.) y que quiere:

- **Predecir el ingreso total en soles** (`IngresoTotal`) que podría obtener en una feria específica.
- Basarse en **datos históricos** de ferias anteriores (archivo `ferias_ecologicas.csv`).
- Utilizar un modelo de **Inteligencia Artificial simple** llamado **Árbol de Decisión de Regresión**.

En palabras simples:

> El sistema aprende de ferias pasadas (por ejemplo: lugar, número de asistentes, día de la semana, clima, etc.)
> y luego estima cuánto dinero se podría ganar en una nueva feria con condiciones parecidas.

---

## 2. ¿Qué archivos necesitas?

- **`main.py`**
  
  El programa principal. Al ejecutarlo, se abre una ventana gráfica (no se usa consola de texto).

- **`ferias_ecologicas.csv`**
  
  Un archivo de Excel en formato CSV, con los datos históricos de las ferias.
  Debe estar en la **misma carpeta** que `main.py`.

  Este archivo debe contener, entre otras, una columna llamada **`IngresoTotal`**
  (esa es la columna que el modelo intentará predecir).

---

## 3. ¿Cómo ejecutar la aplicación? (sin entrar en detalles técnicos)

Alguien que sepa abrir un programa de Python puede hacer algo como:

```bash
python main.py
```

Al ejecutar, se abrirá una ventana con el título:

**“Predicción de ingresos en ferias ecológicas”**

Desde esta ventana podrás:

- Ver un resumen del conjunto de datos.
- Ver una tabla con algunas filas de ejemplo.
- Elegir qué variables quieres usar para predecir `IngresoTotal`.
- Entrenar el modelo.
- Ver resultados, métricas, gráficos y hacer predicciones para una feria concreta.

---

## 4. ¿Qué ves al abrir la aplicación?

La clase principal se llama `App` y crea la **ventana principal**. Esa ventana incluye:

- **Título principal**

  Muestra el texto:

  > “Sistema de predicción de ingresos en ferias ecológicas”

- **Información del conjunto de datos**

  - Muestra cuántas filas (ferias) y cuántas columnas tiene el CSV.
  - Indica el **nombre de todas las columnas** disponibles.
  - Si el archivo `ferias_ecologicas.csv` no se pudo cargar, avisa con un mensaje.

- **Vista previa de los datos**

  - Se ve una **tabla** con algunas filas (máximo 20) de los datos cargados.
  - Sirve para que el usuario entienda qué tipo de información hay:
    por ejemplo, columnas como `Lugar`, `NumeroPuestos`, `Clima`, `IngresoTotal`, etc.
  - Si no hay datos, se muestra el mensaje “Sin datos para mostrar”.

- **Selección de variables independientes**

  - Hay un recuadro llamado:
    
    > “Selección de variables independientes”

  - Dentro hay una lista de columnas (todas menos `IngresoTotal`).
  - El usuario **elige qué columnas** quiere usar para predecir `IngresoTotal`.
  - Se pueden seleccionar varias columnas a la vez.

  Debajo hay un botón:

  > “Entrenar modelo (profundidad 4)”

  Este botón **entrena el modelo de predicción** usando las columnas seleccionadas.

- **Etiqueta de estado**

  - Abajo aparece un texto tipo:
    - “Estado: esperando entrenamiento...”, o
    - Si todo sale bien: “Estado: modelo entrenado correctamente. R² en prueba = ...”, o
    - Un mensaje de error si algo falla.

---

## 5. ¿Qué hace el programa con los datos? (explicación sencilla)

### 5.1. Cargar los datos (`cargar_datos`)

- El programa intenta leer `ferias_ecologicas.csv`.
- Si **no puede**, muestra un mensaje de error y deja los datos vacíos.
- Si **puede**, guarda todo en una tabla interna (`self.datos`) usando `pandas`.

Piensa en `self.datos` como una hoja de Excel cargada en memoria.

---

### 5.2. Verificar que los datos son utilizables (`verificar_datos`)

Antes de entrenar el modelo, el programa revisa:

- **Que haya datos**  
  Si la tabla está vacía, muestra:
  
  > “No se pudieron cargar datos. Revisa el CSV.”

- **Que exista la columna `IngresoTotal`**  
  Esa es la columna que queremos predecir.  
  Si no está, muestra:
  
  > “Falta la columna 'IngresoTotal' en el CSV.”

- **Que no haya valores faltantes (vacíos)**  
  Si hay celdas vacías (`NaN`), muestra:
  
  > “Hay valores faltantes en los datos. Límpialos antes de entrenar.”

Si algo falla en estas verificaciones, **no se puede entrenar el modelo**.

---

### 5.3. Transformar datos de texto en números (`preprocesar_datos`)

Los modelos de este tipo **necesitan números**.  
Muchas veces, en las columnas hay texto, por ejemplo:

- `Lugar` = “Lima”, “Arequipa”, “Cusco”
- `Clima` = “Soleado”, “Nublado”, “Lluvioso”

El programa identifica **todas las columnas de texto** y las convierte en números usando algo llamado `LabelEncoder`.
En términos sencillos:

- Asigna un número a cada categoría.  
  Ejemplos (no exactos, solo ilustrativos):
  - `Lugar`: “Lima” → 0, “Arequipa” → 1, “Cusco” → 2.
  - `Clima`: “Soleado” → 0, “Nublado” → 1, “Lluvioso” → 2.

- Guarda internamente este “diccionario” de conversiones  
  (en `self.encoders`) para poder hacer el proceso inverso cuando se pidan predicciones con texto.

---

## 6. ¿Qué pasa cuando pulsas “Entrenar modelo (profundidad 4)”? (`entrenar_modelo`)

El método que se ejecuta se llama `entrenar_modelo`.  
El flujo es:

- **Verificación de datos**  
  Llama a `verificar_datos()`. Si algo está mal, no sigue adelante.

- **Revisar qué columnas seleccionó el usuario**  
  Si el usuario no seleccionó nada, muestra una advertencia:  
  “Debes seleccionar al menos una columna.”

- **Preprocesar los datos**  
  Llama a `preprocesar_datos()` para convertir las columnas de texto en números.

- **Separar variables explicativas y objetivo**
  
  - `X`: contiene las columnas seleccionadas por el usuario. Son las “variables independientes”.
  - `y`: contiene solo la columna `IngresoTotal`. Es la “variable objetivo”.

- **Dividir en datos de entrenamiento y prueba**  
  Se separa el conjunto de datos en dos partes:
  
  - Entrenamiento: 80%
  - Prueba: 20%

  Esto permite entrenar con una parte y evaluar con otra parte que el modelo no ha visto.

- **Crear y entrenar el modelo**  
  Se construye un **Árbol de Decisión de Regresión** con:

  - Profundidad máxima = 4 (es decir, 4 niveles de decisiones).

  El modelo **aprende** a partir de `X_train` y `y_train`.

  En lenguaje no técnico:

  > El árbol crea una serie de “preguntas” sobre las variables
  > (por ejemplo, “¿Número de asistentes > 500?”)
  > y, siguiendo esas decisiones, llega a una estimación del ingreso.

- **Hacer predicciones sobre la parte de prueba**  
  Usa `X_test` para predecir `y_pred`.

- **Calcular métricas de calidad**

  Se calculan tres medidas:

  - **R² (R cuadrado)**: Dice qué tan bien explica el modelo los datos.
  - **MAE (Error Absoluto Medio)**: Promedio de los errores en valor absoluto.
  - **RMSE (Raíz del Error Cuadrático Medio)**: Otra medida del error, más sensible a errores grandes.

- **Importancia de las variables**  
  El modelo guarda una importancia para cada variable seleccionada.

- **Actualizar el estado y abrir la ventana de resultados**  
  Cambia el texto de estado a algo como:
  
  “Estado: modelo entrenado correctamente. R² en prueba = 0.85”  
  y abre una nueva ventana llamada `VentanaResultados`.

---

## 7. ¿Qué muestra la ventana de resultados? (`VentanaResultados`)

La clase `VentanaResultados` se abre después de entrenar el modelo.  
Esta ventana incluye:

- **Explicación del modelo**  
  Indica que se entrenó un Árbol de Decisión de Regresión con las columnas seleccionadas.

- **Métricas de evaluación**  
  Muestra:

  - **R²** (qué tan bien explica el modelo).
  - **MAE** (error medio).
  - **RMSE** (otra medida de error).

- **Importancia de variables**  
  Lista las variables con su importancia en porcentaje, por ejemplo:

  - `NumeroAsistentes: 45.12%`
  - `Clima: 30.50%`
  - `DiaSemana: 24.38%`

- **Botones para ver gráficos y hacer una nueva predicción**

  - `Ver árbol`: Muestra un diagrama del árbol de decisión.
  - `Predicciones vs reales`: Muestra los valores reales vs los predichos.
  - `Gráfico de importancia`: Muestra un gráfico de barras con la importancia de cada variable.
  - `Nueva predicción`: Abre la ventana de `VentanaPrediccion`.

---

## 8. Predicción para una feria específica (`VentanaPrediccion`)

La clase `VentanaPrediccion` permite introducir manualmente los datos de una feria y obtener una predicción.

### 8.1. ¿Qué aparece en esta ventana?

- Un texto que explica que hay que rellenar las mismas variables usadas al entrenar.
- Un formulario con **un campo por cada variable del modelo**:

  - Si la variable es **categórica** (de texto), aparece un **menú desplegable** con las opciones (por ejemplo, tipos de clima).
  - Si la variable es **numérica**, aparece una **caja de texto** para escribir el valor.

- Un botón: `Calcular predicción`.

- Una etiqueta de resultado donde se mostrará algo como:

  > “Resultado: IngresoTotal estimado ≈ S/ 3,450.75”

### 8.2. ¿Qué hace internamente al pulsar “Calcular predicción”? (`calcular_prediccion`)

- **Leer todos los campos**

  Para cada variable:

  - Si es categórica: toma el texto seleccionado. Si está vacío, avisa.
  - Si es numérica: lee el texto, convierte `,` en `.` y lo transforma a número.

- **Crear una fila nueva de datos**  
  Construye una tabla con **una sola fila** que contiene todos los valores introducidos.

- **Pedir al modelo la predicción**  
  Llama al modelo entrenado para que calcule `IngresoTotal`.

- **Mostrar el resultado**  
  Actualiza el texto del resultado con el valor estimado formateado en soles.

- **Manejo de errores**  
  Si se ingresan datos incorrectos (por ejemplo, texto donde debe ir un número), se muestra un mensaje amigable.

---

## 9. Ejemplo de uso para una persona no técnica

Imagina este flujo:

1. Tienes un archivo `ferias_ecologicas.csv` con datos de ferias pasadas (ciudad, número de stands, clima, día, `IngresoTotal`, etc.).
2. Ejecutas `main.py` y se abre la ventana principal.
3. Compruebas que la información del dataset y la vista previa tengan sentido.
4. En “Selección de variables independientes”, eliges las columnas que crees que influyen en el ingreso.
5. Pulsas **“Entrenar modelo (profundidad 4)”**.
6. Si todo está bien, el programa muestra que el modelo se entrenó y abre la ventana de resultados.
7. En esa ventana puedes:
   - Ver las métricas (`R²`, `MAE`, `RMSE`).
   - Ver qué variables son más importantes.
   - Visualizar el árbol y la comparación entre predicciones y valores reales.
   - Ir a `Nueva predicción` para estimar el ingreso de una feria futura.
8. En la ventana de predicción, introduces los datos de la nueva feria y pulsas **“Calcular predicción”**.
9. El programa te da una estimación de `IngresoTotal` en soles.

---

## 10. Resumen conceptual (sin tecnicismos fuertes)

- **Datos históricos** (CSV) → se cargan y se revisan.
- **Variables de texto** → se convierten a números para que el modelo pueda trabajar.
- **Selección de variables** → eliges qué factores quieres que el modelo tenga en cuenta.
- **Entrenamiento del modelo** → el Árbol de Decisión aprende patrones.
- **Evaluación** → el programa te dice qué tan bien aprendió (métricas).
- **Visualización** → puedes ver el árbol, el desempeño y la importancia de cada variable.
- **Predicción nueva** → introduces los datos de una feria futura y el modelo estima el ingreso.

Con este README, incluso alguien sin experiencia en programación puede entender qué hace la aplicación, cómo usarla y cómo interpretar sus resultados.
