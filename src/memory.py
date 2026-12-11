import pymem
import pymem.process
import ctypes
import random
import time

class Memory:
    def __init__(self, process_name):
        self.process_name = process_name
        self.pm = None
        self.base = None
        self.module = None
        
    def connect(self):
        try:
            self.pm = pymem.Pymem(self.process_name)
            self.module = pymem.process.module_from_name(
                self.pm.process_handle, self.process_name
            )
            self.base = self.module.lpBaseOfDll
            return True
        except:
            return False
    
    def read_int(self, address):
        try:
            return self.pm.read_int(self.base + address)
        except:
            return 0
    
    def read_float(self, address):
        try:
            return self.pm.read_float(self.base + address)
        except:
            return 0.0
    
    def read_string(self, address, size=32):
        try:
            return self.pm.read_string(self.base + address, size)
        except:
            return ""
    
    def read_matrix(self, address, size=16):
        try:
            matrix = []
            for i in range(size):
                matrix.append(self.pm.read_float(self.base + address + i * 4))
            return matrix
        except:
            return [0] * 16
