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

def carregar_memoria(arquivo_dados):
    memoria = []
    if os.path.exists(arquivo_dados):
        with open(arquivo_dados, 'r') as f:
            for linha in f:
                linha = linha.strip()
                if linha:
                    memoria.append(int(linha, 2))
    return memoria

def fmem(memoria):
    return "\n".join(to_bin32(v) for v in memoria)


def etapa3_tarefa1(arquivo_prog="./etapa3/microinstruções_etapa3_tarefa1.txt",
                    arquivo_regs="./etapa3/registradores_etapa3_tarefa1.txt",
                    arquivo_dados="./etapa3/dados_etapa3_tarefa1.txt",
                    arquivo_saida="saída_etapa3_tarefa1.txt"):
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

    memoria = carregar_memoria(arquivo_dados)

    instrucoes = []
    if os.path.exists(arquivo_prog):
        with open(arquivo_prog, 'r') as f:
            instrucoes = [linha.strip() for linha in f if linha.strip()]

    log = []
    #log.append(f"b = {to_bin32(B)}")
    #log.append(f"a = {to_bin32(A)}\n")
    log.append("Start of Program")
    log.append("============================================================")

    PC = 1
    for IR in instrucoes:
        log.append(f"Cycle {PC}\n")
        log.append(f"PC = {PC}")
        log.append(f"IR = {IR}")
        if len(IR) != 23:
            continue

        log.append(f"Cycle {PC}")
        regs_antes = dict(regs)

        ir_alu = IR[0:8]
        ir_c = IR[8:17]
        ir_mem = IR[17:19]
        ir_b = IR[19:23]

        write_bit = int(ir_mem[0])
        read_bit = int(ir_mem[1])

        b_bus_map = {
            0: "mdr", 1: "pc", 2: "mbr", 3: "mbru",
            4: "sp", 5: "lv", 6: "cpp", 7: "tos", 8: "opc"
        }
        c_bus_names = ["h", "opc", "tos", "cpp", "lv", "sp", "pc", "mdr", "mar"]

        b_id = int(ir_b, 2)
        b_name = b_bus_map.get(b_id, "unknown")

        c_active = []
        for j, bit in enumerate(ir_c):
            if bit == '1':
                c_active.append(c_bus_names[j])

        ir_formatado = f"{ir_alu} {ir_c[0:5]}{ir_c[5:9]} {ir_mem} {ir_b}"

        if write_bit == 1 and read_bit == 1:
            regs["mbr"] = int(ir_alu, 2) & 0xFF
            regs["h"] = regs["mbr"] & 0xFF
            info = {"ir": ir_formatado, "b": b_name, "c": c_active, "mem_op": "fetch"}
            return regs, memoria, info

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

        mem_op = None
        endereco = regs["mar"] & 0xFFFFFFFF

        if write_bit == 1:
            while len(memoria) <= endereco:
                memoria.append(0)
            memoria[endereco] = regs["mdr"] & 0xFFFFFFFF
            mem_op = "write"
        elif read_bit == 1:
            while len(memoria) <= endereco:
                memoria.append(0)
            regs["mdr"] = memoria[endereco] & 0xFFFFFFFF
            mem_op = "read"

        info = {"ir": ir_formatado, "b": b_name, "c": c_active, "mem_op": mem_op}

        log.append(f"b = {to_bin32(B_in)}")
        log.append(f"a = {to_bin32(A_in)}")
        log.append(f"s = {to_bin32(S)}")
        log.append(f"sd = {to_bin32(Sd)}")
        #log.append(f"n = {N}")
        #log.append(f"z = {Z}")
        #log.append(f"co = {CO}")
        log.append("============================================================")

        PC += 1

    log.append(f"Cycle {PC}\n")
    log.append(f"PC = {PC}")
    log.append("> Line is empty, EOP.")

    output_text = "\n".join(log)
    with open(arquivo_saida, 'w') as f:
        f.write(output_text)

    print(output_text)


if __name__ == "__main__":
    etapa3_tarefa1()
