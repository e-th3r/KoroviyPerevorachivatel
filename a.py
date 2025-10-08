import re

def foodParse(code):
    pattern = r'.*\d{4}\.\d{2}.(\d{2})\.(\d{2})\.\d\.\d{2}.*'
    #code = "3637.07.05.02.1.24"

    match = re.search(pattern, code)
    if match:
        culture = match.group(1)  # третья пара: 05
        feed_type = match.group(2)  # четвертая пара: 02
        return culture + "_" + feed_type
    else:
        return code
    
print(foodParse("С-Ж 2242.02.08.01.1.24 \ 12.03.25"))