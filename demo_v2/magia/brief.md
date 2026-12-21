# magia_cv32e40px_wrap

26 个模块，10 个作用域。方括号表示位宽，连接按同组线网名去重。

## 模块

- `magia_cv32e40px_wrap` · 参数 COREV_PULP, COREV_CLUSTER, FPU, FPU_ADDMUL_LAT, FPU_OTHERS_LAT, ZFINX, A_EXTENSION, NUM_MHPMCOUNTERS · input ×18 (boot_addr_i[32], mtvec_addr_i[32], dm_halt_addr_i[32], hart_id_i[32]) · output ×14 (instr_addr_o[32], data_addr_o[32], data_wdata_o[32], data_atop_o[6]) · 子模块 cv32e40px_top ×1
- `cv32e40px_top` · 参数 COREV_X_IF, COREV_PULP, COREV_CLUSTER, FPU, FPU_ADDMUL_LAT, FPU_OTHERS_LAT, ZFINX, A_EXTENSION, NUM_MHPMCOUNTERS · input ×26 (boot_addr_i[32], mtvec_addr_i[32], dm_halt_addr_i[32], hart_id_i[32]) · output ×25 (instr_addr_o[32], data_addr_o[32], data_wdata_o[32], data_atop_o[6]) · 子模块 cv32e40px_core ×1
- `cv32e40px_core` · 参数 COREV_X_IF, COREV_PULP, COREV_CLUSTER, FPU, FPU_ADDMUL_LAT, FPU_OTHERS_LAT, ZFINX, A_EXTENSION, NUM_MHPMCOUNTERS, PULP_SECURE, N_PMP_ENTRIES, USE_PMP, DEBUG_TRIGGER_EN, PULP_OBI, N_HWLP, APU · input ×30 (boot_addr_i[32], mtvec_addr_i[32], dm_halt_addr_i[32], hart_id_i[32]) · output ×30 (instr_addr_o[32], data_addr_o[32], data_wdata_o[32], apu_flags_o[15]) · 子模块 cv32e40px_sleep_unit ×1, cv32e40px_if_stage ×1, cv32e40px_id_stage ×1, cv32e40px_ex_stage ×1, cv32e40px_load_store_unit ×1, cv32e40px_cs_registers ×1
- `cv32e40px_cs_registers` · 参数 N_HWLP, APU, A_EXTENSION, FPU, ZFINX, PULP_SECURE, USE_PMP, N_PMP_ENTRIES, NUM_MHPMCOUNTERS, COREV_PULP, COREV_CLUSTER, DEBUG_TRIGGER_EN, NUM_HPM_EVENTS, MTVEC_MODE, MAX_N_PMP_ENTRIES, MAX_N_PMP_CFG, N_PMP_CFG, MSTATUS_UIE_BIT, MSTATUS_SIE_BIT, MSTATUS_MIE_BIT, MSTATUS_UPIE_BIT, MSTATUS_SPIE_BIT, MSTATUS_MPIE_BIT, MSTATUS_SPP_BIT, MSTATUS_MPP_BIT_LOW, MSTATUS_MPP_BIT_HIGH, MSTATUS_FS_BIT_LOW, MSTATUS_FS_BIT_HIGH, MSTATUS_MPRV_BIT, MSTATUS_SD_BIT, MXL, MISA_VALUE, PULP_PERF_COUNTERS · input ×45 (hart_id_i[32], mtvec_addr_i[32], csr_wdata_i[32], mip_i[32]) · output ×22 (csr_rdata_o[32], mie_bypass_o[32], mepc_o[32], uepc_o[32])
- `cv32e40px_ex_stage` · 参数 COREV_PULP, FPU, APU_NARGS_CPU, APU_WOP_CPU, APU_NDSFLAGS_CPU, APU_NUSFLAGS_CPU · input ×66 (alu_operand_a_i[32], alu_operand_b_i[32], alu_operand_c_i[32], mult_operand_a_i[32]) · output ×30 (x_mem_result_rdata_o[32], result_fw_to_x_o[32], regfile_wdata_wb_o[32], regfile_alu_wdata_fw_o[32]) · 子模块 cv32e40px_alu ×1, cv32e40px_mult ×1
- `cv32e40px_if_stage` · 参数 COREV_X_IF, COREV_PULP, PULP_OBI, PULP_SECURE, FPU, ZFINX · input ×32 (boot_addr_i[32], dm_exception_addr_i[32], dm_halt_addr_i[32], instr_rdata_i[32]) · output ×14 (instr_addr_o[32], instr_rdata_id_o[32], pc_if_o[32], pc_id_o[32]) · 子模块 cv32e40px_prefetch_buffer ×1, cv32e40px_aligner ×1, cv32e40px_compressed_decoder ×1
- `cv32e40px_load_store_unit` · 参数 PULP_OBI, DEPTH · input ×19 (data_rdata_i[32], data_wdata_ex_i[32], operand_a_ex_i[32], operand_b_ex_i[32]) · output ×13 (data_addr_o[32], data_wdata_o[32], data_rdata_ex_o[32], data_atop_o[6]) · 子模块 cv32e40px_obi_interface ×1
- `cv32e40px_sleep_unit` · 参数 COREV_CLUSTER · input ×13 (clk_ungated_i[1], rst_n[1], scan_cg_en_i[1], fetch_enable_i[1]) · output ×3 (clk_gated_o[1], core_sleep_o[1], fetch_enable_o[1]) · 子模块 cv32e40px_clock_gate ×1
- `cv32e40px_id_stage__CB0` · 参数 COREV_X_IF, COREV_PULP, COREV_CLUSTER, N_HWLP, N_HWLP_BITS, PULP_SECURE, USE_PMP, A_EXTENSION, APU, FPU, FPU_ADDMUL_LAT, FPU_OTHERS_LAT, ZFINX, APU_NARGS_CPU, APU_WOP_CPU, APU_NDSFLAGS_CPU, APU_NUSFLAGS_CPU, DEBUG_TRIGGER_EN, REG_S1_MSB, REG_S1_LSB, REG_S2_MSB, REG_S2_LSB, REG_S4_MSB, REG_S4_LSB, REG_D_MSB, REG_D_LSB, REGFILE_NUM_READ_PORTS · input ×53 (instr_rdata_i[32], pc_id_i[32], result_fw_to_x_i[32], irq_i[32]) · output ×119 (jump_target_o[32], pc_ex_o[32], alu_operand_a_ex_o[32], alu_operand_b_ex_o[32]) · 子模块 cv32e40px_register_file ×1, cv32e40px_decoder ×1, cv32e40px_controller ×1, cv32e40px_int_controller ×1
- `cv32e40px_clock_gate` · input ×3 (clk_i[1], en_i[1], scan_cg_en_i[1]) · output ×1 (clk_o[1])
- `cv32e40px_aligner` · input ×9 (fetch_rdata_i[32], branch_addr_i[32], hwlp_addr_i[32], clk[1]) · output ×4 (instr_aligned_o[32], pc_o[32], aligner_ready_o[1], instr_valid_o[1])
- `cv32e40px_alu` · input ×15 (operand_a_i[32], operand_b_i[32], operand_c_i[32], bmask_a_i[5]) · output ×3 (result_o[32], comparison_result_o[1], ready_o[1]) · 子模块 cv32e40px_popcnt ×1, cv32e40px_ff_one ×1, cv32e40px_alu_div ×1
- `cv32e40px_compressed_decoder` · 参数 FPU, ZFINX · input ×1 (instr_i[32]) · output ×3 (instr_o[32], is_compressed_o[1], illegal_instr_o[1])
- `cv32e40px_controller` · 参数 COREV_CLUSTER, COREV_PULP, FPU · input ×64 (pc_id_i[32], regfile_alu_waddr_id_i[6], regfile_waddr_ex_i[6], irq_id_ctrl_i[5]) · output ×46 (hwlp_targ_addr_o[32], csr_cause_o[6], irq_id_o[5], exc_cause_o[5])
- `cv32e40px_int_controller` · 参数 PULP_SECURE · input ×8 (irq_i[32], mie_bypass_i[32], clk[1], rst_n[1]) · output ×5 (mip_o[32], irq_id_ctrl_o[5], irq_req_ctrl_o[1], irq_sec_ctrl_o[1])
- `cv32e40px_mult` · input ×18 (op_a_i[32], op_b_i[32], op_c_i[32], dot_op_a_i[32]) · output ×4 (result_o[32], multicycle_o[1], mulh_active_o[1], ready_o[1])
- `cv32e40px_prefetch_buffer__C0` · 参数 PULP_OBI, COREV_PULP, FIFO_DEPTH, FIFO_ADDR_DEPTH · input ×13 (branch_addr_i[32], hwlp_target_i[32], instr_rdata_i[32], clk[1]) · output ×5 (fetch_rdata_o[32], instr_addr_o[32], fetch_valid_o[1], instr_req_o[1]) · 子模块 cv32e40px_prefetch_controller ×1, cv32e40px_fifo ×1, cv32e40px_obi_interface ×1
- `cv32e40px_register_file__A6` · 参数 ADDR_WIDTH, DATA_WIDTH, FPU, ZFINX, COREV_X_IF, X_DUALREAD, NUM_WORDS, NUM_FP_WORDS, NUM_TOT_WORDS · input ×13 (wdata_a_i[32], wdata_b_i[32], raddr_a_i[6], raddr_b_i[6]) · output ×3 (rdata_a_o[?], rdata_b_o[?], rdata_c_o[?])
- `cv32e40px_decoder__C0` · 参数 COREV_PULP, COREV_CLUSTER, A_EXTENSION, FPU, FPU_ADDMUL_LAT, FPU_OTHERS_LAT, ZFINX, PULP_SECURE, USE_PMP, APU_WOP_CPU, DEBUG_TRIGGER_EN · input ×9 (instr_rdata_i[32], mcounteren_i[32], frm_i[3], deassert_we_i[1]) · output ×72 (apu_op_o[6], atop_o[6], imm_b_mux_sel_o[4], alu_op_a_mux_sel_o[3])
- `cv32e40px_alu_div` · 参数 C_WIDTH, C_LOG_WIDTH · input ×10 (OpA_DI[32], OpB_DI[32], OpBShift_DI[6], OpCode_SI[2]) · output ×2 (Res_DO[32], OutVld_SO[1])
- `cv32e40px_ff_one` · 参数 LEN, NUM_LEVELS · input ×1 (in_i[32]) · output ×2 (first_one_o[5], no_ones_o[1])
- `cv32e40px_obi_interface` · 参数 TRANS_STABLE · input ×12 (trans_addr_i[32], trans_wdata_i[32], obi_rdata_i[32], trans_atop_i[6]) · output ×10 (resp_rdata_o[32], obi_addr_o[32], obi_wdata_o[32], obi_atop_o[6])
- `cv32e40px_popcnt` · input ×1 (in_i[32]) · output ×1 (result_o[6])
- `cv32e40px_obi_interface__T1` · 参数 TRANS_STABLE · input ×12 (trans_addr_i[32], trans_wdata_i[32], obi_rdata_i[32], trans_atop_i[6]) · output ×10 (resp_rdata_o[32], obi_addr_o[32], obi_wdata_o[32], obi_atop_o[6])
- `cv32e40px_prefetch_controller__pi1` · 参数 PULP_OBI, COREV_PULP, DEPTH, FIFO_ADDR_DEPTH · input ×12 (branch_addr_i[32], hwlp_target_i[32], fifo_cnt_i[2], clk[1]) · output ×8 (trans_addr_o[32], busy_o[1], trans_valid_o[1], fetch_valid_o[1])
- `cv32e40px_fifo__DB2` · 参数 FALL_THROUGH, DATA_WIDTH, DEPTH, ADDR_DEPTH, FIFO_DEPTH · input ×8 (data_i[32], clk_i[1], rst_ni[1], flush_i[1]) · output ×4 (data_o[32], cnt_o[2], full_o[1], empty_o[1])

