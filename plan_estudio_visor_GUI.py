# ====================================================================
# ARCHIVO ÚNICO: plan_estudio_visor_GUI_V5.py (VERSIÓN 5: SCROLL GLOBAL Y FULLSCREEN)
# CAMBIOS: Reimplementación de Scrollbar en la ventana principal y bind para Fullscreen.
# ====================================================================

import tkinter as tk
from tkinter import messagebox
from tkinter import font as tkfont
from tkinter import scrolledtext
from tkinter import ttk
from collections import defaultdict
from datetime import date, datetime, timedelta

# --- Intentar importar tkcalendar para un selector de fecha más amigable ---
try:
    from tkcalendar import DateEntry
    USE_TKCALENDAR = True
except ImportError:
    USE_TKCALENDAR = False
    print("Advertencia: La librería tkcalendar no está instalada. Usando entrada de texto simple.")

# --- A. DATOS REALES DE LA MALLA CURRICULAR (CIENCIA DE DATOS) ---

CARGA_MATERIAS = {
    'CÁLCULO I': {'CR': 5, 'HT_HP': 6, 'SEM': 1}, 
    'MATEMÁTICAS FUNDAMENTALES': {'CR': 4, 'HT_HP': 4, 'SEM': 1},
    'ALGORITMIA Y PROGRAMACIÓN I': {'CR': 4, 'HT_HP': 4, 'SEM': 1},
    'CÁLCULO II': {'CR': 4, 'HT_HP': 4, 'SEM': 2},
    'ÁLGEBRA LINEAL': {'CR': 3, 'HT_HP': 3, 'SEM': 2},
    'TEORÍA DE LA PROBABILIDAD': {'CR': 4, 'HT_HP': 4, 'SEM': 2},
    'CÁLCULO 3': {'CR': 4, 'HT_HP': 4, 'SEM': 3},
    'ECUAC. DIFERENCIALES ORDINARIAS': {'CR': 3, 'HT_HP': 3, 'SEM': 3},
    'ESTRUCTURAS DISCRETAS': {'CR': 3, 'HT_HP': 4, 'SEM': 3},
    'ESTRUCTURA DE DATOS 1': {'CR': 3, 'HT_HP': 4, 'SEM': 3},
    'ANÁLISIS MATEMÁTICO I': {'CR': 4, 'HT_HP': 4, 'SEM': 4},
    'ALGEBRA LINEAL II': {'CR': 4, 'HT_HP': 4, 'SEM': 4},
    'ALGORITMOS Y COMPLEJIDAD': {'CR': 3, 'HT_HP': 4, 'SEM': 4},
    'ESTRUCTURA DE DATOS II': {'CR': 3, 'HT_HP': 4, 'SEM': 4},
    'OPTIMIZACIÓN MATEMÁTICA': {'CR': 4, 'HT_HP': 4, 'SEM': 5},
    'ESTADÍSTICA MATEMÁTICA': {'CR': 4, 'HT_HP': 4, 'SEM': 5},
    'MINERÍA DE DATOS': {'CR': 3, 'HT_HP': 3, 'SEM': 5},
    'ANÁLISIS NUMÉRICO': {'CR': 4, 'HT_HP': 4, 'SEM': 6},
    'MACHINE LEARNING': {'CR': 4, 'HT_HP': 4, 'SEM': 6},
    'INVESTIGACIÓN DE OPERACIONES': {'CR': 3, 'HT_HP': 3, 'SEM': 6},
    'MODELOS ESTOCÁSTICOS': {'CR': 3, 'HT_HP': 3, 'SEM': 7},
    'VISUALIZACIÓN DE DATOS Y TOMA DE DECISIONES': {'CR': 3, 'HT_HP': 3, 'SEM': 7},
    'ÉTICA EN CIENCIA DE DATOS': {'CR': 3, 'HT_HP': 3, 'SEM': 7},
    'PROYECTO DE GRADO': {'CR': 6, 'HT_HP': 3, 'SEM': 8}, 
    'SEMINARIO INVESTIGATIVO': {'CR': 3, 'HT_HP': 3, 'SEM': 8},
    'ELECTIVA PROFESIONAL': {'CR': 3, 'HT_HP': 3, 'SEM': 8},
}

