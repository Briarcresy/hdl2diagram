# spi_host_core

7 个模块，3 个作用域。方括号表示位宽，连接按同组线网名去重。

## 模块

- `spi_host_core` · 参数 NumCS · input ×11 (tx_data_i[32], tx_be_i[4], sd_i[4], clk_i[1]) · output ×11 (rx_data_o[32], sd_o[4], sd_en_o[4], command_ready_o[1]) · 子模块 spi_host_byte_merge ×1, spi_host_byte_select ×1, spi_host_shift_register ×1, spi_host_fsm ×1
- `spi_host_byte_merge` · input ×7 (byte_i[8], clk_i[1], rst_ni[1], byte_last_i[1]) · output ×3 (word_o[32], byte_ready_o[1], word_valid_o[1]) · 子模块 prim_packer_fifo ×1
- `spi_host_byte_select` · input ×8 (word_i[32], word_be_i[4], clk_i[1], rst_ni[1]) · output ×3 (byte_o[8], word_ready_o[1], byte_valid_o[1]) · 子模块 prim_packer_fifo ×1
- `spi_host_fsm` · 参数 NumCS · input ×8 (clk_i[1], rst_ni[1], en_i[1], command_valid_i[1]) · output ×14 (sd_en_o[4], speed_o[2], command_ready_o[1], sck_o[1])
- `spi_host_shift_register` · input ×14 (tx_data_i[8], sd_i[4], speed_i[2], clk_i[1]) · output ×8 (rx_data_o[8], sd_o[4], wr_ready_o[1], rd_ready_o[1])
- `prim_packer_fifo__I8_O20` · 参数 InW, OutW, MaxW, MinW, DepthW, WidthRatio, FullDepth · input ×6 (wdata_i[8], clk_i[1], rst_ni[1], clr_i[1]) · output ×4 (rdata_o[32], depth_o[3], wready_o[1], rvalid_o[1])
- `prim_packer_fifo__I24_O9` · 参数 InW, OutW, MaxW, MinW, DepthW, WidthRatio, FullDepth · input ×6 (wdata_i[36], clk_i[1], rst_ni[1], clr_i[1]) · output ×4 (rdata_o[9], depth_o[3], wready_o[1], rvalid_o[1])

## spi_host_core 连接

- spi_host_fsm → boundary (7) · sd_en_o[4], active_o[1], command_ready_o[1]
- boundary → spi_host_byte_merge (4) · rx_ready_i[1], clk_i[1], rst_ni[1]
- boundary → spi_host_byte_select (6) · tx_data_i[32], tx_be_i[4], tx_valid_i[1]
- boundary → spi_host_shift_register (4) · sd_i[4], clk_i[1], rst_ni[1]
- boundary → spi_host_fsm (6) · command_valid_i[1], en_i[1], command_i[?]
- spi_host_fsm → spi_host_shift_register (7) · speed[2], cmd_end[1], full_cyc[1]
- spi_host_shift_register → spi_host_fsm (2) · rd_ready[1], wr_ready[1]
- spi_host_byte_merge → boundary (2) · rx_data_o[32], rx_valid_o[1]
- spi_host_shift_register → spi_host_byte_merge (3) · rx_data_sr[8], rx_last_sr[1], rx_valid_sr[1]
- spi_host_byte_merge → spi_host_shift_register (1) · rx_ready_sr[1]
- spi_host_shift_register → boundary (1) · sd_o[4]
- spi_host_byte_select → spi_host_shift_register (2) · tx_data_sr[8], tx_valid_sr[1]
- spi_host_shift_register → spi_host_byte_select (2) · tx_flush_sr[1], tx_ready_sr[1]
- spi_host_byte_select → boundary (1) · tx_ready_o[1]

## spi_host_byte_merge 连接

- boundary → prim_packer_fifo (6) · byte_i[8], byte_valid[1], clr[1]
- prim_packer_fifo → boundary (3) · word_o[32], byte_ready_o[1], word_valid_o[1]
- prim_packer_fifo → prim_packer_fifo (2) · byte_valid[1], do_fill[1]

## spi_host_byte_select 连接

- prim_packer_fifo → boundary (3) · byte_o[9], byte_valid_o[9], word_ready_o[1]
- boundary → prim_packer_fifo (5) · byte_ready[1], clr[1], word_valid_i[1]
- prim_packer_fifo → prim_packer_fifo (1) · byte_ready[9]

## 提示

- 可能省略的时钟/复位信号：clk_i, rst_ni, sw_rst_i
