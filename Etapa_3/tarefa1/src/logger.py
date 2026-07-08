import os

class Logger:
    def __init__(self, log_path):
        self.log_path = log_path
        folder = os.path.dirname(log_path)
        if folder and not os.path.exists(folder):
            os.makedirs(folder)
            
        with open(self.log_path, 'w', encoding='utf-8') as file:
            file.write("")

    def log_initial_state(self, memory, regs):
        with open(self.log_path, 'a', encoding='utf-8') as f:
            f.write("============================================================\n")
            f.write("Initial memory state\n")
            f.write("*******************************\n")
            for i in range(16):
                f.write(f"{memory.data[i] & 0xFFFFFFFF:032b}\n")
            f.write("*******************************\n")
            f.write("Initial register state\n")
            f.write("*******************************\n")
            self._write_regs(f, regs)
            f.write("============================================================\n")
            f.write("Start of Program\n")
            f.write("============================================================\n")

    def _write_regs(self, f, regs):
        f.write(f"mar = {regs.mar & 0xFFFFFFFF:032b}\n")
        f.write(f"mdr = {regs.mdr & 0xFFFFFFFF:032b}\n")
        f.write(f"pc = {regs.pc & 0xFFFFFFFF:032b}\n")
        f.write(f"mbr = {regs.mbr & 0xFF:08b}\n")
        f.write(f"sp = {regs.sp & 0xFFFFFFFF:032b}\n")
        f.write(f"lv = {regs.lv & 0xFFFFFFFF:032b}\n")
        f.write(f"cpp = {regs.cpp & 0xFFFFFFFF:032b}\n")
        f.write(f"tos = {regs.tos & 0xFFFFFFFF:032b}\n")
        f.write(f"opc = {regs.opc & 0xFFFFFFFF:032b}\n")
        f.write(f"h = {regs.h & 0xFFFFFFFF:032b}\n")

    def log_cycle_start(self, pc, ir_line, signals):
        with open(self.log_path, 'a', encoding='utf-8') as f:
            f.write(f"Cycle {pc}\n")
            f.write(f"ir = {ir_line[:8]} {ir_line[8:17]} {ir_line[17:19]} {ir_line[19:23]}\n")
            f.write(f"b = {signals['b_bus']}\n")
            c_bus_str = " ".join(signals['c_bus']) if signals['c_bus'] else "none"
            f.write(f"c = {c_bus_str}\n\n")

    def log_state_before(self, regs):
        with open(self.log_path, 'a', encoding='utf-8') as f:
            f.write("> Registers before instruction\n")
            f.write("*******************************\n")
            self._write_regs(f, regs)
            f.write("\n")

    def log_state_after(self, regs, memory):
        with open(self.log_path, 'a', encoding='utf-8') as f:
            f.write("> Registers after instruction\n")
            f.write("*******************************\n")
            self._write_regs(f, regs)
            f.write("\n")
            f.write("> Memory after instruction\n")
            f.write("*******************************\n")
            for i in range(16):
                f.write(f"{memory.data[i] & 0xFFFFFFFF:032b}\n")
            f.write("============================================================\n")

    def log_eop(self, pc):
        with open(self.log_path, 'a', encoding='utf-8') as f:
            f.write(f"Cycle {pc}\n")
            f.write("No more lines, EOP.\n")
