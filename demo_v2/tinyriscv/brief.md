# tinyriscv_soc_top

29 个模块，7 个作用域。方括号表示位宽，连接按同组线网名去重。

## 模块

- `tinyriscv_soc_top` · input ×8 (clk[1], rst[1], uart_debug_pin[1], uart_rx_pin[1]) · output ×8 (over[1], succ[1], halted_ind[1], uart_tx_pin[1]) · inout ×1 (gpio[2]) · 子模块 tinyriscv ×1, rom ×1, ram ×1, timer ×1, uart ×1, gpio ×1, spi ×1, rib ×1, uart_debug ×1, jtag_top ×1
- `rib` · 参数 slave_0, slave_1, slave_2, slave_3, slave_4, slave_5, grant0, grant1, grant2, grant3 · input ×24 (m0_addr_i[32], m0_data_i[32], m1_addr_i[32], m1_data_i[32]) · output ×23 (m0_data_o[32], m1_data_o[32], m2_data_o[32], m3_data_o[32])
- `tinyriscv` · input ×11 (rib_ex_data_i[32], rib_pc_data_i[32], jtag_reg_data_i[32], int_i[8]) · output ×6 (rib_ex_addr_o[32], rib_ex_data_o[32], rib_pc_addr_o[32], jtag_reg_data_o[32]) · 子模块 pc_reg ×1, ctrl ×1, regs ×1, csr_reg ×1, if_id ×1, id ×1, id_ex ×1, ex ×1, div ×1, clint ×1
- `jtag_top` · 参数 DMI_ADDR_BITS, DMI_DATA_BITS, DMI_OP_BITS, DM_RESP_BITS, DTM_REQ_BITS · input ×7 (reg_rdata_i[32], mem_rdata_i[32], clk[1], jtag_rst_n[1]) · output ×10 (reg_wdata_o[32], mem_addr_o[32], mem_wdata_o[32], reg_addr_o[5]) · 子模块 jtag_driver ×1, jtag_dm ×1
- `uart_debug` · 参数 S_IDLE, S_INIT_UART_BAUD, S_CLEAR_UART_RX_OVER_FLAG, S_WAIT_BYTE, S_WAIT_BYTE2, S_GET_BYTE, S_REC_FIRST_PACKET, S_REC_REMAIN_PACKET, S_SEND_ACK, S_SEND_NAK, S_CRC_START, S_CRC_CALC, S_CRC_END, S_WRITE_MEM · input ×4 (mem_rdata_i[32], clk[1], rst[1], debug_en_i[1]) · output ×4 (mem_addr_o[32], mem_wdata_o[32], req_o[1], mem_we_o[1])
- `gpio` · 参数 GPIO_CTRL, GPIO_DATA · input ×6 (addr_i[32], data_i[32], io_pin_i[2], clk[1]) · output ×3 (data_o[32], reg_ctrl[32], reg_data[32])
- `ram` · input ×5 (addr_i[32], data_i[32], clk[1], rst[1]) · output ×1 (data_o[32])
- `rom` · input ×5 (addr_i[32], data_i[32], clk[1], rst[1]) · output ×1 (data_o[32])
- `spi` · 参数 SPI_CTRL, SPI_DATA, SPI_STATUS · input ×6 (data_i[32], addr_i[32], clk[1], rst[1]) · output ×4 (data_o[32], spi_mosi[1], spi_ss[1], spi_clk[1])
- `timer` · 参数 REG_CTRL, REG_COUNT, REG_VALUE · input ×5 (data_i[32], addr_i[32], clk[1], rst[1]) · output ×2 (data_o[32], int_sig_o[1])
- `uart` · 参数 BAUD_115200, S_IDLE, S_START, S_SEND_BYTE, S_STOP, UART_CTRL, UART_STATUS, UART_BAUD, UART_TXDATA, UART_RXDATA · input ×6 (addr_i[32], data_i[32], clk[1], rst[1]) · output ×2 (data_o[32], tx_pin[1])
- `clint` · 参数 S_INT_IDLE, S_INT_SYNC_ASSERT, S_INT_ASYNC_ASSERT, S_INT_MRET, S_CSR_IDLE, S_CSR_MSTATUS, S_CSR_MEPC, S_CSR_MSTATUS_MRET, S_CSR_MCAUSE · input ×14 (inst_i[32], inst_addr_i[32], jump_addr_i[32], data_i[32]) · output ×7 (waddr_o[32], raddr_o[32], data_o[32], int_addr_o[32])
- `csr_reg` · input ×10 (raddr_i[32], waddr_i[32], data_i[32], clint_raddr_i[32]) · output ×6 (clint_data_o[32], clint_csr_mtvec[32], clint_csr_mepc[32], clint_csr_mstatus[32])
- `ctrl` · input ×7 (jump_addr_i[32], rst[1], jump_flag_i[1], hold_flag_ex_i[1]) · output ×3 (jump_addr_o[32], hold_flag_o[3], jump_flag_o[1])
- `div` · 参数 STATE_IDLE, STATE_START, STATE_CALC, STATE_END · input ×7 (dividend_i[32], divisor_i[32], reg_waddr_i[5], op_i[3]) · output ×4 (result_o[32], reg_waddr_o[5], ready_o[1], busy_o[1])
- `ex` · input ×21 (inst_i[32], inst_addr_i[32], reg1_rdata_i[32], reg2_rdata_i[32]) · output ×19 (mem_wdata_o[32], mem_raddr_o[32], mem_waddr_o[32], reg_wdata_o[32])
- `id` · input ×7 (inst_i[32], inst_addr_i[32], reg1_rdata_i[32], reg2_rdata_i[32]) · output ×16 (csr_raddr_o[32], op1_o[32], op2_o[32], op1_jump_o[32])
- `id_ex` · input ×16 (inst_i[32], inst_addr_i[32], reg1_rdata_i[32], reg2_rdata_i[32]) · output ×13 (op1_o[32], op2_o[32], op1_jump_o[32], op2_jump_o[32]) · 子模块 gen_pipe_dff ×13
- `if_id` · input ×6 (inst_i[32], inst_addr_i[32], int_flag_i[8], hold_flag_i[3]) · output ×3 (inst_o[32], inst_addr_o[32], int_flag_o[8]) · 子模块 gen_pipe_dff ×3
- `pc_reg` · input ×6 (jump_addr_i[32], hold_flag_i[3], clk[1], rst[1]) · output ×1 (pc_o[32])
- `regs` · input ×10 (wdata_i[32], jtag_data_i[32], waddr_i[5], jtag_addr_i[5]) · output ×3 (rdata1_o[32], rdata2_o[32], jtag_data_o[32])
- `jtag_dm` · 参数 DMI_ADDR_BITS, DMI_DATA_BITS, DMI_OP_BITS, DM_RESP_BITS, DTM_REQ_BITS, SHIFT_REG_BITS, DCSR, DMSTATUS, DMCONTROL, HARTINFO, ABSTRACTCS, DATA0, SBCS, SBADDRESS0, SBDATA0, COMMAND, DPC, OP_SUCC · input ×7 (dtm_req_data_i[40], dm_reg_rdata_i[32], dm_mem_rdata_i[32], clk[1]) · output ×12 (dm_resp_data_o[40], dm_reg_wdata_o[32], dm_mem_addr_o[32], dm_mem_wdata_o[32]) · 子模块 full_handshake_tx ×1, full_handshake_rx ×1
- `jtag_driver` · 参数 DMI_ADDR_BITS, DMI_DATA_BITS, DMI_OP_BITS, IDCODE_VERSION, IDCODE_PART_NUMBER, IDCODE_MANUFLD, DTM_VERSION, IR_BITS, DM_RESP_BITS, DTM_REQ_BITS, SHIFT_REG_BITS, TEST_LOGIC_RESET, RUN_TEST_IDLE, SELECT_DR, CAPTURE_DR, SHIFT_DR, EXIT1_DR, PAUSE_DR, EXIT2_DR, UPDATE_DR, SELECT_IR, CAPTURE_IR, SHIFT_IR, EXIT1_IR, PAUSE_IR, EXIT2_IR, UPDATE_IR, REG_BYPASS, REG_IDCODE, REG_DMI, REG_DTMCS · input ×7 (dm_resp_data_i[40], rst_n[1], jtag_TCK[1], jtag_TDI[1]) · output ×4 (dtm_req_data_o[40], jtag_TDO[1], dtm_ack_o[1], dtm_req_valid_o[1]) · 子模块 full_handshake_tx ×1, full_handshake_rx ×1
- `gen_pipe_dff` · 参数 DW · input ×5 (def_val[32], din[32], clk[1], rst[1]) · output ×1 (qout[32])
- `gen_pipe_dff__D8` · 参数 DW · input ×5 (def_val[8], din[8], clk[1], rst[1]) · output ×1 (qout[8])
- `gen_pipe_dff__D1` · 参数 DW · input ×5 (clk[1], rst[1], hold_en[1], def_val[1]) · output ×1 (qout[1])
- `gen_pipe_dff__D5` · 参数 DW · input ×5 (def_val[5], din[5], clk[1], rst[1]) · output ×1 (qout[5])
- `full_handshake_tx__D28` · 参数 DW, STATE_IDLE, STATE_ASSERT, STATE_DEASSERT · input ×5 (req_data_i[40], clk[1], rst_n[1], ack_i[1]) · output ×3 (req_data_o[40], idle_o[1], req_o[1])
- `full_handshake_rx__D28` · 参数 DW, STATE_IDLE, STATE_DEASSERT · input ×4 (req_data_i[40], clk[1], rst_n[1], req_i[1]) · output ×3 (recv_data_o[40], ack_o[1], recv_rdy_o[1])