## magia_cv32e40px_wrap 连接

- boundary → cv32e40px_top (18) · boot_addr_i[32], data_rdata_i[32], dm_exception_addr_i[32]
- cv32e40px_top → cv32e40px_top (1) · core_data_gnt[6]
- cv32e40px_top → boundary (14) · data_addr_o[32], data_wdata_o[32], instr_addr_o[32]

## cv32e40px_top 连接

- boundary → cv32e40px_core (26) · boot_addr_i[32], data_rdata_i[32], dm_exception_addr_i[32]
- cv32e40px_core → boundary (25) · data_addr_o[32], data_wdata_o[32], instr_addr_o[32]

## cv32e40px_core 连接

- cv32e40px_id_stage → cv32e40px_ex_stage (49) · alu_operand_a_ex[32], alu_operand_b_ex[32], alu_operand_c_ex[32]
- cv32e40px_id_stage → cv32e40px_load_store_unit (12) · alu_operand_a_ex[32], alu_operand_b_ex[32], alu_operand_c_ex[32]
- cv32e40px_ex_stage → boundary (5) · x_mem_result_o[32], apu_op_o[6], apu_busy_o[1]
- cv32e40px_ex_stage → cv32e40px_sleep_unit (1) · apu_busy_o[1]
- cv32e40px_ex_stage → cv32e40px_id_stage (18) · regfile_alu_wdata_fw[32], regfile_wdata[32], result_fw_to_x[32]
- boundary → cv32e40px_ex_stage (7) · apu_result_i[32], x_result_i[32], apu_flags_i[5]
- cv32e40px_id_stage → boundary (15) · apu_flags_o[15], irq_id_o[5], debug_halted_o[1]
- boundary → cv32e40px_if_stage (8) · boot_addr_i[32], dm_exception_addr_i[32], dm_halt_addr_i[32]
- cv32e40px_id_stage → cv32e40px_if_stage (14) · hwlp_target[32], jump_target_id[32], m_exc_vec_pc_mux_id[5]
- cv32e40px_sleep_unit → cv32e40px_if_stage (1) · clk[1]
- cv32e40px_sleep_unit → cv32e40px_id_stage (2) · fetch_enable[1], clk[1]
- cv32e40px_sleep_unit → cv32e40px_ex_stage (1) · clk[1]
- cv32e40px_sleep_unit → cv32e40px_load_store_unit (1) · clk[1]
- cv32e40px_sleep_unit → cv32e40px_cs_registers (1) · clk[1]
- boundary → cv32e40px_sleep_unit (5) · fetch_enable_i[1], pulp_clock_en_i[1], scan_cg_en_i[1]
- boundary → cv32e40px_id_stage (11) · irq_i[32], debug_req_i[1], scan_cg_en_i[1]
- cv32e40px_sleep_unit → boundary (1) · core_sleep_o[1]
- cv32e40px_id_stage → cv32e40px_cs_registers (32) · csr_addr[32], csr_wdata[32], mip[32]
- cv32e40px_if_stage → cv32e40px_cs_registers (3) · pc_id[32], pc_if[32], csr_mtvec_init[1]
- cv32e40px_cs_registers → cv32e40px_ex_stage (1) · csr_rdata[32]
- cv32e40px_id_stage → cv32e40px_sleep_unit (3) · ctrl_busy[1], debug_p_elw_no_sleep[1], wake_from_sleep[1]
- cv32e40px_cs_registers → cv32e40px_id_stage (11) · mcounteren[32], mie_bypass[32], frm_csr[3]
- cv32e40px_load_store_unit → boundary (4) · data_wdata_o[32], data_atop_o[6], data_be_o[4]
- cv32e40px_load_store_unit → cv32e40px_id_stage (2) · data_misaligned[1], lsu_ready_wb[1]
- cv32e40px_load_store_unit → cv32e40px_ex_stage (4) · lsu_rdata[32], data_misaligned[1], lsu_ready_ex[1]
- boundary → cv32e40px_load_store_unit (3) · data_rdata_i[32], data_rvalid_i[1], rst_ni[1]
- cv32e40px_cs_registers → cv32e40px_if_stage (7) · depc[32], mepc[32], uepc[32]
- cv32e40px_ex_stage → cv32e40px_cs_registers (5) · fflags_csr[5], fflags_we[1], perf_apu_cont[1]
- boundary → cv32e40px_cs_registers (3) · hart_id_i[32], mtvec_addr_i[32], rst_ni[1]
- cv32e40px_if_stage → cv32e40px_sleep_unit (1) · if_busy[1]
- cv32e40px_if_stage → cv32e40px_id_stage (7) · instr_rdata_id[32], pc_id[32], illegal_c_insn_id[1]
- cv32e40px_ex_stage → cv32e40px_if_stage (1) · jump_target_ex[32]
- cv32e40px_load_store_unit → cv32e40px_sleep_unit (3) · lsu_busy[1], p_elw_finish[1], p_elw_start[1]
- cv32e40px_if_stage → boundary (2) · x_compressed_valid_o[1], x_compressed_req_o[?]

