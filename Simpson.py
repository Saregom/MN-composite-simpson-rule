import tkinter as tk
from tkinter import messagebox, scrolledtext
import math
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

entrada_funcion = None
entrada_a = None
entrada_b = None
entrada_n = None
salida_resultado = None
texto_formula = None
canvas_grafico = None

# evaluar expresion matematica ingresada por el usuario segun x
def evaluar_funcion(expr, x):
    try:
        expr = expr.replace("^", "**") # potencias
        
        return eval(expr, {
            "__builtins__": None,
            "sin": math.sin,
            "cos": math.cos,
            "tan": math.tan,
            "sqrt": math.sqrt,
            "log": math.log,
            "exp": math.exp,
            "pi": math.pi,
            "e": math.e, 
            "x": x,
        })
    except Exception:
        raise ValueError("Error al evaluar la función")

# regla compuesta de Simpson
def calcular_simpson(expr, a, b, n):
    if n % 2 != 0:
        raise ValueError("n debe ser un número par")

    h = (b - a) / n # longitud del subintervalo
    suma = evaluar_funcion(expr, a) + evaluar_funcion(expr, b) # f(a) + f(b)

    for i in range(1, n):
        x = a + i * h # punto actual
        if i % 2 == 0:
            suma += 2 * evaluar_funcion(expr, x) # suma si es par
        else:
            suma += 4 * evaluar_funcion(expr, x) # suma si es impar

    return (h / 3) * suma

# Genera la fórmula de Simpson por pasos para mostrar detalladamente
def calcular_simpson_por_pasos(expr, a, b, n):
    h = (b - a) / n

    puntos = []
    for i in range(n + 1):
        xi = a + i * h
        yi = evaluar_funcion(expr, xi)
        coef = 1 if i == 0 or i == n else (4 if i % 2 != 0 else 2)
        puntos.append((xi, yi, coef))
    
    formula = f"Fórmula de Simpson Compuesta:\n\n"
    formula += f"h = (b - a) / n\n"
    formula += f"h = ({b} - {a}) / {n} = {h:.3f}\n\n"
    formula += f"Puntos evaluados:\n"
    
    for i, (xi, yi, coef) in enumerate(puntos):
        formula += f"  x{i} = {xi:.3f},  f(x{i}) = {yi:.3f}\n"
    
    suma_texto = " + ".join([f"{coef}*{yi:.3f}" for xi, yi, coef in puntos])
    resultado = (h / 3) * sum([coef * yi for xi, yi, coef in puntos])
    
    formula += f"\nCálculo:\n"
    formula += f"  ({h:.3f} / 3) * [{suma_texto}]\n"
    formula += f"  = {resultado:.10f}\n"
    
    return formula

# calcular la parabola de simpson por cada grupo de 3 puntos usando interpolación de Lagrange
def parabola_lagrange(x0, y0, x1, y1, x2, y2, x_vals):
    y_vals = []
    for x in x_vals:
        # Polinomio de Lagrange de grado 2
        L0 = ((x - x1) * (x - x2)) / ((x0 - x1) * (x0 - x2))
        L1 = ((x - x0) * (x - x2)) / ((x1 - x0) * (x1 - x2))
        L2 = ((x - x0) * (x - x1)) / ((x2 - x0) * (x2 - x1))
        y = y0 * L0 + y1 * L1 + y2 * L2
        y_vals.append(y)
    return y_vals

# proceso principal al presionar el boton calcular
def calcular(event=None):
    global canvas_grafico
    
    try:
        # Validar que los campos no esten vacios
        func_str = entrada_funcion.get().strip() if entrada_funcion else ""
        a_str = entrada_a.get().strip() if entrada_a else ""
        b_str = entrada_b.get().strip() if entrada_b else ""
        n_str = entrada_n.get().strip() if entrada_n else ""

        if not func_str or not a_str or not b_str or not n_str:
            messagebox.showerror("Error", "Los campos no pueden estar vacíos")
            return

        expr = func_str
        a = float(a_str)
        b = float(b_str)
        n = int(n_str)

        # ==== Resultado de Simpson ====
        resultado = calcular_simpson(expr, a, b, n)
        salida_resultado.config(text=f"Resultado aproximado: {resultado:.10f}")
        
        # ==== Formula detallada ====
        formula = calcular_simpson_por_pasos(expr, a, b, n)
        texto_formula.delete(1.0, tk.END)
        texto_formula.insert(1.0, formula)
        
        # ==== Grafico ====
        h = (b - a) / n
        
        # Puntos para la curva original
        x_curva = np.linspace(a, b, 500)
        y_curva = [evaluar_funcion(expr, xi) for xi in x_curva]
        
        # Puntos de Simpson
        x_simpson = [a + i * h for i in range(n + 1)]
        y_simpson = [evaluar_funcion(expr, xi) for xi in x_simpson]
        
        # crear grafico
        fig = Figure(figsize=(6, 4), dpi=100)
        ax = fig.add_subplot(111)
        
        # Graficar funcion original
        ax.plot(x_curva, y_curva, 'b-', linewidth=2, label='f(x) original', alpha=0.6)
        
        # Graficar puntos de Simpson
        ax.plot(x_simpson, y_simpson, 'ro', markersize=8, label='Puntos Simpson', zorder=5)
        
        # lineas verticales en los puntos para mejor visualizacion
        for xi, yi in zip(x_simpson, y_simpson):
            ax.plot([xi, xi], [0, yi], 'r--', alpha=0.3, linewidth=1)
        
        # Dibujar parabolas para puntos de simpson
        for i in range(0, n, 2):
            if i + 2 < len(x_simpson):
                # grupos de 3 puntos
                x0, x1, x2 = x_simpson[i], x_simpson[i+1], x_simpson[i+2]
                y0, y1, y2 = y_simpson[i], y_simpson[i+1], y_simpson[i+2]

                x_parab = np.linspace(x0, x2, 100)
                y_parab = parabola_lagrange(x0, y0, x1, y1, x2, y2, x_parab)
  
                if i == 0:
                    ax.plot(x_parab, y_parab, 'g-', linewidth=2.5, label='Parábolas Simpson', alpha=0.8)
                else:
                    ax.plot(x_parab, y_parab, 'g-', linewidth=2.5, alpha=0.8)
                
                ax.fill_between(x_parab, 0, y_parab, alpha=0.15, color='green')
        
        ax.set_xlabel('x')
        ax.set_ylabel('f(x)')
        ax.set_title(f'Aproximación de Simpson (n={n})')
        ax.legend()
        ax.grid(True, alpha=0.3)
        ax.axhline(y=0, color='k', linewidth=0.5)
        ax.axvline(x=0, color='k', linewidth=0.5)
        
        # Limpiar canvas anterior si existe
        if canvas_grafico is not None:
            canvas_grafico.get_tk_widget().destroy()
        
        # Crear nuevo canvas
        canvas_grafico = FigureCanvasTkAgg(fig, master=frame_grafico)
        canvas_grafico.draw()
        canvas_grafico.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    except Exception as e:
        messagebox.showerror("Error", str(e))

