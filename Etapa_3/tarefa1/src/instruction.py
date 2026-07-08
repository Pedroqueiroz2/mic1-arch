class InstructionRegister:
    def __init__(self):
        self.signals = {}

    def update(self, binary_string):
        bits = [int(b) for b in binary_string]

        self.signals = {
            'sll8': bits[0],
            'sra1': bits[1],
            'f0':   bits[2],
            'f1':   bits[3],
            'ena':  bits[4],
            'enb':  bits[5],
            'inva': bits[6],
            'inc':  bits[7],
            'c_bus': [],
            'b_bus': 'none',
            'mem_rd': 0,
            'mem_wr': 0,
        }

        c_bits = bits[8:17]
        c_regs = ['h', 'opc', 'tos', 'cpp', 'lv', 'sp', 'pc', 'mdr', 'mar']
        self.signals['c_bus'] = [c_regs[i] for i, bit in enumerate(c_bits) if bit == 1]

        self.signals['mem_wr'] = bits[17]
        self.signals['mem_rd'] = bits[18]

        b_val = int("".join(map(str, bits[19:23])), 2)
        b_map = {
            0: 'mdr', 1: 'pc', 2: 'mbr', 3: 'mbru',
            4: 'sp', 5: 'lv', 6: 'cpp', 7: 'tos', 8: 'opc'
        }
        self.signals['b_bus'] = b_map.get(b_val, 'none')

    def get_signals(self):
        return self.signals