## cv32e40px_ex_stage 连接

- boundary → cv32e40px_alu (15) · alu_operand_a_i[32], alu_operand_b_i[32], alu_operand_c_i[32]
- cv32e40px_alu → boundary (3) · branch_decision_o[1], ex_ready_o[1], ex_valid_o[1]
- boundary → cv32e40px_mult (18) · mult_dot_op_a_i[32], mult_dot_op_b_i[32], mult_dot_op_c_i[32]
- cv32e40px_alu → cv32e40px_alu (1) · ex_ready_o[1]
- cv32e40px_alu → cv32e40px_mult (1) · ex_ready_o[1]
- cv32e40px_mult → boundary (3) · ex_ready_o[1], ex_valid_o[1], mult_multicycle_o[1]
- cv32e40px_mult → cv32e40px_alu (1) · ex_ready_o[1]
- cv32e40px_mult → cv32e40px_mult (1) · ex_ready_o[1]
- boundary → boundary (4) · jump_target_o[32], x_mem_result_rdata_o[32], ex_ready_o[1]

## cv32e40px_if_stage 连接

- boundary → cv32e40px_prefetch_buffer (10) · hwlp_target_i[32], instr_rdata_i[32], hwlp_jump_i[1]
- boundary → cv32e40px_aligner (5) · hwlp_target_i[32], hwlp_jump_i[1], if_valid[1]
- boundary → boundary (1) · csr_mtvec_init_o[4]
- cv32e40px_prefetch_buffer → cv32e40px_aligner (3) · fetch_rdata[32], fetch_valid[1], if_valid[1]
- cv32e40px_prefetch_buffer → boundary (4) · instr_addr_o[32], if_busy_o[1], instr_req_o[1]
- cv32e40px_aligner → cv32e40px_compressed_decoder (1) · instr_aligned[32]
- cv32e40px_aligner → boundary (1) · pc_if_o[32]

