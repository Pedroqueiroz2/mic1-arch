import os

def to_bin32(val):
    return f"{(val & 0xFFFFFFFF):032b}"

def fregs(regs):
    lines = []
    order = ["mar", "mdr", "pc", "mbr", "sp", "lv", "cpp", "tos", "opc", "h"]
    for r in order:
        if r == "mbr":
            lines.append(f"{r} = {(regs[r] & 0xFF):08b}")
        else:
            lines.append(f"{r} = {(regs[r] & 0xFFFFFFFF):032b}")
    return "\n".join(lines)


def tarefa1(arquivo_entrada="programa_etapa2_tarefa1.txt", arquivo_saida="saida_etapa2_tarefa1.txt"):
    A = 0x00000001
    B = 0x80000000 

    if os.path.exists(arquivo_entrada):
        with open(arquivo_entrada, 'r') as f:
            instrucoes = [linha.strip() for linha in f if linha.strip()]
    else:
        instrucoes = ["10111100", "01111100", "11111100"]

    log = []
    log.append(f"b = {to_bin32(B)}")
    log.append(f"a = {to_bin32(A)}\n")
    log.append("Start of Program")
    log.append("============================================================")

    PC = 1
    for IR in instrucoes:
        log.append(f"Cycle {PC}\n")
        log.append(f"PC = {PC}")
        log.append(f"IR = {IR}")

        if len(IR) != 8:
            log.append("> Error, invalid instruction length.")
            log.append("============================================================")
            PC += 1
            continue
        
        SLL8, SRA1, F0, F1, ENA, ENB, INVA, INC = (int(x) for x in IR)
        
        if SLL8 == 1 and SRA1 == 1:
            log.append("> Error, invalid control signals.")
            log.append("============================================================")
            PC += 1
            continue

        A_en = A if ENA else 0
        A_in = (~A_en & 0xFFFFFFFF) if INVA else A_en
        B_in = B if ENB else 0

        if F0 == 0 and F1 == 0:
            S = A_in & B_in
            CO = 0
        elif F0 == 0 and F1 == 1:
            S = A_in | B_in
            CO = 0
        elif F0 == 1 and F1 == 0:
            S = (~B_in) & 0xFFFFFFFF
            CO = 0
        elif F0 == 1 and F1 == 1:
            total = A_in + B_in + INC
            S = total & 0xFFFFFFFF
            CO = 1 if total > 0xFFFFFFFF else 0

        if SLL8:
            Sd = (S << 8) & 0xFFFFFFFF
        elif SRA1:
            if S & 0x80000000:
                Sd = (S >> 1) | 0x80000000
            else:
                Sd = S >> 1
        else:
            Sd = S

        N = 1 if (Sd & 0x80000000) else 0
        Z = 1 if Sd == 0 else 0

        log.append(f"b = {to_bin32(B_in)}")
        log.append(f"a = {to_bin32(A_in)}")
        log.append(f"s = {to_bin32(S)}")
        log.append(f"sd = {to_bin32(Sd)}")
        log.append(f"n = {N}")
        log.append(f"z = {Z}")
        log.append(f"co = {CO}")
        log.append("============================================================")
        PC += 1

    log.append(f"Cycle {PC}\n")
    log.append(f"PC = {PC}")
    log.append("> Line is empty, EOP.")
    
    output_text = "\n".join(log)
    with open(arquivo_saida, 'w') as f:
        f.write(output_text)
    
    print(output_text)


