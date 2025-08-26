#Importacion para manipulacion de PDF
import PyPDF4
import PyPDF2
import ipdb
from fpdf import FPDF
import fitz  # PyMuPDF

#Importacion para lectura de CSV
import pandas as pd

#Importacion para inserción en PDF
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import GOV_LEGAL
import io
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

#Importaciones para Códigos de Barras
import barcode
from barcode.writer import ImageWriter
from reportlab.lib.units import inch

#Apertura y busquedas de carpetas
import os
import sys
import tkinter as tk
from tkinter import filedialog

def resource_path(relative_path):
    """Obtiene la ruta del recurso desde el ejecutable."""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)
# Registro de Fonts Arial y ArialBold
arial_font_path = resource_path('Arial.ttf')
arial_bold_font_path = resource_path('ArialBD.ttf')

pdfmetrics.registerFont(TTFont('Arial', arial_font_path))
pdfmetrics.registerFont(TTFont('ArialBD', arial_bold_font_path))
####################################################################################################################################################################
#################################################   1er código   ###################################################################################################
####################################################################################################################################################################

# Función para generar el código de barras
def generar_codigo_barras(codigo, archivo_salida):
    EAN = barcode.get_barcode_class('code128')                                                  #Definir tipo de codbar
    writer = ImageWriter()                                                                      #Definir escritura de código de barras
    ean = EAN(codigo, writer)                                                                   #Escritura de caracteres en el código de barras
    fullname = ean.save(archivo_salida,{"module_width":.2, "module_height":10, "font_size": 6, "text_distance": 5, "quiet_zone": 3, "font-path":"Times-Roman.ttf"})   #Definición de parámetros para código de barras
    return fullname                                                                             #Retorna código de barras

