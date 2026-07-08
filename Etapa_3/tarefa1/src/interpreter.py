import os
import sys

current_dir = os.path.dirname(os.path.abspath(__file__))

def create_microinstruction(ula_bits, c_bus_regs, mem_op, b_bus_reg):
    # ULA: SLL8 SRA1 F0 F1 ENA ENB INVA INC
    
    # C_bus: H OPC TOS CPP LV SP PC MDR MAR
    c_regs = ['h', 'opc', 'tos', 'cpp', 'lv', 'sp', 'pc', 'mdr', 'mar']
    c_bits = ['0'] * 9
    for reg in c_bus_regs:
        if reg in c_regs:
            c_bits[c_regs.index(reg)] = '1'
    c_bus_str = "".join(c_bits)
    
    # Mem: WRITE READ
    mem_str = mem_op
    
    # B_bus: 0: mdr, 1: pc, 2: mbr, 3: mbru, 4: sp, 5: lv, 6: cpp, 7: tos, 8: opc
    b_map = {
        'mdr': 0, 'pc': 1, 'mbr': 2, 'mbru': 3, 
        'sp': 4, 'lv': 5, 'cpp': 6, 'tos': 7, 'opc': 8, 'none': 0
    }
    b_val = b_map.get(b_bus_reg, 0)
    b_bus_str = f"{b_val:04b}"
    
    return ula_bits + c_bus_str + mem_str + b_bus_str

def compile_instruction(line):
    parts = line.strip().split()
    if not parts:
        return []
    
    inst = parts[0].upper()
    micros = []
    
    if inst == 'ILOAD':
        x = int(parts[1])
        # 1. H = LV
        # ula: Sd = B (LV). B=LV, ENA=0, ENB=1, F0=0, F1=1
        micros.append(create_microinstruction('00010100', ['h'], '00', 'lv'))
        
        # 2. H = H + 1 (repetido x vezes)
        for _ in range(x):
            # ula: Sd = A + 1. A=H, ENA=1, ENB=0, F0=1, F1=1, INC=1
            micros.append(create_microinstruction('00111001', ['h'], '00', 'none'))
            
        # 3. MAR = H; rd
        # ula: Sd = A. A=H, ENA=1, ENB=0, F0=1, F1=1
        micros.append(create_microinstruction('00111000', ['mar'], '01', 'none'))
        
        # 4. MAR = SP = SP + 1; wr
        # ula: Sd = B + 1. B=SP, ENA=0, ENB=1, F0=1, F1=1, INC=1
        micros.append(create_microinstruction('00110101', ['mar', 'sp'], '10', 'sp'))
        
        # 5. TOS = MDR
        # ula: Sd = B. B=MDR, ENA=0, ENB=1, F0=0, F1=1
        micros.append(create_microinstruction('00010100', ['tos'], '00', 'mdr'))
        
    elif inst == 'DUP':
        # 1. MAR = SP = SP + 1;
        # ula: Sd = B + 1. B=SP, ENA=0, ENB=1, F0=1, F1=1, INC=1
        micros.append(create_microinstruction('00110101', ['mar', 'sp'], '00', 'sp'))
        
        # 2. MDR = TOS; wr
        # ula: Sd = B. B=TOS, ENA=0, ENB=1, F0=0, F1=1
        micros.append(create_microinstruction('00010100', ['mdr'], '10', 'tos'))
        
    elif inst == 'BIPUSH':
        byte_val = parts[1] # ex: '00110011'
        # 1. SP = MAR = SP + 1
        micros.append(create_microinstruction('00110101', ['mar', 'sp'], '00', 'sp'))
        
        # 2. fetch (Instrução especial: xxxxxxxx000000000110000 onde x=byte)
        # WRITE=1, READ=1 (mem='11'), c_bus='000000000', b_bus='0000'
        micros.append(byte_val + '000000000' + '11' + '0000')
        
        # 3. MDR = TOS = H; wr
        # ula: Sd = A. A=H, ENA=1, ENB=0, F0=1, F1=1
        micros.append(create_microinstruction('00111000', ['mdr', 'tos'], '10', 'none'))
        
    return micros

def main():
    etapa3_dir = current_dir
    inst_path = os.path.join(etapa3_dir, 'instruções.txt')
    micros_path = os.path.join(etapa3_dir, 'microinstruções_etapa3_tarefa1.txt')
    
    if not os.path.exists(inst_path):
        print(f"Crie um arquivo {inst_path} com instruções como 'ILOAD 1', 'DUP' ou 'BIPUSH 00110011'.")
        sys.exit(1)
        
    with open(inst_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    all_micros = []
    for line in lines:
        if line.strip():
            all_micros.extend(compile_instruction(line))
            
    with open(micros_path, 'w', encoding='utf-8') as f:
        for m in all_micros:
            f.write(m + "\n")
            
    print(f"Instruções compiladas e salvas em {micros_path}")
    print("Execute main.py para rodar o simulador com essas microinstruções.")

if __name__ == '__main__':
    main()
