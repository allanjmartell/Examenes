#Importacion para manipulacion de PDF
import PyPDF4
from collections import Counter
#Importacion para lectura de CSV
import pandas as pd

import fitz  # PyMuPDF
import csv

#Apertura y busquedas de carpetas
import os
import tkinter as tk
from tkinter import filedialog

def is_page_blank(page):
    """Determina si una página está en blanco."""
    # Obtén el texto de la página
    text = page.get_text().strip()
    if text:
        return False
    
    # Si no hay texto, revisa el contenido gráfico
    if page.get_images(full=True):
        return False

    return True

def detect_blank_pages(pdf_path):
    """Detecta páginas en blanco en un PDF y devuelve una lista de números de página que están en blanco."""
    doc = fitz.open(pdf_path)
    blank_pages = []
    
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        if is_page_blank(page):
            blank_pages.append(page_num + 1)  # +1 porque las páginas se numeran desde 1 en lugar de 0

    return blank_pages

# Eliminar páginas de portada
def eliminar_paginas_con_texto(input_pdf, texto, portada, respuestas, Matricula, numeroexamenes, Asignatura, Grupo, output_folder):
    with open(input_pdf, 'rb') as archivo_entrada:                                              #Abrir PDF de entrada
            lector_pdf = PyPDF4.PdfFileReader(archivo_entrada)                                      #Se asigna el lector de PDF original a una variable
            iteracion = 1                                                                           #Se inicializa la variable iteracion (sirve para el conteo de páginas)
            contadorexamenes = 0                                                                    #se inicializa la variable contadorexamenes (sirve para contar examenes entre caratulas)
            lista_sin_duplicados = []
            anterior = ""
            grupoanterior = ""
            cajas = []
            sumaexamenes = 0
            cuentacajas = 0
            cajaxexamen = []
            for num_pagina in range(len(lector_pdf.pages)):                                         #Se inicializa el bucle para la lectura del PDF original
                pagina = lector_pdf.pages[num_pagina]                                               #Se asigna la página en curso a una variable
                texto_pagina = pagina.extractText()                                                 #Se extrae el texto de la página en curso

                if texto in texto_pagina:                                                           #Condición si el texto "Materia:" se encuentra en la página
                    if (sumaexamenes + contadorexamenes) > 390:
                        cuentacajas += 1
                        cajas.append(cuentacajas) 
                        cajaxexamen.append(sumaexamenes)
                        sumaexamenes = 0     
                    sumaexamenes += contadorexamenes
                    numeroexamenes.append(contadorexamenes)                                         #Adicionar la cantidad de contador de examenes a una lista llamada "numeroexamenes"
                    contadorexamenes = 0                                                            #Reiniciar el contador

                if texto not in texto_pagina:                                                       #Condición si el texto "Materia:" no se encuentra en la página
                    if portada in texto_pagina :                                                    #Condición anidada si el texto "INSTRUCCIONES GENERALES:" se encuentra en la página actual
                        contadorexamenes += 1                                                       #Incrementa contadorexamenes
            
            sumaexamenes += contadorexamenes
            cuentacajas += 1
            cajas.append(cuentacajas)
            cajaxexamen.append(sumaexamenes)
            numeroexamenes.append(contadorexamenes)                                                 #Al terminar el ciclo, añadir el último dato de contadorexamenes
            numeroexamenes.pop(0) 
                                                                            #Eliminar el primer dato de contadorexamenes
            cantidadexamenes = -1                                                                   #Inicializar la cantidad de examenes en -1, ya que servira como asignación de datos a una lista
            consecutivo = 0                                                                         #Inicializar la variable consecutivo el cual asigna la matrícula para el código de barras
            contador = 0
            duplicados = []
            listagrupo = []
            for i in range(len(Asignatura)):
                if anterior != Asignatura[i] or grupoanterior != Grupo[i]:
                    lista_sin_duplicados.append(Asignatura[i])
                    listagrupo.append(Grupo[i])
                    duplicados.append(contador)
                    anterior = Asignatura[i]
                    grupoanterior = Grupo[i]
                    contador = 0
                contador += 1
            duplicados.append(contador)
            listagrupo.append(Grupo[i])
            duplicados.pop(0)
            listagrupo.pop(-1)
            
            
            print("\nNumero de examenes:\n",str(numeroexamenes))
            print("\nNumero de examenes por caja:\n",str(cajaxexamen))
            print("\nNumero de cajas:\n",str(cajas))
            
            print("\nAsignaturas:\n"+str(lista_sin_duplicados))  
            print("\nGrupo:\n",str(listagrupo))

            for num_pagina in range(len(lector_pdf.pages)):                                         #Se inicializa el bucle para la lectura del PDF de entrada
                pagina = lector_pdf.pages[num_pagina]                                               #Se asigna la página en curso a una variable
                texto_pagina = pagina.extractText()                                                 #Se extrae el texto de la página en curso 
                
                if texto in texto_pagina:                                                           #Condición si se encuentra el texto "Materia:"
                    cantidadexamenes += 1                                                           #Incrementar la cantidad de examenes

                    print("\n"+str(lista_sin_duplicados[cantidadexamenes])+ " " + str(listagrupo[cantidadexamenes]))
                    print("Total del Excel:" + str(duplicados[cantidadexamenes]))
                    print("Total del PDF:" + str(numeroexamenes[cantidadexamenes]) )

                    if str(duplicados[cantidadexamenes]) == str(numeroexamenes[cantidadexamenes]):
                        print("Correcto")
                    else:
                        print("Incorrecto")
                    
                    contadorexamenes = 0                                                             #Reiniciar el contador de examenes entre carátulas

                if texto not in texto_pagina:
                    #Condicion para portada de examenes
                    if portada in texto_pagina :
                            contadorexamenes += 1
                            iteracion = 1
                            consecutivo += 1                                   
                    iteracion += 1                                                                      #incrementa la iteracion para el número de páginas por examen  