# Eliminar páginas de portada
def eliminar_paginas_con_texto(input_pdf, output_folder, output_pdf, texto, portada, respuestas, Matricula, numeroexamenes, Plantel, fecha, hora, pagesize):
    with open(input_pdf, 'rb') as archivo_entrada:                                              #Abrir PDF de entrada
        lector_pdf = PyPDF4.PdfFileReader(archivo_entrada)                                      #Se asigna el lector de PDF original a una variable
        escritor_pdf = PyPDF4.PdfFileWriter()                                                   #Se asigna el escritor de PDF nuevo a una variable
        iteracion = 1                                                                           #Se inicializa la variable iteracion (sirve para el conteo de páginas)
        paginacion = 0                                                                          #Se inicializa la variable paginación (sirve para asignar el número de página)
        contadorexamenes = 0    
        cajas = []
        sumaexamenes = 0
        cuentacajas = 0
        cajaxexamen = []
        cuentapaquetes = 1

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

        print("\nNumero de examenes:\n",str(numeroexamenes))
        print("\nNumero de examenes por caja:\n",str(cajaxexamen))
        print("\nNumero de cajas:\n",str(cajas))

        cantidadexamenes = -1                                                                   #Inicializar la cantidad de examenes en -1, ya que servira como asignación de datos a una lista
        consecutivo = 0      
        sumaexamenes = 0                                                                   #Inicializar la variable consecutivo el cual asigna la matrícula para el código de barras
        cuentacajas = -1
        
        for num_pagina in range(len(lector_pdf.pages)):                                         #Se inicializa el bucle para la lectura del PDF de entrada
            pagina = lector_pdf.pages[num_pagina]                                               #Se asigna la página en curso a una variable
            texto_pagina = pagina.extractText()                                                 #Se extrae el texto de la página en curso
            hojarespuestas = False                                                              #Se inicializa la variable "hoja respuestas" como booleano     
            
            if texto in texto_pagina:                                                           #Condición si se encuentra el texto "Materia:"
                cantidadexamenes += 1                                                           #Incrementar la cantidad de examenes
                
                ####################################################################################################################################
                ####################### ETIQUETAS DE CAJA ##########################################################################################
                ####################################################################################################################################
                if (sumaexamenes + numeroexamenes[cantidadexamenes]) > 390:
                    #print(sumaexamenes + numeroexamenes[cantidadexamenes])
                    cuentacajas += 1
                    # Crear un lienzo con reportlab
                    packet = io.BytesIO()
                    can = canvas.Canvas(packet, pagesize)
                    can.setFont("ArialBD",36)                                                      
                    can.drawString(100, 800, "GRUPO FORMEX")                                           #Se dibuja la palabra Cantidad en negritas   
                    can.setFont("ArialBD",24)                                                      
                    can.drawString(85, 700, "Plantel: ")                                           #Se dibuja la palabra Cantidad en negritas                    
                    can.setFont("Arial",24)                                                                 
                    can.drawString(350, 700, str(Plantel[consecutivo-1])) 
                    can.setFont("ArialBD",24)                                                      
                    can.drawString(85, 650, "Cajas: ")                                           #Se dibuja la palabra Cantidad en negritas
                    can.setFont("Arial",24)                                                                 
                    can.drawString(350, 650, str(cajas[cuentacajas]) + " de " + str(len(cajas)))                    
                    can.setFont("ArialBD",24)                                                      
                    can.drawString(85, 600, "No. de paquetes: ")                                           #Se dibuja la palabra Cantidad en negritas
                    can.setFont("Arial",24)                                                                 
                    can.drawString(350, 600, str(cuentapaquetes-1)) 
                    can.setFont("ArialBD",24)
                    can.drawString(85, 550, "Examen Inicial: ")
                    can.setFont("Arial",24)  
                    can.drawString(350, 550, f"{consecutivo - cajaxexamen[cuentacajas] + 1 :05d}")   #Se dibuja la cantidad de examenes
                    #can.drawString(350, 550, f"{2 :05d}")   #Se dibuja la cantidad de examenes
                    can.setFont("ArialBD",24)
                    can.drawString(85, 500, "Examen Final: ")
                    can.setFont("Arial",24)  
                    can.drawString(350, 500, f"{consecutivo:05d}")   #Se dibuja la cantidad de examenes
                    can.setFont("ArialBD",24)
                    can.drawString(85, 400, "Fecha y Horario")
                    can.drawString(85, 350, "   de examen: ")
                    can.setFont("Arial",24)  
                    can.drawString(350, 400, str(hora[consecutivo-1]) + " hrs") 
                    can.drawString(350, 350, str(fecha[consecutivo-1]))   #Se dibuja la cantidad de examenes
                    can.save()
                    
                    # Mover el contenido del lienzo a la primera página del PDF
                    packet.seek(0)
                    new_pdf = PyPDF4.PdfFileReader(packet)
                    #pagina.mergePage(new_pdf.pages[0])                                              #Combinar el lienzo con la página PDF actual

                    #Agregado de páginas en blanco. Se manejan en grupo de 8 para facilitar la imposición
                    escritor_pdf.addPage(new_pdf.pages[0])
                    escritor_pdf.addBlankPage()
                    escritor_pdf.addBlankPage()
                    escritor_pdf.addBlankPage()
                    escritor_pdf.addBlankPage()
                    escritor_pdf.addBlankPage()
                    escritor_pdf.addBlankPage()
                    escritor_pdf.addBlankPage()

                    sumaexamenes = 0 
                    cuentapaquetes = 1    
                cuentapaquetes += 1
                sumaexamenes += numeroexamenes[cantidadexamenes]

                ####################################################################################################################################
                ####################### CARATULAS ##################################################################################################
                ####################################################################################################################################
                # Crear un lienzo con reportlab
                packet = io.BytesIO()
                can = canvas.Canvas(packet, pagesize)
                
                # Añadir Cantidad de examenes
                can.setFont("ArialBD",24)                                                      
                can.drawString(85, 500, "Cantidad: ")                                           #Se dibuja la palabra Cantidad en negritas
                can.setFont("Arial",24)                                                                 
                can.drawString(250, 500, str(numeroexamenes[cantidadexamenes]) + " examenes")   #Se dibuja la cantidad de examenes
                can.save()
                
                # Mover el contenido del lienzo a la primera página del PDF
                packet.seek(0)
                new_pdf = PyPDF4.PdfFileReader(packet)
                pagina.mergePage(new_pdf.pages[0])                                              #Combinar el lienzo con la página PDF actual

                #Agregado de páginas en blanco. Se manejan en grupo de 8 para facilitar la imposición
                escritor_pdf.addPage(pagina)
                escritor_pdf.addBlankPage()
                escritor_pdf.addBlankPage()
                escritor_pdf.addBlankPage()
                escritor_pdf.addPage(pagina)
                escritor_pdf.addBlankPage()
                escritor_pdf.addBlankPage()
                escritor_pdf.addBlankPage()
                
                contadorexamenes = 0                                                             #Reiniciar el contador de examenes entre carátulas

            if texto not in texto_pagina:
                ####################################################################################################################################
                ####################### EXAMENES ##################################################################################################
                ####################################################################################################################################                
                # Crear un lienzo con reportlab
                packet = io.BytesIO()
                can = canvas.Canvas(packet, pagesize)
                
                #Condicion para portada de examenes
                if portada in texto_pagina :
                    contadorexamenes += 1
                    iteracion = 1
                    can.setFont("Times-Roman",9)
                    can.drawString(520, 50, "Examen " + str(contadorexamenes) + " de " + str(numeroexamenes[cantidadexamenes]))                 #Se dibuja el numero de examen de la cantidad de examenes en total
                    can.drawImage(generar_codigo_barras(Matricula[consecutivo], 'codigo_barras'), 7*inch, 5, width=1.25*inch, height=.5*inch)   #Se dibuja el código de barras
                    consecutivo += 1
                    
                    
                paginacion = iteracion                                                           #La páginación toma el mismo valor de la iteración

                #Condicion para Hojas de respuestas
                if respuestas in texto_pagina:                                                   
                    hojarespuestas = True                                                       #La bandera de hojaderespuestas se torna Verdadero
                    paginacion = 7                                                              #La paginación toma el valor 7 para concordar con la imposición
                    
                # Añadir el número de página en el pie de página
                can.setFont("Times-Roman", 9)
                
                #Distribución de paginación pares e impares
                #if(paginacion%2 != 0):
                can.drawString(300, 10, str(paginacion))                                        #Se dibuja la paginación en el centro de las páginas
                #else:
                    #can.drawString(85, 10, str(paginacion))
                can.save()

                # Mover el contenido del lienzo a la primera página del PDF
                packet.seek(0)
                new_pdf = PyPDF4.PdfFileReader(packet)
                pagina.mergePage(new_pdf.pages[0])                                              #Combinar las página actual con el canvas

                escritor_pdf.addPage(pagina)                                                    #Adición de la página resultante al nuevo PDF

                ####################################################################################################################################
                ####################### HOJAS BLANCAS CON PAGINACION ###############################################################################
                ####################################################################################################################################
                if iteracion == 5 and hojarespuestas is True:                                   #Condición si la iteración es 5 y la bandera de repuestas es verdadera
                    
                    packet = io.BytesIO()                                                       #Se crean 3 nuevos canvas para la paginación
                    can = canvas.Canvas(packet, pagesize)                                       #Unicamente se tendran numeros de página en las hojas blancas
                    can.setFont("Times-Roman", 9)
                    can.drawString(300, 10, "5")
                    can.save()
                    packet.seek(0)
                    new_pdf = PyPDF4.PdfFileReader(packet)
                    escritor_pdf.addPage(new_pdf.pages[0])
                    
                    packet = io.BytesIO()
                    can = canvas.Canvas(packet, pagesize)
                    can.setFont("Times-Roman", 9)
                    can.drawString(300, 10, "6")
                    can.save()
                    packet.seek(0)
                    new_pdf = PyPDF4.PdfFileReader(packet)
                    escritor_pdf.addPage(new_pdf.pages[0])
                   
                    packet = io.BytesIO()
                    can = canvas.Canvas(packet, pagesize)
                    can.setFont("Times-Roman", 9)
                    can.drawString(300, 10, "8")
                    can.save()
                    packet.seek(0)
                    new_pdf = PyPDF4.PdfFileReader(packet)
                    escritor_pdf.addPage(new_pdf.pages[0])
                
                if iteracion == 6 and hojarespuestas is True:                                       #Condición si la iteración es 6 y la bandera de repuestas es verdadera
                    
                    packet = io.BytesIO()                                                           #Se crean 2 nuevos canvas para la paginación
                    can = canvas.Canvas(packet, pagesize)
                    can.setFont("Times-Roman", 9)
                    can.drawString(300, 10, "6")
                    can.save()
                    packet.seek(0)
                    new_pdf = PyPDF4.PdfFileReader(packet)
                    escritor_pdf.addPage(new_pdf.pages[0])
                    
                    packet = io.BytesIO()
                    can = canvas.Canvas(packet, pagesize)
                    can.setFont("Times-Roman", 9)
                    can.drawString(300, 10, "8")
                    can.save()
                    packet.seek(0)
                    new_pdf = PyPDF4.PdfFileReader(packet)
                    escritor_pdf.addPage(new_pdf.pages[0])
                
                if iteracion == 7 and hojarespuestas is True:                                       #Condición si la iteración es 7 y la bandera de repuestas es verdadera
                    
                    packet = io.BytesIO()                                                           #Se crea 1 nuevo canvas para la páginacion
                    can = canvas.Canvas(packet, pagesize)
                    can.setFont("Times-Roman", 9)
                    can.drawString(300, 10, "8")
                    can.save()
                    packet.seek(0)
                    new_pdf = PyPDF4.PdfFileReader(packet)
                    escritor_pdf.addPage(new_pdf.pages[0])                                             
                
                iteracion += 1                                                                      #incrementa la iteracion para el número de páginas por examen
        
        ####################################################################################################################################
        ####################### ETIQUETA FINAL DE CAJA #####################################################################################
        ####################################################################################################################################
        cuentacajas += 1
        # Crear un lienzo con reportlab
        packet = io.BytesIO()
        can = canvas.Canvas(packet, pagesize)
        can.setFont("ArialBD",36)                                                      
        can.drawString(100, 800, "GRUPO FORMEX")                                           #Se dibuja la palabra Cantidad en negritas   
        can.setFont("ArialBD",24)                                                      
        can.drawString(85, 700, "Plantel: ")                                           #Se dibuja la palabra Cantidad en negritas                    
        can.setFont("Arial",24)                                                                 
        can.drawString(350, 700, str(Plantel[consecutivo-1]))  
        can.setFont("ArialBD",24)                                                      
        can.drawString(85, 650, "Cajas: ")                                           #Se dibuja la palabra Cantidad en negritas
        can.setFont("Arial",24)                                                                 
        can.drawString(350, 650, str(cajas[cuentacajas]) + " de " + str(len(cajas)))                    
        can.setFont("ArialBD",24)                                                      
        can.drawString(85, 600, "No. de paquetes: ")                                           #Se dibuja la palabra Cantidad en negritas
        can.setFont("Arial",24)                                                                 
        if len(cajas)==1:
            can.drawString(350, 600, str(cuentapaquetes - 1))
        else:
            can.drawString(350, 600, str(cuentapaquetes - 1)) 
        can.setFont("ArialBD",24)
        can.drawString(85, 550, "Examen Inicial: ")
        can.setFont("Arial",24)  
        can.drawString(350, 550, f"{consecutivo - cajaxexamen[cuentacajas] + 1 :05d}")   #Se dibuja la cantidad de examenes
        #can.drawString(350, 550, f"{2 :05d}")   #Se dibuja la cantidad de examenes
        can.setFont("ArialBD",24)
        can.drawString(85, 500, "Examen Final: ")
        can.setFont("Arial",24)  
        can.drawString(350, 500, f"{consecutivo:05d}")   #Se dibuja la cantidad de examenes
        can.setFont("ArialBD",24)
        can.drawString(85, 400, "Fecha y Horario")
        can.drawString(85, 350, "   de examen: ")
        can.setFont("Arial",24)  
        can.drawString(350, 400, str(hora[consecutivo-1]) + " hrs") 
        can.drawString(350, 350, str(fecha[consecutivo-1]))   #Se dibuja la cantidad de examenes
        can.save()
        
        # Mover el contenido del lienzo a la primera página del PDF
        packet.seek(0)
        new_pdf = PyPDF4.PdfFileReader(packet)

        #Agregado de páginas en blanco. Se manejan en grupo de 8 para facilitar la imposición
        escritor_pdf.addPage(new_pdf.pages[0])
        escritor_pdf.addBlankPage()
        escritor_pdf.addBlankPage()
        escritor_pdf.addBlankPage()
        escritor_pdf.addBlankPage()
        escritor_pdf.addBlankPage()
        escritor_pdf.addBlankPage()
        escritor_pdf.addBlankPage()

        with open(os.path.join(output_folder, output_pdf), 'wb') as archivo_salida:                                              #Escribir el PDF en el archivo de salida
            escritor_pdf.write(archivo_salida)
        print("\nPDF's Generados con éxito")

