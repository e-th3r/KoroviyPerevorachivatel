import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pdfkit as pdf
from fpdf import FPDF

#df = pd.DataFrame(np.random.random((10,3)), columns = ("col 1", "col 2", "col 3"))

#df = pd.read_excel('//home//adeptofstroggus//Загрузки//Telegram Desktop//Rcp_Д1 22.09.2025.xls')

#from openpyxl import load_workbook
#from openpyxl import Workbook
import xlrd
    # Replace 'your_excel_file.xlsx' with the actual file name
workbook = xlrd.open_workbook(r'//home//adeptofstroggus//Загрузки//Telegram Desktop//Rcp_Д1 22.09.2025.xls')
sheet = workbook.sheet_by_name("Sheet1")
pdf = FPDF()
pdf.add_page()
pdf.set_font("helvetica", style="B", size=16)

i = 0
j = 0

for row in sheet.get_rows():
    for cell in row:
        pdf.cell(40,20, txt=str(cell.value))
        j += 1
    i += 1

