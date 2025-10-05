import camelot
import xlsxwriter
import os
import pandas as pd

#tables = camelot.read_pdf('//home//adeptofstroggus//Рабочий стол/Для Хакатона//КН//Отчет_Д2 Болдасовка 18.06.25_КНВ.pdf')

path = '//home//adeptofstroggus//Рабочий стол//Для Хакатона//КН'
files = os.listdir(path)

foodMasterArray = pd.DataFrame()
paramsMasterArray = pd.DataFrame()

for i in files:
    print(i)
    tables = camelot.read_pdf(os.path.join(path, str(i)), pages='all')

    #print(len(tables))


    food = tables[0].df
    params = tables[1].df
    if(len(tables) == 3):
        params2 = tables[2].df


    food_s1 = pd.DataFrame()
    food_s2 = pd.DataFrame()
    food_s3 = pd.DataFrame()

    params_s1 = pd.DataFrame()
    params_s2 = pd.DataFrame()
    params_s3 = pd.DataFrame()
    
    params2_s1 = pd.DataFrame()
    params2_s2 = pd.DataFrame()
    params2_s3 = pd.DataFrame()
    
    if(len(tables) >= 2):
        food_s1 = food[[0, 3]]
        food_s2 = food_s1.drop(index=[0, 1])
        food_s2 = food_s2.transpose()
        food_headers = food_s2.iloc[0]
        food_s3 = pd.DataFrame(food_s2.values[1:], columns=food_headers)
        food_s3 = food_s3.loc[:,~food_s3.columns.duplicated()].copy()
        print(food_s3)


        params_s1 = params[[0, 3]]
        params_s2 = params_s1.drop(index=[0, 1])
        params_s2 = params_s2.transpose()
        params_headers = params_s2.iloc[0]
        params_s3 = pd.DataFrame(params_s2.values[1:], columns=params_headers)
        params_s3 = params_s3.loc[:,~params_s3.columns.duplicated()].copy()
        print(params_s3)
       # print(params_s3)

    #if(len(tables) >= 3):
     #   params2_s1 = params2.drop(columns=[1,3,4])
     #   params2_s2 = params2_s1.drop(index=[0, 1])
     #   params2_s2 = params2_s2.transpose()

      #  params2_headers = params2_s2.iloc[0]
      #  params2_s3 = pd.DataFrame(params2_s2.values[1:], columns=params_headers)
        #print(params2_s3)

    foodMasterArray = pd.concat([foodMasterArray, food_s3], join='outer', ignore_index=True, sort=True )
    paramsMasterArray = pd.concat([paramsMasterArray, params_s3], join='outer', ignore_index=True, sort=True)
    #if(len(tables) == 2):
     #   
    #else:
    #    paramsMasterArray = pd.concat([paramsMasterArray, params_s3, params2_s3], join='outer', ignore_index=False, sort=True )



workbook = xlsxwriter.Workbook("a1.xlsx")
#workbook = xlsxwriter.Workbook("a2.xlsx")
worksheet = workbook.add_worksheet()
worksheet2 = workbook.add_worksheet()

foodMasterArray = foodMasterArray.fillna(0)
paramsMasterArray = paramsMasterArray.fillna(0)

food_npArr = foodMasterArray.to_numpy()
params_npArr = paramsMasterArray.to_numpy()

print(foodMasterArray)
print(paramsMasterArray)

food_column_names_list = foodMasterArray.columns.tolist()
params_column_names_list = paramsMasterArray.columns.tolist()

for i in range(len(food_column_names_list)):
    worksheet2.write(0, i, food_column_names_list[i])

for i in range(len(params_column_names_list)):
    worksheet.write(0, i, params_column_names_list[i])


for i in range(len(params_npArr)):
    for j in range(len(params_npArr[i])):
        str1 = str(params_npArr[i][j]).replace(' ', '')
        try:
            worksheet.write(i+1, j, float(str1.replace(',', '.')))
        except Exception:
            worksheet.write(i+1, j, 0)

for i in range(len(food_npArr)):
    for j in range(len(food_npArr[i])):
        str1 = str(food_npArr[i][j]).replace(' ', '')
        try:
           worksheet2.write(i+1, j, float(str1.replace(',', '.')))
        except Exception:
            worksheet2.write(i+1, j, 0)
       

workbook.close()