def seleccionar_carpeta():                                          #Definir funcion de seleccion de carpeta
    root = tk.Tk()                                                  #Define la raiz del programa
    root.withdraw()                     
    carpeta = filedialog.askdirectory()                             #define la carpeta como ventana de dialogo
    return carpeta

####################################################################################################################################################################
#################################################   2do código   ###################################################################################################
####################################################################################################################################################################

def extract_text_from_page(pdf_reader, page_number):                                                        #Función para extraer el texto de la página actual
    page = pdf_reader.pages[page_number]                                                                    #Establecer la página actual a una nueva variable
    return page.extract_text()                                                                              #Retornar el texto extraido de la pagina

def reorder_pages(block, rule):                                                                             #Función para reordenamiento de las páginas
    return [block[i-1] for i in rule]                                                                       #Retorna El resultado del ordenamiento

def Reordenar(input_pdf_path):
    # Reordering rules
    rule_5th = [8, 1, 2, 5, 7, 3, 4, 6]                                                                     #Reordenamiento para 4 páginas
    rule_6th = [8, 1, 2, 6, 7, 3, 4, 5]                                                                     #Reordenamiento para 5 páginas
    rule_7th = [8, 1, 2, 7, 6, 3, 4, 5]                                                                     #Reordenamiento para 6 páginas

    pdf_reader = PyPDF2.PdfReader(input_pdf_path)                                                           #Lectura del PDF de entrada
    pdf_writer = PyPDF2.PdfWriter()                                                                         #Escritura del nuevo PDF
    num_pages = len(pdf_reader.pages)                                                                       #longitud del PDF original

    iterations = 0                                                                                          #Inicializa iteración
    
    for i in range(0, num_pages, 8):                                                                        #Inicia bucle de 8 en 8 (block)
        block = []                                                                                          
        hoja_respuestas_index = -1                                                                          
        
        # Extract a block of 8 pages
        for j in range(8):
            if i + j < num_pages:                                                                           
                block.append(pdf_reader.pages[i + j])                                                       #Adicion de los block en un listado
                text = extract_text_from_page(pdf_reader, i + j)                                            #Extraer texto de las páginas
                if "El examen es un documento propiedad de UNIMEX" in text:                                                            #Si la hoja de respuestas se encuentra en el texto extraido
                    hoja_respuestas_index = j + 1                                                           #el index se incrementa
        
        if len(block) < 8:                                                                                  #condición si el numero de páginas del PDF no es divisible entre blocks de 8 páginas
            block.extend([None] * (8 - len(block)))  # Pad the block to 8 pages if necessary                #extiende las paginas como vacios en el listado block
        
        # Determine the reordering rule
        if hoja_respuestas_index == 5:                                                                      #Si la hoja de respuestas se encuentra en la página 5
            reordered_block = reorder_pages(block, rule_5th)                                                #Aplica la regla correspondiente
        elif hoja_respuestas_index == 6:                                                                    #Si la hoja de respuestas se encuentra en la página 6
            reordered_block = reorder_pages(block, rule_6th)                                                #Aplica la regla correspondiente
        elif hoja_respuestas_index == 7:                                                        #Si la hoja de respuestas se encuentra en la página 7
            reordered_block = reorder_pages(block, rule_7th)                                                #Aplica la regla correspondiente
        else:
            reordered_block = block                                                                         #No reordena si la "HOJA DE RESPUESTAS" no está ni en la 5ta ni 6ta posición 
        
        # Add reordered pages to the output PDF
        for page in reordered_block:                                                                        
            if page is not None:                                                                            #Si la pagina no es vacio
                pdf_writer.add_page(page)                                                                   #Añadir las páginas al nuevo PDF
        
        iterations += 1                                                                                     #Iteración incrementada tras el ciclo

    # Save the output PDF                                                                               
    with open(input_pdf_path, 'wb') as output_pdf_file:                                                    #guardado del nuevo PDF
        pdf_writer.write(output_pdf_file)

        print("\nPDF's Reordenados con éxito")