## tinyriscv_soc_top 连接

- boundary → tinyriscv (2) · clk[1], rst[1]
- boundary → rom (2) · clk[1], rst[1]
- boundary → ram (2) · clk[1], rst[1]
- boundary → timer (2) · clk[1], rst[1]
- boundary → uart (3) · uart_rx_pin[1], clk[1], rst[1]
- boundary → gpio (3) · io_in[2], clk[1], rst[1]
- boundary → spi (3) · spi_miso[1], clk[1], rst[1]
- boundary → rib (2) · clk[1], rst[1]
- boundary → uart_debug (3) · uart_debug_pin[1], clk[1], rst[1]
- boundary → jtag_top (5) · jtag_TCK[1], jtag_TDI[1], jtag_TMS[1]
- gpio → boundary (1) · gpio[32]
- jtag_top → boundary (2) · halted_ind[1], jtag_TDO[1]
- timer → tinyriscv (1) · int_flag[1]
- jtag_top → tinyriscv (5) · jtag_reg_data_o[32], jtag_reg_addr_o[5], jtag_halt_req_o[1]
- tinyriscv → jtag_top (1) · jtag_reg_data_i[32]
- tinyriscv → rib (5) · m0_addr_i[32], m0_data_i[32], m1_addr_i[32]
- rib → tinyriscv (3) · m0_data_o[32], m1_data_o[32], rib_hold_flag_o[1]
- jtag_top → rib (4) · m2_addr_i[32], m2_data_i[32], m2_req_i[1]
- rib → jtag_top (1) · m2_data_o[32]
- uart_debug → rib (4) · m3_addr_i[32], m3_data_i[32], m3_req_i[1]
- rib → uart_debug (1) · m3_data_o[32]
- rib → rom (3) · s0_addr_o[32], s0_data_o[32], s0_we_o[1]
- rom → rib (1) · s0_data_i[32]
- rib → ram (3) · s1_addr_o[32], s1_data_o[32], s1_we_o[1]
- ram → rib (1) · s1_data_i[32]
- rib → timer (3) · s2_addr_o[32], s2_data_o[32], s2_we_o[1]
- timer → rib (1) · s2_data_i[32]
- rib → uart (3) · s3_addr_o[32], s3_data_o[32], s3_we_o[1]
- uart → rib (1) · s3_data_i[32]
- rib → gpio (3) · s4_addr_o[32], s4_data_o[32], s4_we_o[1]
- gpio → rib (1) · s4_data_i[32]
- rib → spi (3) · s5_addr_o[32], s5_data_o[32], s5_we_o[1]
- spi → rib (1) · s5_data_i[32]
- spi → boundary (3) · spi_mosi[1], spi_ss[1], spi_clk[1]
- uart → boundary (1) · uart_tx_pin[1]

