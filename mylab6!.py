import os  
import logging 
from functools import wraps 
import xml.etree.ElementTree as ET 

class FileNotFound(Exception):
    """Exception raised when file is not found."""
    pass

class FileCorrupted(Exception):
    """Exception raised when file is corrupted."""
    pass

def logged(exception_cls, mode): 
    """
     Parameterized decorator.
     Logs exceptions of type `exception_cls` using the specified `mode`.
     
    :param exception_cls: Exception class to catch and log
    :param mode: Logging mode ('console' or 'file')
    """
    logger = logging.getLogger(f"LabLogger.{mode}")
    
    if not logger.handlers:
        logger.setLevel(logging.ERROR)
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

        if mode == "file":
            handler = logging.FileHandler("events_log.txt", mode='a', encoding='utf-8')
        else:  
            handler = logging.StreamHandler()

        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        logger.propagate = False
        
    def decorator(func):
        @wraps(func) 
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except exception_cls as e: 
                logger.error(f"Exception in method '{func.__name__}': {e}")
                raise 
        return wrapper
    return decorator

class XmlFileManager:
    """Manages XML files with read, write, append operations and logs exceptions."""
    def __init__(self, filepath):
        """
        Initialize XmlFileManager with a filepath.
        Raises FileNotFound if file doesn't exist.
        """
        self.filepath = filepath
        if not os.path.exists(self.filepath):
            raise FileNotFound(f"File at path '{self.filepath}' not found.")
        
    @logged(FileCorrupted, mode="console")
    def read(self):
        """Reads an XML file and returns the root element."""
        try:
            tree = ET.parse(self.filepath)
            return tree.getroot()
        except ET.ParseError as e:
            raise FileCorrupted(f"File '{self.filepath}' is corrupted or has invalid XML format.")
        except PermissionError as e:
             raise FileCorrupted(f"No permission to access file '{self.filepath}'.")
        except Exception as e:
            raise FileCorrupted(f"Unknown error during reading: {e}")
        
    @logged(FileCorrupted, mode="file")
    def write(self, data_element):
        """
        Overwrites file with new content.
        :param data_element: xml.etree.ElementTree.Element object
        """
        try:
            tree = ET.ElementTree(data_element)
            tree.write(self.filepath, encoding='utf-8', xml_declaration=True)
            print(f"Data successfully written to {self.filepath}")
        except Exception as e:
            raise FileCorrupted(f"Error during writing to file: {e}")
        
    @logged(FileCorrupted, mode="file")
    def append(self, new_child_element):
        """Appends new element to existing XML file."""
        try:
            tree = ET.parse(self.filepath)
            root = tree.getroot()
            root.append(new_child_element)
            tree.write(self.filepath, encoding='utf-8', xml_declaration=True)
            print(f"Element successfully added to {self.filepath}")
        except ET.ParseError as e:
            raise FileCorrupted("Cannot append: the file is corrupted.")
        except Exception as e:
            raise FileCorrupted(f"Error during append: {e}")
        
if __name__ == "__main__":
    filename = "data_var4.xml"
    
    initial_root = ET.Element("University")
    student = ET.SubElement(initial_root, "Student")
    student.set("id", "1")
    student.text = "Hanna Votus"

    tree = ET.ElementTree(initial_root)
    tree.write(filename, encoding='utf-8', xml_declaration=True)
    print(f"Test file '{filename}' created/updated")

    try:
        manager = XmlFileManager(filename)

        print("\nReading file")
        root = manager.read()
        print(f"Root: {root.tag}")
        for child in root:
            print(f"{child.tag}: {child.text}")

        print("\nAppending a new record")
        new_student = ET.Element("Student")
        new_student.set("id", "2")
        new_student.text = "Petrov Petro"
        manager.append(new_student)

        root_updated = manager.read()
        print(f"Number of records after append: {len(root_updated)}")

        print("\nOverwriting (Write)")
        new_root = ET.Element("Library")
        book = ET.SubElement(new_root, "Book")
        book.text = "C++ Programming"
        manager.write(new_root)
        
        print("\nTesting errors (Corrupted File)")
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

    print("\nConstructor test (non-existent file)")
    try:
        XmlFileManager("non_existent.xml")
    except FileNotFound as e:
        print(f"Worked as expected: {e}")