####################################################################################################################################################################
#################################################   3er código   ###################################################################################################
####################################################################################################################################################################

def es_pagina_blanca(page):                                                                         #Define función para no tomar en cuenta la extracción
    """Función para determinar si una página está en blanco"""                                      #de texto de una página en blanco
    text = page.get_text("text").strip()
    return not text

def merge_pages(input_pdf, input2_pdf):                                                 #Función para la combinación de las páginas PDF
    doc = fitz.open(input_pdf)                                                                      #Abrir el documento original
    new_doc = fitz.open()                                                                           #Abrir el nuevo PDF
    docfondo = fitz.open(input2_pdf)                                                                #Abrir el PDF con el tamaño requerido "Booklet 34*44"
    # Obtener el tamaño de la página original
    width, height = doc[0].rect.width, doc[0].rect.height                                           #Obtener el tamaño Oficio
    width2, height2 = docfondo[0].rect.width, docfondo[0].rect.height                               #Obtener el tamaño de la plantilla para lineas de corte

    for i in range(0, len(doc), 2):                                                                 #inicia ciclo para juntar las paginas de 2 en 2
        # Crear una nueva página que es el doble de ancha que la original   
        new_page = new_doc.new_page(width=width2, height=height2)                                   #Se crea un nuevo PDF del tamaño de la plantilla

        # Insertar la primera página en la nueva página
        page1 = doc.load_page(i)                                                                    #Cargar cada página original
        if not es_pagina_blanca(page1):                                                             #Verificar si la página tiene contenido
            new_page.show_pdf_page(fitz.Rect(0, 15, width, height), doc, i)                         #Añadir la página al nuevo PDF si no está en blanco

        if i + 1 < len(doc):                                                                    
            # Insertar la segunda página en la nueva página, desplazada horizontalmente
            page2 = doc.load_page(i + 1)
            if not es_pagina_blanca(page2):                                                         # Verificar si la página tiene contenido
                new_page.show_pdf_page(fitz.Rect(width, 15, width * 2, height), doc, i + 1)         #insertar la segunda página de manera horizontal
    
    ruta = input_pdf.rpartition("\\")

    new_doc.save(ruta[0]+"/Final_Oficio_" + ruta[2])                                               #guardar el nuevo PDF con el nombre Final_Oficio
    print("\nPDF's DobleOficio con éxito")

