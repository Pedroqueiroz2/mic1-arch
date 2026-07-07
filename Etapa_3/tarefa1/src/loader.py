import os

class Registers:
    def __init__(self):
        self.mar = 0
        self.mdr = 0
        self.pc = 0
        self.mbr = 0
        self.sp = 0
        self.lv = 0
        self.cpp = 0
        self.tos = 0
        self.opc = 0
        self.h = 0

    def load_from_file(self, filepath):
        if not os.path.exists(filepath):
            print(f"[Aviso] Arquivo de registradores nao encontrado: {filepath}")
            return

        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or '=' not in line:
                    continue
                name, value_str = line.split('=')
                name = name.strip().lower()
                value_str = value_str.strip()
                try:
                    val = int(value_str, 2)
                    if hasattr(self, name):
                        if name == 'mbr':
                            setattr(self, name, val & 0xFF)
                        else:
                            setattr(self, name, val & 0xFFFFFFFF)
                except ValueError:
                    continue


class Memory:
    def __init__(self, size=16):
        self.data = [0] * size

    def load_from_file(self, filepath):
        if not os.path.exists(filepath):
            print(f"[Aviso] Arquivo de dados nao encontrado: {filepath}")
            return
        with open(filepath, 'r', encoding='utf-8') as f:
            idx = 0
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    self.data[idx] = int(line, 2)
                    idx += 1
                except ValueError:
                    continue

    def read(self, address):
        if 0 <= address < len(self.data):
            return self.data[address]
        return 0

    def write(self, address, value):
        if 0 <= address < len(self.data):
            self.data[address] = value & 0xFFFFFFFF


def load_instructions(filepath):
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Arquivo '{filepath}' nao encontrado.")
    instructions = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            if len(line) == 23 and all(b in '01' for b in line):
                instructions.append(line)
    return instructions