## cv32e40px_load_store_unit 连接

- boundary → cv32e40px_obi_interface (9) · data_rdata_i[32], trans_addr[32], trans_atop[6]
- cv32e40px_obi_interface → boundary (10) · data_addr_o[32], data_wdata_o[32], data_atop_o[6]
- boundary → boundary (3) · lsu_ready_ex_o[1], p_elw_finish_o[1], p_elw_start_o[1]

## cv32e40px_sleep_unit 连接

- cv32e40px_clock_gate → boundary (1) · clk_gated_o[1]
- boundary → cv32e40px_clock_gate (2) · clk_ungated_i[1], scan_cg_en_i[1]

## cv32e40px_id_stage__CB0 连接

- cv32e40px_decoder → cv32e40px_controller (28) · ctrl_transfer_insn_in_dec_o[2], ctrl_transfer_insn_in_id[2], apu_en[1]
- cv32e40px_controller → boundary (35) · hwlp_target_o[32], csr_cause_o[6], exc_cause_o[5]
- boundary → cv32e40px_controller (35) · pc_id_i[32], reg_d_alu_is_reg_a_id[32], reg_d_alu_is_reg_b_id[32]
- cv32e40px_decoder → boundary (4) · ctrl_transfer_insn_in_dec_o[2], clear_instr_valid_o[1], id_ready_o[1]
- boundary → boundary (3) · clear_instr_valid_o[1], id_ready_o[1], id_valid_o[1]
- boundary → cv32e40px_register_file (12) · regfile_addr_ra_id[32], regfile_addr_rb_id[32], regfile_alu_wdata_fw_i[32]
- boundary → cv32e40px_int_controller (8) · irq_i[32], mie_bypass_i[32], irq_sec_i[1]
- boundary → cv32e40px_decoder (6) · instr[32], mcounteren_i[32], frm_i[3]
- cv32e40px_controller → cv32e40px_decoder (3) · deassert_we[1], debug_mode_o[1], debug_wfi_no_sleep[1]
- cv32e40px_controller → cv32e40px_controller (2) · id_ready_o[1], id_valid_o[1]
- cv32e40px_int_controller → cv32e40px_controller (4) · irq_id_ctrl[5], irq_req_ctrl[1], irq_sec_ctrl[1]
- cv32e40px_int_controller → boundary (1) · mip_o[32]
- cv32e40px_decoder → cv32e40px_register_file (2) · regfile_addr_ra_id[1], regfile_addr_rb_id[1]