####################################################################################################################################################################
#################################################   4to código   ###################################################################################################
####################################################################################################################################################################
def guardar_pdf(doc, output_folder, base_name):                                                 #Define función de guardado de PDF con el nombre asignado
    output_path = os.path.join(output_folder, base_name + ".pdf")                               #Definir ruta y nombre de archivo
    doc.save(output_path)                                                                       #guardado de archivo PDF
    #print(f"Guardado: {output_path}")                                                           #Muestra ruta de archivo guardado

def separar_pdf(input_pdf, output_folder, asignatura, matricula, plantel, hora, fecha):         #Define función de separación de PDF
    doc = fitz.open(input_pdf)                                                                  #Abrir archivo PDF
    pagina_actual = 0                                                                           #contador de páginas
    documento_actual = 1                                                                        #Documento actual (foliatura)
    j = 0                                                                                       #Contador de archivos
    asigactual = 0                                                                              #Contador de asignaturas de asignaturas
    caratula = 0                                                                                #Bandera de caratula
    bandera = 0
    nombresarchivos = []
    while pagina_actual < len(doc):                                                             #inicia ciclo de lectura de PDF
        page = doc.load_page(pagina_actual)                                                     #Cargar el archivo PDF
        text = page.get_text()                                                                  #obtener el texto de la página actual
        extracted_text = f"Texto de la página {pagina_actual + 1}:\n{text}\n\n"

        if "Cantidad:" in text:                                                                                                     
            if caratula == 0:
                asigactual += 1
                nuevo_doc = fitz.open()                                                                                                                         #Abrir nuevo documento
                nuevo_doc.insert_pdf(doc, from_page=pagina_actual, to_page=pagina_actual+3)                                                                     #Insertar el PDf más las 3 páginas siguientes
                #base_name = f"{documento_actual:05d}_Caratula_Asignatura"#f"{docuemnto_actual:05d} quiere indicar un formateo del contador a 5 dígitos
                base_name = f"{documento_actual:05d}_Caratula_"+ plantel[j] + "_" + hora[0][0:2]+"." +hora[0][3:] + "hrs_" + fecha[0][8:] + fecha[0][5:7] + f"_{asigactual:02d}-" + asignatura[j] + "_"       #Estructura del nombre del archivo tomando datos del CSV
                guardar_pdf(nuevo_doc, output_folder, base_name)                                                                                                #Ejecutar función de guardado de PDF
                pagina_actual += 4                                                                                                                              #Incrementa la página actual para que no tome en cuenta las 3 páginas siguientes
                caratula = 1                                                                                                                                    #Activa bandera de caratula                    
        elif "No. de paquetes:" in text:                                                                                                     
            nuevo_doc = fitz.open()  
            nuevo_doc.insert_pdf(doc, from_page=pagina_actual, to_page=pagina_actual+1) 
            for item in extracted_text.splitlines():
                if bandera == 1:
                    bandera = 0
                    base_name = f"{documento_actual:05d}_Etiqueta Caja____" + str(item) +"_"       #Estructura del nombre del archivo tomando datos del CSV
                if item.startswith("Cajas:"):
                    bandera = 1
            guardar_pdf(nuevo_doc, output_folder, base_name)                                                                                                #Ejecutar función de guardado de PDF
            pagina_actual += 4                                                                                                                              #Incrementa la página actual para que no tome en cuenta las 3 páginas siguientes                                                                                                                                  #Activa bandera de caratula                    
    
        elif "INSTRUCCIONES GENERALES:" in text:                                                                                                                
            nuevo_doc = fitz.open()                                                                                                                             #Abrir nuevo documento
            nuevo_doc.insert_pdf(doc, from_page=pagina_actual, to_page=pagina_actual+3)                                                                         #insertar el PDF más las 3 páginas siguientes
            base_name = f"{documento_actual:05d}_Examen_"+ plantel[j] + "_" + hora[0][0:2]+"." +hora[0][3:] + "hrs_" + fecha[0][8:] + fecha[0][5:7] + f"_{asigactual:02d}-"+asignatura[j]+"_"+matricula[j]    #Estructura del nombre del archivo tomando datos del CSV
            guardar_pdf(nuevo_doc, output_folder, base_name)                                                                                                    #Ejecutar función de guardado de PDF
            pagina_actual += 4                                                                                                                                  #incrementa la página actual para que no tome en cuentas las 3 páginas siguientes
            j += 1                                                                                                                                              #Aumenta contador de archivos
            caratula = 0                                                                                                                                        #Bandera de caratula = 0
        else:
            pagina_actual += 1                                                                                                                                  #incrementa la página actual    
        nombresarchivos.append(base_name)
        documento_actual += 1                                                                                                                                   #incrementa foliatura de página actual
    
    
    ruta = input_pdf.rpartition("/")
    
    with open(ruta[0]+"/CifrasControl.txt", 'w', encoding='utf-8') as file:
        file.write("Folio_TipoDocumento_Plantel_Hora_Fecha_Asignatura_Matricula")
        for i in range(len(nombresarchivos)):
            file.write("\n")
            file.write(str(nombresarchivos[i]))

