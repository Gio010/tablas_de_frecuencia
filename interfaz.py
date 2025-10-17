import tkinter as tk
from tkinter import filedialog, messagebox
from tkhtmlview import HTMLLabel
from operaciones import EstadisticaBasica

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Tabla de Frecuencia - Vista HTML")
        self.root.geometry("1000x700")
        
        self.estadistica = EstadisticaBasica()
        
        # Botón para cargar archivo
        self.btn_cargar = tk.Button(root, text="📂 Cargar archivo .txt", command=self.cargar_archivo)
        self.btn_cargar.pack(pady=10)
        
        # Área HTML
        self.html_area = HTMLLabel(root, html="<h3>Esperando datos...</h3>", background="white")
        self.html_area.pack(expand=True, fill='both', padx=10, pady=10)
    
    def cargar_archivo(self):
        ruta = filedialog.askopenfilename(filetypes=[("Archivos de texto", "*.txt")])
        if ruta:
            if self.estadistica.cargar_datos_desde_archivo(ruta):
                if self.estadistica.calcular_estadisticas():
                    html = self.generar_html()
                    self.html_area.set_html(html)
    
    def generar_html(self):
        r = self.estadistica.resultado
        tabla = r['tabla']

        # Encabezado HTML completo con estilo
        html = """
        <html>
        <head>
        <style>
            body {
                font-family: Arial;
                padding: 10px;
                text-align: center;
            }
            table {
                border-collapse: collapse;
                width: 100%;
                margin-top: 10px;
            }
            th, td {
                border: 1px solid #ccc;
                padding: 6px;
                text-align: center;
                font-size: 12px;
            }
            th {
                background-color: #f0f0f0;
            }
            tr.total {
                font-weight: bold;
                background-color: #e8e8e8;
            }
        </style>
        </head>
        <body>
        """

        html += f"<h2>Reporte Estadístico</h2>"
        html += f"<p><strong>Total de datos (N):</strong> {r['N']}</p>"

        columnas = [
            'valor', 'f', 'Fr', 'Fr_porcentaje', 'F_acum', 'xf',
            'x_menos_media', 'x_menos_media2', 'f_x_menos_media2',
            'x_menos_media3', 'f_x_menos_media3'
        ] if r['tipo'] == 'no_agrupados' else [
            'intervalo', 'marca', 'f', 'Fr', 'Fr_porcentaje', 'F_acum', 'xf',
            'x_menos_media', 'x_menos_media2', 'f_x_menos_media2',
            'x_menos_media3', 'f_x_menos_media3'
        ]

        html += "<table><tr>"
        for col in columnas:
            html += f"<th>{col}</th>"
        html += "</tr>"

        for fila in tabla:
            html += "<tr>"
            for col in columnas:
                valor = fila.get(col, '')
                if isinstance(valor, float):
                    html += f"<td>{valor:.4f}</td>"
                else:
                    html += f"<td>{valor}</td>"
            html += "</tr>"

        html += "<tr class='total'>"
        if r['tipo'] == 'no_agrupados':
            html += f"<td>Totales</td><td>{r['N']}</td><td>1.0000</td><td>100.00</td><td>-</td><td>{r['suma_xf']:.2f}</td>"
            html += f"<td>-</td><td>-</td><td>{r['suma_f_desviaciones2']:.4f}</td><td>-</td><td>{r['suma_f_desviaciones3']:.4f}</td>"
        else:
            html += f"<td>Totales</td><td>-</td><td>{r['N']}</td><td>1.0000</td><td>100.00</td><td>-</td><td>{r['suma_xf']:.2f}</td>"
            html += f"<td>-</td><td>-</td><td>{r['suma_f_desviaciones2']:.4f}</td><td>-</td><td>{r['suma_f_desviaciones3']:.4f}</td>"
        html += "</tr></table>"

        html += f"""
        <h3>Cálculos Estadísticos</h3>
        <p><strong>Media (μ):</strong> Σ(x·f)/N = {r['suma_xf']:.2f} / {r['N']} = {r['media']:.4f}</p>
        <p><strong>Varianza (σ²):</strong> Σf(x-μ)² / N = {r['suma_f_desviaciones2']:.4f} / {r['N']} = {r['varianza']:.4f}</p>
        <p><strong>Desviación estándar (σ):</strong> √σ² = √{r['varianza']:.4f} = {r['desviacion_estandar']:.4f}</p>
        <p><strong>Asimetría (g₁):</strong> Σf(x-μ)³ / (N·σ³) = {r['suma_f_desviaciones3']:.4f} / ({r['N']} × {r['desviacion_estandar']:.4f}³) = {r['asimetria']:.4f}</p>
        <p><strong>Interpretación:</strong> {r['interpretacion']}</p>
        """

        if r['tipo'] == 'agrupados':
            html += f"""
            <h3>Información de Agrupación</h3>
            <p><strong>Mínimo:</strong> {r['minimo']}</p>
            <p><strong>Máximo:</strong> {r['maximo']}</p>
            <p><strong>Rango:</strong> {r['rango']}</p>
            <p><strong>Número de clases (k):</strong> {r['k']:.4f} ≈ {r['k_aproximado']}</p>
            <p><strong>Ancho de clase:</strong> {r['ancho']}</p>
            """

        html += "</body></html>"
        return html

# Ejecutar la app
if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()