def find_pages_with_text(pdf_path, target_text):
    doc = fitz.open(pdf_path)
    pages = []

    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        text = page.get_text()
        if target_text in text:
            pages.append(page_num + 1)  # Se suma 1 para convertir el índice base 0 a número de página base 1

    doc.close()
    return pages

def generate_page_difference_csv(pdf_path, text1, text2, text3, output_csv):
    examen_final_pages = find_pages_with_text(pdf_path, text1)
    hoja_respuestas_pages = find_pages_with_text(pdf_path, text2)
    diferencia = []
    max_len = max(len(examen_final_pages), len(hoja_respuestas_pages))

    for i in range(max_len):
        examen_final_page = examen_final_pages[i] if i < len(examen_final_pages) else ""
        hoja_respuestas_page = hoja_respuestas_pages[i] if i < len(hoja_respuestas_pages) else ""
    
        difference = hoja_respuestas_page - examen_final_page if examen_final_page and hoja_respuestas_page else ""
        diferencia.append(difference)
    print("\nNúmero de páginas en el examen: " + str(list(set(diferencia))))

def genera_nueva_BD(input_pdf,output_csv,texto_portada, Matricula, Hora, Fecha, Grupo, Plantel, Asignatura, Profesor, Alumno, Nivel, Modalidad):
    doc = fitz.open(input_pdf)
    pagesmatricula = []

    for page_num in range(len(doc)):

        page = doc.load_page(page_num)
        text = page.get_text()
        if texto_portada in text:
            texto = text.splitlines()
            for item in texto:
                if len(item)==11 and "-" in item:
                    pagesmatricula.append(item)  # Se suma 1 para convertir el índice base 0 a número de página base 1
    print("\nTotal de examenes: "+str(len(pagesmatricula)))               
    doc.close()

    with open(output_csv+"/BDFinal.csv", 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["Plantel", "Fecha", "Hora","Grupo", "Materia", "Matricula"])
        for i in range(len(Matricula)):
            if Matricula[i] in pagesmatricula:
                writer.writerow([Plantel[i], Fecha[i], Hora[i], Grupo[i], Asignatura[i], Matricula[i]])
    
    with open(output_csv+"/DadosdeBaja.csv", 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["Plantel", "Nivel", "Modalidad", "Fecha", "Hora","Grupo", "Materia", "Profesor", "Matricula", "Alumno"])
        for i in range(len(Matricula)):
            if Matricula[i] not in pagesmatricula:
                writer.writerow([Plantel[i], Nivel[i], Modalidad[i], Fecha[i], Hora[i], Grupo[i], Asignatura[i], Profesor[i], Matricula[i], Alumno[i]])


def seleccionar_carpeta():                                          #Definir funcion de seleccion de carpeta
    root = tk.Tk()                                                  #Define la raiz del programa
    root.withdraw()                     
    carpeta = filedialog.askdirectory()                             #define la carpeta como ventana de dialogo
    return carpeta

def main():
    # Leer el archivo CSV con una codificación específica
    csv_file = filedialog.askopenfilename(title="Selecciona el archivo CSV", filetypes=[("CSV files", "*.csv")])
    #csv_file = 'Examenes.csv'
    try:
        df = pd.read_csv(csv_file, encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv(csv_file, encoding='latin1')

    # Obtener los datos de las columnas en lista
    Matricula = df['Matricula'].tolist()
    Asignatura = df['Materia'].tolist()
    Grupo = df['Grupo'].tolist()
    hora = df['Hora'].tolist()
    fecha = df['Fecha'].tolist()
    Plantel = df['Plantel'].tolist()
    Profesor = df['Profesor'].tolist()
    Alumno = df['Alumno'].tolist()
    Nivel = df['Nivel'].tolist()
    Modalidad = df['Modalidad'].tolist()
    #Inicializar variables
    numeroexamenes = []
    texto_para_eliminar = "Materia:"
    texto_a_buscar1 = "INSTRUCCIONES GENERALES"
    texto_a_buscar2 = "El examen es un documento propiedad de UNIMEX"

    #Apertura de ventana de dialogo para la seleccion del archivo original para procesar y la seleccion de la carpeta de salida para el proceso
    input_pdf = filedialog.askopenfilename(title="Selecciona el archivo PDF", filetypes=[("PDF files", "*.pdf")])
    output_folder = seleccionar_carpeta()
    
    if input_pdf:
        blank_pages = detect_blank_pages(input_pdf)
        print(f"Páginas en blanco: {blank_pages}")
        eliminar_paginas_con_texto(input_pdf, texto_para_eliminar, texto_a_buscar1, texto_a_buscar2, Matricula, numeroexamenes, Asignatura, Grupo, output_folder)
        generate_page_difference_csv(input_pdf, texto_a_buscar1, texto_a_buscar2, texto_para_eliminar, output_folder)
        genera_nueva_BD(input_pdf,output_folder,texto_a_buscar1, Matricula, hora, fecha, Grupo, Plantel, Asignatura, Profesor, Alumno, Nivel, Modalidad)
    else:
        print("Operación cancelada")

if __name__ == "__main__":
    main()