####################################################################################################################################################################
#################################################   5to código   ###################################################################################################
####################################################################################################################################################################
def process_txt_files(folder_path):
    #print(folder_path)
    txt_files = [f for f in os.listdir(folder_path) if f.endswith('.txt')]
    
    for txt_file in txt_files:
        file_path = os.path.join(folder_path, txt_file)
        df = pd.read_csv(file_path, sep='_', header=None, skiprows=1)
        df.columns = ["Folio", "Tipo de Documento", "Plantel", "Hora", "Fecha", "Asignatura", "Matricula"]
        df['Fecha'] = df['Fecha'].astype(str)
        df['Fecha'] = df['Fecha'].apply(lambda x: f"{x[:2]}/{x[2:4]}/2024")
        
        pivot_table = pd.pivot_table(df, 
                                     index=["Tipo de Documento", "Asignatura"], 
                                     values=["Folio"], 
                                     aggfunc={'Folio': ['min', 'max', 'count']})

        pivot_table.columns = ["Cantidad", "Final", "Inicial"]
        totals = pivot_table.groupby(level=0).sum()
        grand_total = totals["Cantidad"].sum()

        class PDF(FPDF):
            def header(self):
                self.set_font('Arial', 'B', 18)
                self.cell(0, 10, 'UNIMEX Cifras de Control', 0, 1, 'C')
                self.ln(5)
            
            def chapter_title(self, plantel, fecha, hora):
                self.set_font('Arial', 'B', 12)
                self.cell(0, 10, f'Plantel: {plantel}', 0, 0, 'L')
                self.cell(0, 10, f'Fecha: {fecha} {hora}', 0, 1, 'R')
                self.ln(10)
            
            def add_table(self, data, totals, grand_total):
                self.set_font('Arial', 'B', 12)
                self.set_fill_color(169, 169, 169)
                self.set_text_color(255, 255, 255)

                for doc_type in data.index.get_level_values(0).unique():
                    self.cell(190, 7, doc_type, 1, 0, 'C', 1)
                    self.ln()
                    
                    if doc_type == "Etiqueta Caja":
                        self.cell(100, 7, 'Cajas', 1, 0, 'C', 1)
                    else:
                        self.cell(100, 7, 'Asignatura', 1, 0, 'C', 1)
                        
                    self.cell(30, 7, 'Inicial', 1, 0, 'C', 1)
                    self.cell(30, 7, 'Final', 1, 0, 'C', 1)
                    self.cell(30, 7, 'Cantidad', 1, 0, 'C', 1)
                    self.ln()
                    
                    self.set_font('Arial', '', 10)
                    self.set_text_color(0, 0, 0)

                    doc_data = data.loc[doc_type]
                    for i in range(len(doc_data)):
                        self.set_fill_color(255, 255, 255)
                        if i % 2 == 0:
                            self.set_fill_color(240, 240, 240)
                        self.cell(100, 7, doc_data.index[i], 1, 0, 'L', 1)
                        self.cell(30, 7, str(doc_data.iloc[i, 2]), 1, 0, 'C', 1)
                        self.cell(30, 7, str(doc_data.iloc[i, 1]), 1, 0, 'C', 1)
                        self.cell(30, 7, str(doc_data.iloc[i, 0]), 1, 0, 'C', 1)
                        self.ln()
                    
                    self.set_fill_color(211, 211, 211)
                    self.cell(100, 7, 'Total', 1, 0, 'R', 1)
                    self.cell(30, 7, '', 1, 0, 'C', 1)
                    self.cell(30, 7, '', 1, 0, 'C', 1)
                    self.cell(30, 7, str(totals.loc[doc_type, 'Cantidad']), 1, 0, 'C', 1)
                    self.ln()

                self.set_fill_color(169, 169, 169)
                self.set_text_color(255, 255, 255)
                self.cell(160, 7, 'Total General', 1, 0, 'R', 1)
                self.set_text_color(0, 0, 0)
                self.cell(30, 7, str(grand_total), 1, 0, 'C', 1)
                self.ln()

        plantel = df['Plantel'].iloc[0]
        fecha = df['Fecha'].iloc[0]
        hora = df['Hora'].iloc[0]

        pdf = PDF()
        pdf.add_page()
        pdf.chapter_title(plantel, fecha, hora)
        pdf.add_table(pivot_table, totals, grand_total)

        pdf_filename = f'Cifras_de_Control_{fecha.replace("/", "")}_{hora.replace(":", ".")}.pdf'
        pdf.output(os.path.join(folder_path, pdf_filename))

    print("\nCifras de Control generadas con éxito.")