# --- B. LÓGICA DE CÁLCULO DE PRIORIDAD Y PLAN (Mismo código de cálculo) ---

def calcular_plan_estudio(materias_con_fecha, fecha_actual_str):
    """Calcula la prioridad de estudio y la distribución de horas por día."""
    try:
        fecha_actual = datetime.strptime(fecha_actual_str, '%Y-%m-%d').date()
    except ValueError:
        return None, "Error: Formato de fecha actual no válido (Debe ser YYYY-MM-DD)."

    plan_detallado = []
    
    # 1. Calcular Score de Prioridad por materia (SPS)
    for materia, fecha_examen_str in materias_con_fecha.items():
        try:
            fecha_examen = datetime.strptime(fecha_examen_str, '%Y-%m-%d').date()
        except ValueError:
            continue 

        carga = CARGA_MATERIAS.get(materia, {'CR': 3, 'HT_HP': 3, 'SEM': 99})
        dias_restantes = (fecha_examen - fecha_actual).days
        
        if dias_restantes < 0:
            dias_restantes = 0 
        
        divisor = dias_restantes + 1
        prioridad_score = (carga['CR'] * carga['HT_HP']) / divisor
        
        plan_detallado.append({
            'Materia': materia,
            'Fecha_Examen': fecha_examen_str,
            'Días_Restantes': dias_restantes,
            'Prioridad_Score': prioridad_score,
            'Créditos': carga['CR']
        })

    plan_detallado = [item for item in plan_detallado if item['Días_Restantes'] >= 0]
    plan_detallado.sort(key=lambda x: x['Prioridad_Score'], reverse=True)
    
    total_prioridad_activa = sum(item['Prioridad_Score'] for item in plan_detallado)
    
    # 2. Generar Plan Diario (7 días a partir de hoy)
    plan_semanal = defaultdict(list)
    DIAS_A_PLANIFICAR = 7
    HORAS_ESTUDIO_DISPONIBLES = 6 
    
    for i in range(DIAS_A_PLANIFICAR):
        dia_plan = fecha_actual + timedelta(days=i)
        dia_plan_str = dia_plan.strftime('%Y-%m-%d')
        
        horas_restantes_del_dia = HORAS_ESTUDIO_DISPONIBLES
        plan_del_dia = sorted(plan_detallado, key=lambda x: x['Prioridad_Score'], reverse=True)

        for item in plan_del_dia:
            if item['Días_Restantes'] < i: 
                continue 
            
            proporcion_score = item['Prioridad_Score'] / total_prioridad_activa if total_prioridad_activa > 0 else 0
            
            horas_sugeridas = proporcion_score * HORAS_ESTUDIO_DISPONIBLES
            horas_sugeridas = min(horas_sugeridas, horas_restantes_del_dia * 0.5, 3.0) 
            horas_sugeridas = round(horas_sugeridas * 2) / 2
            
            if horas_sugeridas >= 0.5:
                dias_examen_desde_plan = (datetime.strptime(item['Fecha_Examen'], '%Y-%m-%d').date() - dia_plan).days
                
                plan_semanal[dia_plan_str].append({
                    'Materia': item['Materia'],
                    'Horas_Estudio': horas_sugeridas,
                    'Días_Examen': dias_examen_desde_plan
                })
                horas_restantes_del_dia -= horas_sugeridas
                
            if horas_restantes_del_dia < 0.5:
                break 
                
    # 3. Diagnóstico de Conflictos de Fecha
    examenes_por_dia = defaultdict(list)
    for materia, fecha_examen_str in materias_con_fecha.items():
         examenes_por_dia[fecha_examen_str].append(materia)
         
    return plan_semanal, examenes_por_dia