def tarefa2(arquivo_prog="programa_etapa2_tarefa2.txt", arquivo_regs="registradores_etapa2_tarefa2.txt", arquivo_saida="saida_etapa2_tarefa2.txt"):
    regs = {
        "mar": 0, "mdr": 0, "pc": 0, "mbr": 0, "sp": 0,
        "lv": 0, "cpp": 0, "tos": 0, "opc": 0, "h": 0
    }
    
    if os.path.exists(arquivo_regs):
        with open(arquivo_regs, 'r') as f:
            for line in f:
                if '=' in line:
                    name, val = line.split('=')
                    regs[name.strip().lower()] = int(val.strip(), 2)

    instrucoes = []
    if os.path.exists(arquivo_prog):
        with open(arquivo_prog, 'r') as f:
            instrucoes = [linha.strip() for linha in f if linha.strip()]
    else:
        instrucoes = [
            "001101000000110000010",
            "001101000000010000011",
            "001111011000000000111"
        ]
    
    log = []
    
    for inst in instrucoes:
        log.append(inst)
    log.append("")
    log.append("=====================================================")
    log.append("> Initial register states")
    log.append(fregs(regs))
    log.append("")
    log.append("=====================================================")
    log.append("Start of program")
    log.append("=====================================================")

    b_bus_map = {
        0: "mdr", 1: "pc", 2: "mbr", 3: "mbru",
        4: "sp", 5: "lv", 6: "cpp", 7: "tos", 8: "opc"
    }
    
    c_bus_names = ["h", "opc", "tos", "cpp", "lv", "sp", "pc", "mdr", "mar"]

    PC = 1
    for i in instrucoes:
        if len(i) != 21:
            continue
        
        ir_alu = i[0:8]
        ir_c = i[8:17]
        ir_b = i[17:21]

        log.append(f"Cycle {PC}")
        log.append(f"ir = {ir_alu} {ir_c[0:5]}{ir_c[5:9]} {ir_b}\n")

        b_id = int(ir_b, 2)
        b_name = b_bus_map.get(b_id, "unknown")
        
        c_active = []
        for j, bit in enumerate(ir_c):
            if bit == '1':
                c_active.append(c_bus_names[j])
        
        log.append(f"b_bus = {b_name}")
        log.append(f"c_bus = {', '.join(c_active)}\n")
        
        log.append("> Registers before instruction")
        log.append(fregs(regs))
        
        if b_name == "mbr":
            val = regs["mbr"]
            B = (val | 0xFFFFFF00) if (val & 0x80) else val
        elif b_name == "mbru":
            B = regs["mbr"]
        elif b_name != "unknown":
            B = regs[b_name]
        else:
            B = 0
        
        A = regs["h"]
        
        SLL8, SRA1, F0, F1, ENA, ENB, INVA, INC = (int(x) for x in ir_alu)
        
        A_en = A if ENA else 0
        A_in = (~A_en & 0xFFFFFFFF) if INVA else A_en
        B_in = B if ENB else 0

        if F0 == 0 and F1 == 0:
            S = A_in & B_in
        elif F0 == 0 and F1 == 1:
            S = A_in | B_in
        elif F0 == 1 and F1 == 0:
            S = (~B_in) & 0xFFFFFFFF
        elif F0 == 1 and F1 == 1:
            S = (A_in + B_in + INC) & 0xFFFFFFFF
        else:
            S = 0
        
        if SLL8 == 1 and SRA1 == 0:
            Sd = (S << 8) & 0xFFFFFFFF
        elif SRA1 == 1 and SLL8 == 0:
            if S & 0x80000000:
                Sd = (S >> 1) | 0x80000000
            else:
                Sd = S >> 1
        else:
            Sd = S

        for c_reg in c_active:
            if c_reg == "mbr":
                regs[c_reg] = Sd & 0xFF
            else:
                regs[c_reg] = Sd

        log.append("\n> Registers after instruction")
        log.append(fregs(regs))
        log.append("=====================================================")
        
        PC += 1
    
    log.append(f"Cycle {PC}")
    log.append("No more lines, EOP.")

    output_text = "\n".join(log)
    with open(arquivo_saida, 'w') as f:
        f.write(output_text)
    
    print(output_text)

if __name__ == "__main__":
    print("--- INICIANDO ETAPA 2: TAREFA 1 ---\n")
    tarefa1()
    
    print("\n\n--- INICIANDO ETAPA 2: TAREFA 2 ---\n")
    tarefa2()