import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import ttkbootstrap as ttkb
import Verificacion as programa1
import Proceso as programa2

def run_programa1():
    programa1.main()
    messagebox.showinfo("Info", "Programa 1 ejecutado")

def run_programa2():
    programa2.main()
    messagebox.showinfo("Info", "Programa 2 ejecutado")

root = ttkb.Window(themename="darkly")  # Puedes cambiar "darkly" por otros temas disponibles en ttkbootstrap
root.title("Proceso UNIMEX")

frame = ttk.Frame(root, padding=20)
frame.pack(pady=20, padx=20)

button1 = ttkb.Button(frame, text="Verificacion", command=run_programa1, bootstyle="primary")
button1.pack(side=tk.LEFT, padx=10)

button2 = ttkb.Button(frame, text="Generacion", command=run_programa2, bootstyle="success")
button2.pack(side=tk.LEFT, padx=10)

root.mainloop()