####################################################################################################################################################################
#################################################     MAIN      ###################################################################################################
####################################################################################################################################################################

def main():
    # Leer el archivo CSV con una codificación específica
    csv_file = filedialog.askopenfilename(title="Selecciona el archivo CSV", filetypes=[("CSV files", "*.csv")])
    try:
        df = pd.read_csv(csv_file, encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv(csv_file, encoding='latin1')

    # Obtener los datos de las columnas en listas

    Matricula = df['Matricula'].tolist()
    Plantel = df['Plantel'].tolist()
    hora = df['Hora'].tolist()
    fecha = df['Fecha'].tolist()
    asignatura = df['Materia'].tolist()

    #Inicializar variables
    numeroexamenes = []
    texto_para_eliminar = "Materia:"
    texto_a_buscar1 = "INSTRUCCIONES GENERALES"
    texto_a_buscar2 = "El examen es un documento propiedad de UNIMEX"

    #Apertura de ventana de dialogo para la seleccion del archivo original para procesar y la seleccion de la carpeta de salida para el proceso
    input_pdf = filedialog.askopenfilename(title="Selecciona el archivo PDF", filetypes=[("PDF files", "*.pdf")])
    output_folder = seleccionar_carpeta()

    output_pdf = "Examenes_"+ Plantel[0] + "_" + hora[0][0:2] +  "." +hora[0][3:] + "hrs_" + fecha[0][8:] + fecha[0][5:7]  +".pdf"

    ruta = input_pdf.rpartition("/")
    
    if input_pdf and output_folder:
        
        eliminar_paginas_con_texto(input_pdf,ruta[0], output_pdf, texto_para_eliminar, texto_a_buscar1, texto_a_buscar2, Matricula, numeroexamenes, Plantel, fecha, hora, GOV_LEGAL)
        
        Reordenar(os.path.join(ruta[0], output_pdf))
       
        merge_pages(os.path.join(ruta[0], output_pdf), 'Booklet.pdf')
        
        separar_pdf((ruta[0]+"/Final_Oficio_"+ output_pdf), output_folder,asignatura, Matricula, Plantel, hora, fecha)
        
        process_txt_files(ruta[0])
    else:
        print("Operación cancelada")

if __name__ == "__main__":
    main()
