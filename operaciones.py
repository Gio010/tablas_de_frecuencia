import math
import os

class EstadisticaBasica:
    def __init__(self):
        self.datos = []
        self.resultado = None
    
    def cargar_datos_desde_archivo(self, ruta_archivo):
        """Carga datos desde un archivo .txt con valores separados por comas"""
        try:
            with open(ruta_archivo, 'r', encoding='utf-8') as archivo:
                contenido = archivo.read().strip()
            
            # Separar por comas y limpiar espacios
            datos_str = [x.strip() for x in contenido.split(',') if x.strip()]
            
            # Convertir a números y validar
            self.datos = []
            for dato in datos_str:
                try:
                    self.datos.append(float(dato))
                except ValueError:
                    print(f"Error: '{dato}' no es un número válido")
                    return False
            
            print(f"✓ Datos cargados exitosamente: {len(self.datos)} valores")
            return True
            
        except FileNotFoundError:
            print(f"Error: No se encontró el archivo '{ruta_archivo}'")
            return False
        except Exception as e:
            print(f"Error al leer el archivo: {str(e)}")
            return False
    
    def decidir_tipo_calculo(self):
        """Decide si usar datos agrupados o no agrupados"""
        if not self.datos:
            return "error"
        
        valores_unicos = len(set(self.datos))
        
        # Si hay más de 5 valores únicos, usar datos agrupados
        if valores_unicos > 5:
            return "agrupados"
        else:
            return "no_agrupados"
    
    def calcular_estadisticas(self):
        """Calcula todas las estadísticas según el tipo decidido"""
        if not self.datos:
            print("Error: No hay datos cargados")
            return False
        
        tipo = self.decidir_tipo_calculo()
        print(f"Tipo de cálculo: {tipo}")
        
        if tipo == "no_agrupados":
            self.resultado = self._calcular_no_agrupados()
        else:
            self.resultado = self._calcular_agrupados()
        
        return True
    
    def _calcular_no_agrupados(self):
        """Calcula tabla de frecuencias para datos NO agrupados"""
        N = len(self.datos)
        
        # Obtener valores únicos ordenados
        valores_unicos = sorted(set(self.datos))
        
        # Calcular frecuencias
        frecuencias = {}
        for valor in valores_unicos:
            frecuencias[valor] = self.datos.count(valor)
        
        # Construir tabla
        tabla = []
        suma_xf = 0
        F_acum = 0
        
        for valor in valores_unicos:
            f = frecuencias[valor]
            Fr = f / N
            Fr_porcentaje = Fr * 100
            F_acum += f
            xf = valor * f
            suma_xf += xf
            
            # Agregar fila inicial
            tabla.append({
                'valor': valor,
                'f': f,
                'Fr': Fr,
                'Fr_porcentaje': Fr_porcentaje,
                'F_acum': F_acum,
                'xf': xf
            })
        
        # Calcular media
        media = suma_xf / N
        
        # Calcular desviaciones
        suma_f_desviaciones2 = 0
        suma_f_desviaciones3 = 0
        
        for fila in tabla:
            valor = fila['valor']
            f = fila['f']
            
            # Desviación (x - μ)
            desviacion = valor - media
            # (x - μ)²
            desviacion2 = desviacion ** 2
            # (x - μ)³
            desviacion3 = desviacion ** 3
            # f·(x - μ)²
            f_desviacion2 = f * desviacion2
            # f·(x - μ)³
            f_desviacion3 = f * desviacion3
            
            # Actualizar fila con nuevos cálculos
            fila['x_menos_media'] = desviacion
            fila['x_menos_media2'] = desviacion2
            fila['f_x_menos_media2'] = f_desviacion2
            fila['x_menos_media3'] = desviacion3
            fila['f_x_menos_media3'] = f_desviacion3
            
            suma_f_desviaciones2 += f_desviacion2
            suma_f_desviaciones3 += f_desviacion3
        
        # Calcular estadísticos finales
        varianza = suma_f_desviaciones2 / N
        desviacion_estandar = math.sqrt(varianza)
        denominador = N * (desviacion_estandar ** 3)
        asimetria = suma_f_desviaciones3 / denominador if denominador != 0 else 0
        
        # Interpretar asimetría
        interpretacion = self._interpretar_asimetria(asimetria)
        
        return {
            'tipo': 'no_agrupados',
            'tabla': tabla,
            'N': N,
            'media': media,
            'varianza': varianza,
            'desviacion_estandar': desviacion_estandar,
            'asimetria': asimetria,
            'interpretacion': interpretacion,
            'suma_xf': suma_xf,
            'suma_f_desviaciones2': suma_f_desviaciones2,
            'suma_f_desviaciones3': suma_f_desviaciones3
        }
    
    def _calcular_agrupados(self):
        """Calcula tabla de frecuencias para datos AGRUPADOS"""
        N = len(self.datos)
        minimo = min(self.datos)
        maximo = max(self.datos)
        rango = maximo - minimo
        
        # Paso 1: Calcular número de clases (Regla de Sturges)
        k = 1 + 3.322 * math.log10(N)
        k_aproximado = round(k)
        
        # Paso 2: Calcular ancho de clase (redondear hacia arriba)
        ancho = math.ceil(rango / k_aproximado)
        
        # Paso 3: Crear intervalos
        intervalos = []
        inicio = minimo
        
        for i in range(k_aproximado):
            fin = inicio + ancho
            intervalos.append((inicio, fin))
            inicio = fin
        
        # Paso 4: Calcular frecuencias por intervalo
        frecuencias = [0] * len(intervalos)
        marcas_clase = []
        
        for i, (ini, fin) in enumerate(intervalos):
            # Marca de clase (punto medio)
            marca = (ini + fin) / 2
            marcas_clase.append(marca)
            
            # Contar datos en el intervalo
            if i == len(intervalos) - 1:  # Último intervalo incluye fin
                contador = sum(1 for dato in self.datos if ini <= dato <= fin)
            else:
                contador = sum(1 for dato in self.datos if ini <= dato < fin)
            
            frecuencias[i] = contador
        
        # Paso 5: Construir tabla completa
        tabla = []
        suma_xf = 0
        F_acum = 0
        
        for i in range(len(intervalos)):
            ini, fin = intervalos[i]
            marca = marcas_clase[i]
            f = frecuencias[i]
            Fr = f / N
            Fr_porcentaje = Fr * 100
            F_acum += f
            xf = marca * f
            suma_xf += xf
            
            tabla.append({
                'intervalo': f"[{ini},{fin})",
                'marca': marca,
                'f': f,
                'Fr': Fr,
                'Fr_porcentaje': Fr_porcentaje,
                'F_acum': F_acum,
                'xf': xf
            })
        
        # Paso 6: Calcular media usando marcas de clase
        media = suma_xf / N
        
        # Paso 7: Calcular desviaciones usando marcas de clase
        suma_f_desviaciones2 = 0
        suma_f_desviaciones3 = 0
        
        for fila in tabla:
            marca = fila['marca']
            f = fila['f']
            
            desviacion = marca - media
            desviacion2 = desviacion ** 2
            desviacion3 = desviacion ** 3
            f_desviacion2 = f * desviacion2
            f_desviacion3 = f * desviacion3
            
            fila['x_menos_media'] = desviacion
            fila['x_menos_media2'] = desviacion2
            fila['f_x_menos_media2'] = f_desviacion2
            fila['x_menos_media3'] = desviacion3
            fila['f_x_menos_media3'] = f_desviacion3
            
            suma_f_desviaciones2 += f_desviacion2
            suma_f_desviaciones3 += f_desviacion3
        
        # Paso 8: Calcular estadísticos finales
        varianza = suma_f_desviaciones2 / N
        desviacion_estandar = math.sqrt(varianza)
        denominador = N * (desviacion_estandar ** 3)
        asimetria = suma_f_desviaciones3 / denominador if denominador != 0 else 0
        
        interpretacion = self._interpretar_asimetria(asimetria)
        
        return {
            'tipo': 'agrupados',
            'tabla': tabla,
            'N': N,
            'media': media,
            'varianza': varianza,
            'desviacion_estandar': desviacion_estandar,
            'asimetria': asimetria,
            'interpretacion': interpretacion,
            'suma_xf': suma_xf,
            'suma_f_desviaciones2': suma_f_desviaciones2,
            'suma_f_desviaciones3': suma_f_desviaciones3,
            'minimo': minimo,
            'maximo': maximo,
            'rango': rango,
            'k': k,
            'k_aproximado': k_aproximado,
            'ancho': ancho
        }
    
    def _interpretar_asimetria(self, asimetria):
        """Interpreta el coeficiente de asimetría"""
        if asimetria > 0.5:
            return "Asimetría POSITIVA moderada (cola a la derecha)"
        elif asimetria > 0.1:
            return "Asimetría ligeramente positiva"
        elif asimetria < -0.5:
            return "Asimetría NEGATIVA moderada (cola a la izquierda)"
        elif asimetria < -0.1:
            return "Asimetría ligeramente negativa"
        else:
            return "Distribución prácticamente SIMÉTRICA"
    
    def mostrar_tabla(self):
        """Muestra la tabla de frecuencias en la consola"""
        if not self.resultado:
            print("Error: Primero debe calcular las estadísticas")
            return
        
        resultado = self.resultado
        tabla = resultado['tabla']
        
        print("\n" + "="*120)
        print("TABLA DE FRECUENCIAS")
        print("="*120)
        
        if resultado['tipo'] == 'no_agrupados':
            # Encabezados para datos no agrupados
            print(f"{'Valor (x)':<10} {'f':<6} {'Fr':<8} {'Fr %':<8} {'F.Acum':<8} {'x·f':<10} {'x-μ':<10} {'(x-μ)²':<10} {'f(x-μ)²':<12} {'(x-μ)³':<12} {'f(x-μ)³':<12}")
            print("-"*120)
            
            for fila in tabla:
                print(f"{fila['valor']:<10.0f} {fila['f']:<6} {fila['Fr']:<8.4f} {fila['Fr_porcentaje']:<8.2f} "
                      f"{fila['F_acum']:<8} {fila['xf']:<10.0f} {fila['x_menos_media']:<10.4f} "
                      f"{fila['x_menos_media2']:<10.4f} {fila['f_x_menos_media2']:<12.4f} "
                      f"{fila['x_menos_media3']:<12.4f} {fila['f_x_menos_media3']:<12.4f}")
            
            # Fila de totales
            print("-"*120)
            print(f"{'Totales':<10} {resultado['N']:<6} {'1.0000':<8} {'100.00':<8} {'-':<8} "
                  f"{resultado['suma_xf']:<10.0f} {'-':<10} {'-':<10} "
                  f"{resultado['suma_f_desviaciones2']:<12.4f} {'-':<12} {resultado['suma_f_desviaciones3']:<12.4f}")
        
        else:
            # Encabezados para datos agrupados
            print(f"{'Clases':<15} {'Marca(x)':<10} {'f':<6} {'Fr':<8} {'Fr %':<8} {'F.Acum':<8} {'x·f':<10} {'x-μ':<10} {'(x-μ)²':<10} {'f(x-μ)²':<12} {'(x-μ)³':<12} {'f(x-μ)³':<12}")
            print("-"*120)
            
            for fila in tabla:
                print(f"{fila['intervalo']:<15} {fila['marca']:<10.1f} {fila['f']:<6} {fila['Fr']:<8.4f} {fila['Fr_porcentaje']:<8.2f} "
                      f"{fila['F_acum']:<8} {fila['xf']:<10.1f} {fila['x_menos_media']:<10.4f} "
                      f"{fila['x_menos_media2']:<10.4f} {fila['f_x_menos_media2']:<12.4f} "
                      f"{fila['x_menos_media3']:<12.4f} {fila['f_x_menos_media3']:<12.4f}")
            
            # Fila de totales
            print("-"*120)
            print(f"{'Totales':<15} {'-':<10} {resultado['N']:<6} {'1.0000':<8} {'100.00':<8} {'-':<8} "
                  f"{resultado['suma_xf']:<10.1f} {'-':<10} {'-':<10} "
                  f"{resultado['suma_f_desviaciones2']:<12.4f} {'-':<12} {resultado['suma_f_desviaciones3']:<12.4f}")
        
        print("="*120)
    
    def mostrar_calculos(self):
        """Muestra los cálculos estadísticos"""
        if not self.resultado:
            print("Error: Primero debe calcular las estadísticas")
            return
        
        r = self.resultado
        
        print("\n" + "="*70)
        print("CÁLCULOS ESTADÍSTICOS")
        print("="*70)
        
        print(f"Media (μ) = Σ(x·f)/N = {r['suma_xf']:.4f}/{r['N']} = {r['media']:.4f}")
        print(f"Varianza (σ²) = Σf(x-μ)²/N = {r['suma_f_desviaciones2']:.4f}/{r['N']} = {r['varianza']:.4f}")
        print(f"Desviación Estándar (σ) = √σ² = √{r['varianza']:.4f} = {r['desviacion_estandar']:.4f}")
        print(f"Asimetría (g₁) = Σf(x-μ)³/(N·σ³) = {r['suma_f_desviaciones3']:.4f}/({r['N']}×{r['desviacion_estandar']:.4f}³) = {r['asimetria']:.4f}")
        print(f"Interpretación: {r['interpretacion']}")
        
        if r['tipo'] == 'agrupados':
            print(f"\n--- Información de Agrupación ---")
            print(f"Mínimo: {r['minimo']}")
            print(f"Máximo: {r['maximo']}")
            print(f"Rango: {r['rango']}")
            print(f"Número de clases (k): {r['k']:.4f} ≈ {r['k_aproximado']}")
            print(f"Ancho de clase: {r['ancho']}")
        
        print("="*70)