def crear_interfaz():
    global entrada_funcion, entrada_a, entrada_b, entrada_n, salida_resultado, texto_formula, canvas_grafico, frame_grafico
    
    # Crear ventana
    ventana = tk.Tk()
    ventana.title("Regla Compuesta de Simpson")
    
    # Configurar tamaño y centrar ventana
    width = 1200
    height = 700
    ventana.update_idletasks()
    screen_width = ventana.winfo_screenwidth()
    screen_height = ventana.winfo_screenheight()
    x = (screen_width // 2) - (width // 2)
    y = (screen_height // 2) - (height // 2)
    ventana.geometry(f"{width}x{height}+{x}+{y}")
    ventana.configure(bg="#f0f0f0")

    # Frame izquierdo para las entradas
    frame_izq = tk.Frame(ventana, bg="#f0f0f0")
    frame_izq.pack(side=tk.LEFT, fill=tk.BOTH, padx=10, pady=10)

    # titulo
    label_titulo = tk.Label(frame_izq, text="Regla Compuesta de Simpson", font=("Arial", 16, "bold"), bg="#f0f0f0")
    label_titulo.pack(pady=10)

    # Campos de entrada
    tk.Label(frame_izq, text="Función f(x):", bg="#f0f0f0").pack()
    entrada_funcion = tk.Entry(frame_izq, width=40)
    entrada_funcion.pack(pady=5)

    tk.Label(frame_izq, text="Límite inferior a:", bg="#f0f0f0").pack()
    entrada_a = tk.Entry(frame_izq, width=40)
    entrada_a.pack(pady=5)

    tk.Label(frame_izq, text="Límite superior b:", bg="#f0f0f0").pack()
    entrada_b = tk.Entry(frame_izq, width=40)
    entrada_b.pack(pady=5)

    tk.Label(frame_izq, text="Número de subintervalos n (par):", bg="#f0f0f0").pack()
    entrada_n = tk.Entry(frame_izq, width=40)
    entrada_n.pack(pady=5)

    # boton calcular
    tk.Button(frame_izq, text="Calcular", command=calcular, bg="#4CAF50", fg="white", width=20, height=2).pack(pady=15)

    # etiqueta resultado
    salida_resultado = tk.Label(frame_izq, text="", font=("Arial", 12, "bold"), bg="#f0f0f0", fg="#2E7D32")
    salida_resultado.pack(pady=10)

    # area de texto para la formula detallada
    tk.Label(frame_izq, text="Fórmula detallada:", bg="#f0f0f0", font=("Arial", 10, "bold")).pack()
    texto_formula = scrolledtext.ScrolledText(frame_izq, width=50, height=20, font=("Courier", 9), wrap=tk.WORD)
    texto_formula.pack(pady=5)

    # Frame derecho para el grafico
    frame_der = tk.Frame(ventana, bg="#f0f0f0")
    frame_der.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

    tk.Label(frame_der, text="Gráfico de la función y aproximación", bg="#f0f0f0", font=("Arial", 12, "bold")).pack(pady=5)
    
    frame_grafico = tk.Frame(frame_der, bg="white")
    frame_grafico.pack(fill=tk.BOTH, expand=True)

    # Escuchar la tecla Enter para calcular
    ventana.bind('<Return>', calcular)
    ventana.bind('<KP_Enter>', calcular)
    entrada_funcion.focus_set()

    ventana.mainloop()

if __name__ == "__main__":
    crear_interfaz()