## tinyriscv 连接

- clint → csr_reg (4) · clint_data_o[32], clint_raddr_o[32], clint_waddr_o[32]
- clint → ctrl (1) · clint_hold_flag_o[1]
- clint → ex (2) · clint_int_addr_o[32], clint_int_assert_o[1]
- boundary → pc_reg (3) · jtag_reset_flag_i[1], clk[1], rst[1]
- boundary → regs (5) · jtag_reg_data_i[32], jtag_reg_addr_i[5], jtag_reg_we_i[1]
- boundary → csr_reg (2) · clk[1], rst[1]
- boundary → if_id (4) · rib_pc_data_i[32], int_i[8], clk[1]
- boundary → id_ex (2) · clk[1], rst[1]
- boundary → div (2) · clk[1], rst[1]
- boundary → clint (2) · clk[1], rst[1]
- csr_reg → clint (5) · csr_clint_csr_mepc[32], csr_clint_csr_mstatus[32], csr_clint_csr_mtvec[32]
- csr_reg → id (1) · csr_data_o[32]
- ctrl → pc_reg (3) · ctrl_jump_addr_o[32], ctrl_hold_flag_o[3], ctrl_jump_flag_o[1]
- ctrl → if_id (1) · ctrl_hold_flag_o[3]
- ctrl → id_ex (1) · ctrl_hold_flag_o[3]
- ctrl → clint (1) · ctrl_hold_flag_o[3]
- div → ex (4) · div_result_o[32], div_reg_waddr_o[5], div_busy_o[1]
- ex → csr_reg (3) · ex_csr_waddr_o[32], ex_csr_wdata_o[32], ex_csr_we_o[1]
- ex → div (5) · ex_div_dividend_o[32], ex_div_divisor_o[32], ex_div_reg_waddr_o[5]
- ex → clint (3) · ex_jump_addr_o[32], ex_div_start_o[1], ex_jump_flag_o[1]
- ex → ctrl (3) · ex_jump_addr_o[32], ex_hold_flag_o[1], ex_jump_flag_o[1]
- ex → id (1) · ex_jump_flag_o[1]
- ex → regs (3) · ex_reg_wdata_o[32], ex_reg_waddr_o[5], ex_reg_we_o[1]
- id → csr_reg (1) · id_csr_raddr_o[32]
- id → id_ex (13) · id_csr_rdata_o[32], id_csr_waddr_o[32], id_inst_addr_o[32]
- id → clint (2) · id_inst_addr_o[32], id_inst_o[32]
- id → regs (2) · id_reg1_raddr_o[5], id_reg2_raddr_o[5]
- id_ex → ex (13) · ie_csr_rdata_o[32], ie_csr_waddr_o[32], ie_inst_addr_o[32]
- if_id → id (2) · if_inst_addr_o[32], if_inst_o[32]
- if_id → clint (1) · if_int_flag_o[8]
- boundary → ctrl (3) · jtag_halt_flag_i[1], rib_hold_flag_i[1], rst[1]
- regs → boundary (1) · jtag_reg_data_o[32]
- pc_reg → if_id (1) · pc_pc_o[32]
- regs → id (2) · regs_rdata1_o[32], regs_rdata2_o[32]
- ex → boundary (4) · rib_ex_addr_o[32], rib_ex_data_o[32], rib_ex_req_o[1]
- boundary → ex (2) · rib_ex_data_i[32], rst[1]
- pc_reg → boundary (1) · rib_pc_addr_o[32]
- boundary → id (1) · rst[1]