## cv32e40px_alu 连接

- boundary → cv32e40px_alu_div (8) · div_op_a_signed[32], div_shift[32], operand_b_i[32]
- cv32e40px_popcnt → cv32e40px_alu_div (1) · cnt_result[6]
- cv32e40px_ff_one → cv32e40px_alu_div (1) · div_shift[5]
- boundary → cv32e40px_popcnt (1) · operand_a_i[32]
- cv32e40px_alu_div → boundary (1) · ready_o[1]

## cv32e40px_prefetch_buffer__C0 连接

- boundary → cv32e40px_prefetch_controller (8) · branch_addr_i[32], hwlp_target_i[32], branch_i[1]
- cv32e40px_prefetch_controller → boundary (2) · busy_o[1], fetch_valid_o[1]
- boundary → cv32e40px_fifo (2) · clk[1], rst_n[1]
- boundary → cv32e40px_obi_interface (6) · instr_rdata_i[32], instr_err_i[1], instr_gnt_i[1]
- cv32e40px_fifo → boundary (1) · fetch_rdata_o[32]
- cv32e40px_obi_interface → boundary (3) · fetch_rdata_o[32], instr_addr_o[32], instr_req_o[1]
- cv32e40px_fifo → cv32e40px_prefetch_controller (2) · fifo_cnt[2], fifo_empty[1]
- cv32e40px_prefetch_controller → cv32e40px_fifo (4) · fifo_flush[1], fifo_flush_but_first[1], fifo_pop[1]
- cv32e40px_obi_interface → cv32e40px_fifo (1) · resp_rdata[32]
- cv32e40px_obi_interface → cv32e40px_prefetch_controller (2) · resp_valid[1], trans_ready[1]
- cv32e40px_prefetch_controller → cv32e40px_obi_interface (2) · trans_addr[32], trans_valid[1]

## 提示

- 可能省略的时钟/复位信号：clk, clk_i, clk_o, rst_n, rst_ni, x_control_illegal_reset_o

## 解析警告

- 作用域 'cv32e40px_core' 中线网 'x_mem_result_o' 存在多驱动端（3 个），请检查 RTL。
