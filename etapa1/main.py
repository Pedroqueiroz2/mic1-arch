import os

def to_bin32(val):
    return f"{val:032b}"

def etapa1(arquivo_entrada="programa_etapa1.txt", arquivo_saida="saida_etapa1.txt"):
    A = 0xFFFFFFFF
    B = 0x00000001

    instrucoes = []

    if os.path.exists(arquivo_entrada):
        with open(arquivo_entrada, 'r') as f:
            instrucoes = [linha.strip() for linha in f if linha.strip()]
    else:
        print(f"Aviso: '{arquivo_entrada}' não encontrado. Usando instruções padrão.\n")
        raise ValueError("Arquivo de instruções não encontrado.")

    log_lines = []
    
    log_lines.append(f"b = {to_bin32(B)}")
    log_lines.append(f"a = {to_bin32(A)}\n")
    log_lines.append("Start of Program")
    log_lines.append("=" * 60)

    PC = 1
    for i in instrucoes:
        if len(i) != 6:
            continue
        F0 = int(i[0])
        F1 = int(i[1])
        ENA = int(i[2])
        ENB = int(i[3])
        INVA = int(i[4])
        INC = int(i[5])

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

        log_lines.append(f"Cycle {PC}\n")
        log_lines.append(f"Pc = {PC}")
        log_lines.append(f"Ir = {i}")
        log_lines.append(f"B = {to_bin32(B_in)}")
        log_lines.append(f"A = {to_bin32(A_in)}")
        log_lines.append(f"S = {to_bin32(S)}")
        log_lines.append(f"Co = {CO}")
        log_lines.append("=" * 60)

        PC += 1

    log_lines.append(f"Cycle {PC}\n")
    log_lines.append(f"PC = {PC}")
    log_lines.append("> Line is empty, EOP.")

    output_text = "\n".join(log_lines)

    with open(arquivo_saida, 'w') as f:
        f.write(output_text)

    print(output_text)

if __name__ == "__main__":
    etapa1()