import os
import sys

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:sys.path.insert(0, current_dir)

try:
    from ula import Ula
    from instruction import InstructionRegister
    from logger import Logger
    from loader import Registers, Memory, load_instructions
except ImportError as e:
    print(f"[Erro] Falta de arquivos: {e}")
    sys.exit(1)

def main():
    etapa3_dir = os.path.dirname(os.path.dirname(current_dir)) # vai para Etapa_3
    
    prog_path = os.path.join(current_dir, 'microinstruções_etapa3_tarefa1.txt')
    reg_path = os.path.join(current_dir, 'registradores_etapa3_tarefa1.txt')
    dados_path = os.path.join(current_dir, 'dados_etapa3_tarefa1.txt')
    log_path = os.path.join(etapa3_dir, 'saida', 'saída_simulador.txt')
    
    if not os.path.exists(prog_path) or not os.path.exists(reg_path) or not os.path.exists(dados_path):
        print("[Erro] Certifique-se de que os arquivos de texto estao na pasta correta.")
        sys.exit(1)

    ula = Ula()
    ir = InstructionRegister()
    regs = Registers()
    memory = Memory(size=16)
    
    logger = Logger(log_path)
    regs.load_from_file(reg_path)
    memory.load_from_file(dados_path)
    
    try:
        instructions = load_instructions(prog_path)
    except Exception as e:
        print(f"Erro ao carregar instruções: {e}")
        sys.exit(1)

    logger.log_initial_state(memory, regs)

    for idx, line in enumerate(instructions, start=1):
        ir.update(line)
        signals = ir.get_signals()
        
        logger.log_cycle_start(idx, line, signals)
        logger.log_state_before(regs)
        
        if signals['mem_wr'] == 1 and signals['mem_rd'] == 1:
            byte_val = int(line[:8], 2)
            regs.mbr = byte_val
            regs.h = byte_val
        else:
            # 1. Definir o valor de B
            b_val = 0
            if signals['b_bus'] != 'none':
                if signals['b_bus'] == 'mbr':
                    raw_mbr = regs.mbr & 0xFF
                    b_val = (raw_mbr - 256) if (raw_mbr & 0x80) else raw_mbr
                elif signals['b_bus'] == 'mbru':
                    b_val = regs.mbr & 0xFF
                else:
                    val = getattr(regs, signals['b_bus'])
                    b_val = (val - 0x100000000) if (val & 0x80000000) else val
            
            # A é sempre H
            a_val = regs.h
            if a_val & 0x80000000:
                a_val -= 0x100000000
                
            # 2. Computar ULA
            sd_out = ula.compute(a_val, b_val, signals)
            
            sd_out_masked = sd_out & 0xFFFFFFFF
            sd_out_final = (sd_out_masked - 0x100000000) if (sd_out_masked & 0x80000000) else sd_out_masked

            # 3. Escrever nos registradores (Barramento C)
            for reg_dest in signals['c_bus']:
                if hasattr(regs, reg_dest):
                    setattr(regs, reg_dest, sd_out_final)
                    
            # 4. Operações de Memória
            if signals['mem_wr'] == 1:
                memory.write(regs.mar, regs.mdr)
                
            if signals['mem_rd'] == 1:
                regs.mdr = memory.read(regs.mar)
            
        logger.log_state_after(regs, memory)

    logger.log_eop(len(instructions) + 1)
    print(f"Simulação concluída. Log gerado em: {log_path}")

if __name__ == "__main__":
    main()