# --- C. CLASE DE LA APLICACIÓN (GUI) ---

class PlanificadorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🗓️ Planificador Inteligente de Estudio")
        self.geometry("1200x850") # Tamaño inicial
        self.is_fullscreen = False # Bandera de estado de pantalla completa
        
        # Paleta de Colores
        self.COLOR_PRIMARIO = "#1A237E"
        self.COLOR_FONDO_CLARO = "#FFFFFF"   
        self.COLOR_FONDO_SECCION = "#F9F9F9" 
        self.COLOR_TEXTO_SOBRIO = "#333333"  
        self.COLOR_BORDE_SUAVE = "#E0E0E0"   

        # Fuentes
        self.mono_font = tkfont.Font(family="Courier New", size=10) 
        self.title_font = tkfont.Font(family="Helvetica Neue", size=24, weight="bold")
        self.header_font = tkfont.Font(family="Arial", size=14, weight="bold")
        self.label_font = tkfont.Font(family="Arial", size=11)
        
        self.materias_a_mostrar = sorted(CARGA_MATERIAS.keys())
        self.selected_entries = {}
        
        self.create_widgets()
        self.bind("<F11>", self.toggle_fullscreen)
        self.bind("<Escape>", self.exit_fullscreen)

    def toggle_fullscreen(self, event=None):
        """Alterna entre modo normal y pantalla completa."""
        self.is_fullscreen = not self.is_fullscreen
        self.attributes("-fullscreen", self.is_fullscreen)
        # Ocultar o mostrar las barras de desplazamiento del sistema (si aplica)
        self.show_global_scroll(not self.is_fullscreen)
        return "break"

    def exit_fullscreen(self, event=None):
        """Sale del modo pantalla completa."""
        if self.is_fullscreen:
            self.is_fullscreen = False
            self.attributes("-fullscreen", False)
            self.show_global_scroll(True) # Asegurar que el scroll reaparezca al salir
        return "break"

    def show_global_scroll(self, show):
        """Controla la visibilidad del scrollbar global (experimental, a veces solo se oculta la barra)."""
        if show:
            self.vscrollbar.pack(side="right", fill="y")
        else:
            self.vscrollbar.pack_forget()

    def create_widgets(self):
        # ----------------------------------------------------
        # SCROLL GLOBAL ENVOLVIENDO TODA LA APLICACIÓN
        # ----------------------------------------------------
        self.canvas = tk.Canvas(self, bg=self.COLOR_FONDO_CLARO, highlightthickness=0)
        self.vscrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.vscrollbar.pack(side="right", fill="y")
        self.canvas.configure(yscrollcommand=self.vscrollbar.set)
        
        # Frame dentro del Canvas que contiene todo el contenido de la aplicación
        self.scrollable_frame = tk.Frame(self.canvas, bg=self.COLOR_FONDO_CLARO, padx=25, pady=15)
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw", width=1175) # Ancho fijo para el contenido
        self.scrollable_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        
        main_frame = self.scrollable_frame # Usamos scrollable_frame como contenedor principal

        # --- ENCABEZADO ---
        tk.Label(main_frame, text="Planificador Inteligente de Estudio", 
                 font=self.title_font, bg=self.COLOR_FONDO_CLARO, fg=self.COLOR_PRIMARIO).pack(anchor=tk.W, pady=(0, 5))
        tk.Label(main_frame, text="Presione F11 para entrar/salir de pantalla completa.", 
                 font=('Arial', 10), bg=self.COLOR_FONDO_CLARO, fg='#666666').pack(anchor=tk.W, pady=(0, 10))

        # --- SECCIÓN DE ENTRADA (TOP) ---
        input_frame = tk.Frame(main_frame, bg=self.COLOR_FONDO_CLARO)
        input_frame.pack(fill=tk.X, pady=(0, 15))

        # 1. Marco de Controles y Fecha Actual
        controls_frame = tk.Frame(input_frame, bg=self.COLOR_FONDO_SECCION, padx=20, pady=10, bd=1, relief=tk.FLAT, highlightbackground=self.COLOR_BORDE_SUAVE, highlightcolor=self.COLOR_BORDE_SUAVE, highlightthickness=1)
        controls_frame.pack(side=tk.LEFT, padx=(0, 15), anchor=tk.N)
        
        tk.Label(controls_frame, text="1. Fecha de Hoy:", font=self.label_font, bg=self.COLOR_FONDO_SECCION, fg=self.COLOR_TEXTO_SOBRIO).grid(row=0, column=0, sticky="w", padx=(0, 10), pady=5)
        
        if USE_TKCALENDAR:
            self.fecha_actual_entry = DateEntry(controls_frame, width=12, background=self.COLOR_PRIMARIO, foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd', font=self.label_font)
        else:
            self.fecha_actual_entry = tk.Entry(controls_frame, width=15, font=self.label_font)
            self.fecha_actual_entry.insert(0, date.today().strftime('%Y-%m-%d'))

        self.fecha_actual_entry.grid(row=0, column=1, sticky="w", padx=(0, 10), pady=5)
        
        ttk.Button(controls_frame, text="🚀 GENERAR PLAN", command=self.mostrar_resultados, 
                   style='Modern.TButton').grid(row=1, column=0, columnspan=2, sticky=tk.EW, pady=10)

        # 2. Selección de Materias y Fechas (Frame con scroll dentro del marco de la GUI)
        tk.Label(input_frame, text="2. Asignaturas Cursadas y Fechas Conocidas (YYYY-MM-DD)", 
                 font=self.header_font, bg=self.COLOR_FONDO_CLARO, fg=self.COLOR_PRIMARIO).pack(anchor=tk.W, pady=(0, 5))
                 
        selection_canvas = tk.Canvas(input_frame, bg=self.COLOR_FONDO_SECCION, width=800, height=300, bd=1, relief=tk.FLAT, highlightbackground=self.COLOR_BORDE_SUAVE, highlightcolor=self.COLOR_BORDE_SUAVE, highlightthickness=1)
        selection_canvas.pack(side=tk.LEFT, fill=tk.Y, expand=False)
        
        vscrollbar_select = ttk.Scrollbar(input_frame, orient="vertical", command=selection_canvas.yview)
        vscrollbar_select.pack(side=tk.LEFT, fill=tk.Y)
        selection_canvas.configure(yscrollcommand=vscrollbar_select.set)

        self.selection_frame = tk.Frame(selection_canvas, bg=self.COLOR_FONDO_SECCION, padx=15, pady=10)
        selection_canvas.create_window((0, 0), window=self.selection_frame, anchor="nw")
        self.selection_frame.bind("<Configure>", lambda e: selection_canvas.configure(scrollregion=selection_canvas.bbox("all")))
        
        # Cabeceras (Dentro del selection_frame)
        tk.Label(self.selection_frame, text="Materia", width=35, anchor=tk.W, font=('Arial', 10, 'bold'), bg=self.COLOR_FONDO_SECCION, fg=self.COLOR_PRIMARIO).grid(row=0, column=0, sticky="w", padx=5, pady=5)
        tk.Label(self.selection_frame, text="Semestre", font=('Arial', 10, 'bold'), bg=self.COLOR_FONDO_SECCION, fg=self.COLOR_PRIMARIO).grid(row=0, column=1, padx=5, pady=5)
        tk.Label(self.selection_frame, text="Créditos", font=('Arial', 10, 'bold'), bg=self.COLOR_FONDO_SECCION, fg=self.COLOR_PRIMARIO).grid(row=0, column=2, padx=5, pady=5)
        tk.Label(self.selection_frame, text="Fecha Examen", font=('Arial', 10, 'bold'), bg=self.COLOR_FONDO_SECCION, fg=self.COLOR_PRIMARIO).grid(row=0, column=3, padx=15, pady=5)
        
        # Checkboxes y Entradas de Fecha
        for i, materia in enumerate(self.materias_a_mostrar):
            row = i + 1
            data = CARGA_MATERIAS[materia]
            
            chk = tk.Checkbutton(self.selection_frame, text=materia, font=self.label_font, bg=self.COLOR_FONDO_SECCION, fg=self.COLOR_TEXTO_SOBRIO, bd=0, relief=tk.FLAT, activebackground=self.COLOR_FONDO_SECCION, selectcolor=self.COLOR_FONDO_CLARO)
            chk.grid(row=row, column=0, sticky="w", padx=5, pady=2)
            
            tk.Label(self.selection_frame, text=data['SEM'], font=self.label_font, bg=self.COLOR_FONDO_SECCION, fg='#666666').grid(row=row, column=1, padx=5, pady=2)
            tk.Label(self.selection_frame, text=data['CR'], font=self.label_font, bg=self.COLOR_FONDO_SECCION, fg='#666666').grid(row=row, column=2, padx=5, pady=2)
            
            if USE_TKCALENDAR:
                date_entry = DateEntry(self.selection_frame, width=12, background=self.COLOR_PRIMARIO, foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd', font=self.label_font)
            else:
                date_entry = tk.Entry(self.selection_frame, width=15, font=self.label_font)
                date_entry.insert(0, "")
                
            date_entry.grid(row=row, column=3, sticky="w", padx=15, pady=2)
            
            var = tk.IntVar()
            chk.config(variable=var)
            self.selected_entries[materia] = {'var': var, 'date_entry': date_entry}
            
        # --- SECCIÓN DE RESULTADOS (BOTTOM) ---
        tk.Label(main_frame, text="3. Resultados y Planificación de Estudio", 
                 font=self.header_font, bg=self.COLOR_FONDO_CLARO, fg=self.COLOR_PRIMARIO).pack(anchor=tk.W, pady=(15, 5))
                 
        self.notebook = ttk.Notebook(main_frame, height=450) # Aumentamos la altura de las pestañas
        self.notebook.pack(fill=tk.X, expand=False)

        # Pestaña 1: Diagnóstico de Conflictos
        self.conflict_frame = tk.Frame(self.notebook, bg=self.COLOR_FONDO_CLARO)
        self.notebook.add(self.conflict_frame, text="🔥 Diagnóstico de Conflictos")
        self.conflict_text = scrolledtext.ScrolledText(self.conflict_frame, wrap=tk.NONE, font=self.mono_font, padx=15, pady=15, height=20, bg=self.COLOR_FONDO_CLARO, fg=self.COLOR_TEXTO_SOBRIO, bd=0, relief=tk.FLAT)
        self.conflict_text.pack(fill=tk.BOTH, expand=True)

        # Pestaña 2: Plan de Estudio Semanal
        self.plan_frame = tk.Frame(self.notebook, bg=self.COLOR_FONDO_CLARO)
        self.notebook.add(self.plan_frame, text="🗓️ Plan de Estudio (7 Días)")
        self.plan_text = scrolledtext.ScrolledText(self.plan_frame, wrap=tk.NONE, font=self.mono_font, padx=15, pady=15, height=20, bg=self.COLOR_FONDO_CLARO, fg=self.COLOR_TEXTO_SOBRIO, bd=0, relief=tk.FLAT)
        self.plan_text.pack(fill=tk.BOTH, expand=True)

    # ... [Las funciones obtener_datos y mostrar_resultados son las mismas, solo se pega aquí para completar el código] ...
    def obtener_datos(self):
        """Captura las materias seleccionadas y sus fechas."""
        if USE_TKCALENDAR:
            try:
                fecha_actual_str = self.fecha_actual_entry.get_date().strftime('%Y-%m-%d')
            except Exception:
                messagebox.showerror("Error de Fecha", "Asegúrese de seleccionar una fecha actual válida.")
                return None, None
        else:
            fecha_actual_str = self.fecha_actual_entry.get().strip()

        materias_con_fecha = {}
        
        for materia, data in self.selected_entries.items():
            if data['var'].get() == 1:
                if USE_TKCALENDAR:
                    try:
                        fecha_obj = data['date_entry'].get_date()
                        fecha_str = fecha_obj.strftime('%Y-%m-%d')
                    except Exception:
                        fecha_str = None
                else:
                    fecha_str = data['date_entry'].get().strip()
                
                if fecha_str:
                    try:
                        datetime.strptime(fecha_str, '%Y-%m-%d')
                        materias_con_fecha[materia] = fecha_str
                    except ValueError:
                        messagebox.showerror("Error de Formato", f"La fecha para {materia} no tiene el formato correcto (YYYY-MM-DD).")
                        return None, None
        
        if not materias_con_fecha:
            messagebox.showerror("Error de Entrada", "Debe seleccionar al menos una materia con una fecha de examen válida.")
            return None, None
            
        return materias_con_fecha, fecha_actual_str

    def mostrar_resultados(self):
        materias_con_fecha, fecha_actual = self.obtener_datos()
        if not materias_con_fecha:
            return

        plan_semanal, examenes_por_dia = calcular_plan_estudio(materias_con_fecha, fecha_actual)

        if plan_semanal is None:
             messagebox.showerror("Error de Proceso", examenes_por_dia)
             return

        # --- Definir Tags de Color para Ambas Pestañas ---
        tags = {
            'title': ('Courier New', 11, 'bold', self.COLOR_PRIMARIO),
            'header': ('#606060',),
            'green': ('#4CAF50',), 
            'orange': ('#FF9800',), 
            'red': ('#E53935',),
            'dia_header': ('Courier New', 11, 'bold', self.COLOR_PRIMARIO, '#EFEFEF')
        }
        
        for text_widget in [self.conflict_text, self.plan_text]:
            text_widget.delete(1.0, tk.END)
            text_widget.tag_configure('title', font=tkfont.Font(family="Courier New", size=11, weight="bold"), foreground=tags['title'][3])
            text_widget.tag_configure('header', foreground=tags['header'][0]) 
            text_widget.tag_configure('green', foreground=tags['green'][0]) 
            text_widget.tag_configure('orange', foreground=tags['orange'][0]) 
            text_widget.tag_configure('red', foreground=tags['red'][0]) 
            text_widget.tag_configure('dia_header', font=tkfont.Font(family="Courier New", size=11, weight="bold"), background=tags['dia_header'][4], foreground=tags['dia_header'][3])


        # =========================================================
        # PESTAÑA 1: DIAGNÓSTICO DE CONFLICTOS
        # =========================================================
        
        self.conflict_text.insert(tk.END, f"═" * 120 + "\n")
        self.conflict_text.insert(tk.END, f"     🔥 DIAGNÓSTICO DE CONFLICTOS DE EXAMEN (Fechas Registradas) 🔥\n", 'title')
        self.conflict_text.insert(tk.END, f"═" * 120 + "\n")
        
        dias_con_conflicto = 0
        for fecha in sorted(examenes_por_dia.keys()):
            examenes = examenes_por_dia[fecha]
            if len(examenes) > 1:
                dias_con_conflicto += 1
                nombres = ', '.join(examenes)
                
                tag = 'red' if len(examenes) >= 3 else 'orange'
                msg = f"🔥 CRÍTICO: {len(examenes)} Exámenes" if len(examenes) >= 3 else f"🚨 ALERTA: {len(examenes)} Exámenes"
                self.conflict_text.insert(tk.END, f"FECHA EXAMEN: {fecha} | {msg} → {nombres}\n", tag)
            else:
                 self.conflict_text.insert(tk.END, f"FECHA EXAMEN: {fecha} | Sin Conflicto de Concentración (1 Examen) → {examenes[0]}\n", 'green')
                 
        self.conflict_text.insert(tk.END, "─" * 120 + "\n")
        if dias_con_conflicto > 0:
             self.conflict_text.insert(tk.END, f"⚠️ RESUMEN: Se detectaron {dias_con_conflicto} días con concentración de exámenes. Priorice el estudio de estas materias.\n", 'red')
        else:
             self.conflict_text.insert(tk.END, "✅ RESUMEN: No se detectaron concentraciones de exámenes. Buena distribución.\n", 'green')

        self.conflict_text.insert(tk.END, f"\n\n═" * 120 + "\n")

        # =========================================================
        # PESTAÑA 2: PLAN DE ESTUDIO SEMANAL
        # =========================================================
        
        self.plan_text.insert(tk.END, f"═" * 120 + "\n")
        self.plan_text.insert(tk.END, f"     🗓️ PLAN DE ESTUDIO PRIORIZADO (Próximos 7 Días, Inicia: {fecha_actual}) 🗓️\n", 'title')
        self.plan_text.insert(tk.END, f"═" * 120 + "\n")
        self.plan_text.insert(tk.END, "El plan distribuye 6 horas de estudio por día, priorizando cercanía de examen y carga académica.\n\n", 'header')

        
        dias_semana_map = {0: 'LUNES', 1: 'MARTES', 2: 'MIÉRCOLES', 3: 'JUEVES', 4: 'VIERNES', 5: 'SÁBADO', 6: 'DOMINGO'}
        
        for dia_plan_str in sorted(plan_semanal.keys()):
            tareas = plan_semanal[dia_plan_str]
            dia_plan = datetime.strptime(dia_plan_str, '%Y-%m-%d')
            nombre_dia = dias_semana_map[dia_plan.weekday()]
            
            total_horas_dia = sum(t['Horas_Estudio'] for t in tareas)
            
            self.plan_text.insert(tk.END, f"╔════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╗\n")
            self.plan_text.insert(tk.END, f"║ {nombre_dia}, {dia_plan_str} | HORAS TOTALES SUGERIDAS: {total_horas_dia:.1f} HORAS\n", 'dia_header')
            self.plan_text.insert(tk.END, f"╠════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╣\n")
            
            # Cabecera de la tabla de estudio diario
            self.plan_text.insert(tk.END, "{:<40} {:<10} {:<15} {:<60}\n".format(
                "MATERIA", "HORAS", "DÍAS AL EXAMEN", "RAZÓN DE LA PRIORIDAD"
            ))
            self.plan_text.insert(tk.END, "────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────\n")
            
            if not tareas:
                 self.plan_text.insert(tk.END, "{:<40} {:<10} {:<15} {:<60}\n".format(
                     "No hay estudio prioritario asignado.", "", "", "Puede usar el tiempo restante para ocio o adelantar lectura."
                 ), 'green')

            for tarea in tareas:
                dias_examen = tarea['Días_Examen']
                
                if dias_examen == 0:
                    tag = 'red'
                    razon = f"¡EXAMEN HOY! Concentración Máxima. (Prioridad: {tarea['Horas_Estudio']}h)"
                elif dias_examen <= 3:
                    tag = 'red'
                    razon = f"Extremadamente cerca. Requiere alta prioridad de repaso."
                elif dias_examen <= 7:
                    tag = 'orange'
                    razon = f"Urgencia media. Necesario mantener el ritmo."
                else:
                    tag = 'green'
                    razon = f"Estudio constante. Mantenimiento de temas complejos."

                linea = "{:<40} {:<10.1f} {:<15} {:<60}\n".format(
                    tarea['Materia'], 
                    tarea['Horas_Estudio'], 
                    dias_examen if dias_examen > 0 else "HOY", 
                    razon
                )
                self.plan_text.insert(tk.END, linea, tag)
            
            self.plan_text.insert(tk.END, "────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────\n")
            
        self.plan_text.insert(tk.END, "═" * 120 + "\n")


# --- PROGRAMA PRINCIPAL ---
if __name__ == "__main__":
    app = PlanificadorApp()
    app.mainloop()