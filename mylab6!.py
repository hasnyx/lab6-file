import os  
import logging 
from functools import wraps 
import xml.etree.ElementTree as ET 


class FileNotFound(Exception):
    """
    Виняток, коли файл не найдено
    """
    pass

class FileCorrupted(Exception):
    """
    Виняток, коли файл пошкодженно
    """
    pass

def logged(exception_cls, mode): 
    """
    Параметризований декоратор.
    :param exception_cls: Клас винятку, який потрібно логувати
    :param mode: Режим логування ('console', 'file')
    """
    def decorator(func):
        @wraps(func) 
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except exception_cls as e: 
                
                logger = logging.getLogger("LabLogger")
                logger.setLevel(logging.ERROR)

                if logger.hasHandlers():
                    logger.handlers.clear()
 
                formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

                if mode == "console":
                    handler = logging.StreamHandler()
                elif mode == "file":
                    handler = logging.FileHandler("events_log.txt", mode='a', encoding='utf-8')
                else:
                    handler = logging.StreamHandler()

                handler.setFormatter(formatter)
                logger.addHandler(handler)

                logger.error(f"Виняток у методі '{func.__name__}': {e}")

                raise e 
        return wrapper
    return decorator

class XmlFileManager:
    def __init__(self, filepath):
        self.filepath = filepath
        if not os.path.exists(self.filepath):
            raise FileNotFound(f"Файл за шляхом '{self.filepath}' не знайдено.")
        
    @logged(FileCorrupted, mode="console")
    def read(self):
        """
        Читає XML файл та повертає кореневий елемент
        """
        try:
            tree = ET.parse(self.filepath)
        except ET.ParseError:
            raise FileCorrupted(f"Файл '{self.filepath}' пошкоджено або має невірний формат XML.")
        except PermissionError:
             raise FileCorrupted(f"Немає прав доступу до файлу '{self.filepath}'.")
        except Exception as e:
            raise FileCorrupted(f"Невідома помилка при читанні: {e}")
        return tree.getroot()
        
    @logged(FileCorrupted, mode="file")
    def write(self, data_element):
        """
        Перезаписує файл новим вмістом.
        :param data_element: Об'єкт xml.etree.ElementTree.Element
        """
        try:
            tree = ET.ElementTree(data_element)
            tree.write(self.filepath, encoding='utf-8', xml_declaration=True)
            print(f"Дані успішно записано у {self.filepath}")
        except Exception as e:
            raise FileCorrupted(f"Помилка при запису у файл: {e}")
        
    @logged(FileCorrupted, mode="file")
    def append(self, new_child_element):
        """
        Дописує новий елемент у існуючий XML файл.
        """
        try:
            tree = ET.parse(self.filepath)
            root = tree.getroot()
            
            root.append(new_child_element)
            
            tree.write(self.filepath, encoding='utf-8', xml_declaration=True)
            print(f"Елемент успішно додано у {self.filepath}")
        except ET.ParseError:
            raise FileCorrupted("Неможливо дописати: файл пошкоджено.")
        except Exception as e:
            raise FileCorrupted(f"Помилка при дописуванні (append): {e}")
        
if __name__ == "__main__":
    filename = "data_var4.xml"
    
    initial_root = ET.Element("University")
    student = ET.SubElement(initial_root, "Student")
    student.set("id", "1")
    student.text = "Hanna Votus"

    tree = ET.ElementTree(initial_root)
    tree.write(filename, encoding='utf-8', xml_declaration=True)
    print(f"Тестовий файл '{filename}' створено/оновлено")

    try:
        manager = XmlFileManager(filename)

        print("\nЧитання файлу")
        root = manager.read()
        print(f"Корінь: {root.tag}")
        for child in root:
            print(f"{child.tag}: {child.text}")

        print("\nДописування (Append)")
        new_student = ET.Element("Student")
        new_student.set("id", "2")
        new_student.text = "Petrov Petro"
        
        manager.append(new_student)

        root_updated = manager.read()
        print(f"Кількість записів після append: {len(root_updated)}")

        print("\nПерезапис (Write)")
        new_root = ET.Element("Library")
        book = ET.SubElement(new_root, "Book")
        book.text = "C++ Programming"
        
        manager.write(new_root)
        
        print("\nТестування помилок")
        
        with open("corrupted.xml", "w") as f:
            f.write("Not XML content <broken tag")
            
        bad_manager = XmlFileManager("corrupted.xml")
   
        bad_manager.read()

    except FileNotFound as e:
        print(f"CRITICAL ERROR: {e}")
    except FileCorrupted as e:
        print(f"Main caught exception: {e}")
    except Exception as e:
        print(f"Unexpected: {e}")

    print("\nТест конструктора (неіснуючий файл)")
    try:
        XmlFileManager("non_existent.xml")
    except FileNotFound as e:
        print(f"Правильно спрацювало: {e}")