## jtag_top 连接

- boundary → jtag_dm (4) · mem_rdata_i[32], reg_rdata_i[32], clk[1]
- jtag_dm → jtag_driver (3) · dm_resp_data_o[40], dm_ack_o[1], dm_resp_valid_o[1]
- jtag_driver → jtag_dm (3) · dtm_req_data_o[40], dtm_ack_o[1], dtm_req_valid_o[1]
- jtag_dm → boundary (9) · mem_addr_o[32], mem_wdata_o[32], reg_wdata_o[32]
- boundary → jtag_driver (4) · jtag_pin_TCK[1], jtag_pin_TDI[1], jtag_pin_TMS[1]
- jtag_driver → boundary (1) · jtag_pin_TDO[1]

## id_ex 连接

- boundary → gen_pipe_dff (16) · csr_rdata_i[32], csr_waddr_i[32], inst_addr_i[32]
- gen_pipe_dff → boundary (13) · csr_rdata_o[32], csr_waddr_o[32], inst_addr_o[32]

## if_id 连接

- boundary → gen_pipe_dff (6) · inst_addr_i[32], inst_i[32], int_flag_i[8]
- gen_pipe_dff → boundary (3) · inst_addr_o[32], inst_o[32], int_flag_o[8]

## jtag_dm 连接

- boundary → full_handshake_tx (3) · dtm_ack_i[1], clk[1], rst_n[1]
- boundary → full_handshake_rx (4) · dtm_req_data_i[40], dtm_req_valid_i[1], clk[1]
- full_handshake_rx → boundary (2) · dm_op_req_o[40], dm_ack_o[1]
- full_handshake_rx → full_handshake_tx (1) · dm_resp_data[40]
- full_handshake_tx → boundary (2) · dm_resp_data_o[40], dm_resp_valid_o[1]

## jtag_driver 连接

- boundary → full_handshake_tx (3) · dm_ack_i[1], jtag_TCK[1], rst_n[1]
- boundary → full_handshake_rx (4) · dm_resp_data_i[40], dm_resp_i[1], jtag_TCK[1]
- full_handshake_rx → boundary (1) · dtm_ack_o[1]
- full_handshake_tx → boundary (2) · dtm_req_data_o[40], dtm_req_valid_o[1]

## 提示

- id_ex: gen_pipe_dff ×13
- if_id: gen_pipe_dff ×3
- tinyriscv: ctrl_hold_flag_o → 4 个目标
- id_ex: hold_en → 13 个目标
- 可能省略的时钟/复位信号：clk, jtag_rst_n, rst, rst_n, spi_clk
