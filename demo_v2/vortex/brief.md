# Vortex

595 个模块，119 个作用域。方括号表示位宽，连接按同组线网名去重。

## 模块

- `Vortex` · input ×19 (cp_mem_req_data[512], cp_mem_req_byteen[64], dcr_req_data[32], cp_mem_req_addr[26]) · output ×14 (cp_mem_rsp_data[512], dcr_rsp_data[32], cp_mem_rsp_tag[8], dcr_rsp_valid[1]) · 子模块 VX_dcr_bus_if ×3, VX_kmu_bus_if ×2, VX_kmu ×1, VX_mem_bus_if ×5, VX_cache_wrap ×1, VX_kmu_bus_arb ×1, VX_dcr_arb ×1, VX_gbar_bus_if ×2, VX_gbar_arb ×1, VX_gbar_unit ×1, VX_pipe_register ×1
- `VX_kmu__Iz3e5ff3f9` · 参数 INSTANCE_ID, TAIL_CTAS · input ×7 (dcr_req_data[32], dcr_req_addr[12], clk[1], reset[1]) · output ×1 (busy[1])
- `VX_gbar_unit__Iz35e6eeab` · 参数 INSTANCE_ID · input ×2 (clk[1], reset[1])
- `VX_cluster__pi92fbfa17` · 参数 INSTANCE_ID, NUM_DCR_GFX, NUM_DCR_REQS · input ×3 (clk[1], reset[1], cluster_id[1]) · output ×1 (busy[1]) · 子模块 VX_kmu_bus_if ×1, VX_kmu_bus_arb ×1, VX_gbar_bus_if ×1, VX_gbar_arb ×1, VX_mem_bus_if ×8, VX_cache_wrap ×1, VX_dcr_bus_if ×1, VX_dcr_arb ×1, VX_pipe_register ×1
- `VX_socket__Mz1b95a5af` · 参数 INSTANCE_ID, SOCKET_NUM_DCR_TEX, SOCKET_NUM_DCR_RTU, SOCKET_NUM_DCR_REQS, BUSY_REG · input ×3 (clk[1], reset[1], socket_id[1]) · output ×1 (busy[1]) · 子模块 VX_kmu_bus_if ×1, VX_kmu_bus_arb ×1, VX_gbar_bus_if ×1, VX_gbar_arb ×1, VX_mem_bus_if ×14, VX_cache_cluster ×2, VX_dcr_bus_if ×1, VX_dcr_arb ×1, VX_mem_bus_widen ×1, VX_pipe_register ×1
- `VX_dcr_arb` · 参数 NUM_REQS, REQ_OUT_BUF, RSP_OUT_BUF, REQ_DATAW, RSP_DATAW · input ×2 (clk[1], reset[1]) · 子模块 VX_stream_fork ×1, VX_stream_arb ×1
- `VX_kmu_bus_arb` · 参数 NUM_INPUTS, NUM_OUTPUTS, DEST_DIV, OUT_BUF, ARBITER, PW, LOG_I, LOG_O, SEL_I, SEL_O, PW_DEST, PW_TAIL, PW_EOP, PW_KIND · input ×2 (clk[1], reset[1])
- `VX_gbar_arb` · 参数 NUM_REQS, REQ_OUT_BUF, RSP_OUT_BUF, ARBITER, REQ_DATAW, RSP_DATAW · input ×2 (clk[1], reset[1]) · 子模块 VX_stream_arb ×1, VX_stream_fork ×1
- `VX_cache_cluster__pie2e1f70e` · 参数 INSTANCE_ID, NUM_UNITS, NUM_INPUTS, TAG_SEL_IDX, NUM_REQS, MEM_PORTS, CACHE_SIZE, LINE_SIZE, NUM_BANKS, NUM_WAYS, WORD_SIZE, SECTOR_SIZE, CRSQ_SIZE, MSHR_SIZE, MRSQ_SIZE, MREQ_SIZE, LATENCY, WRITE_ENABLE, WRITEBACK, DIRTY_BYTES, LAZY_FETCH, REPL_POLICY, TAG_WIDTH, NC_ENABLE, CORE_OUT_BUF, MEM_OUT_BUF, IS_LLC, SHARED_LLC, NEXT_IS_POC, FLUSH_FORWARD, BANK_HASH, SET_HASH, READ_MERGE, READ_MERGE_LINE, PORT_STAGES, AMO_ENABLE, NUM_CACHES, PASSTHRU, ARB_TAG_WIDTH, CACHE_MEM_TAG_WIDTH, BYPASS_TAG_WIDTH, NC_TAG_WIDTH, MEM_TAG_WIDTH, PAIR_ARB, LOG_NUM_INPUTS · input ×2 (clk[1], reset[1]) · output ×1 (req_empty[1]) · 子模块 VX_mem_bus_if ×2
- `VX_cache_cluster__pie4bdf171` · 参数 INSTANCE_ID, NUM_UNITS, NUM_INPUTS, TAG_SEL_IDX, NUM_REQS, MEM_PORTS, CACHE_SIZE, LINE_SIZE, NUM_BANKS, NUM_WAYS, WORD_SIZE, SECTOR_SIZE, CRSQ_SIZE, MSHR_SIZE, MRSQ_SIZE, MREQ_SIZE, LATENCY, WRITE_ENABLE, WRITEBACK, DIRTY_BYTES, LAZY_FETCH, REPL_POLICY, TAG_WIDTH, NC_ENABLE, CORE_OUT_BUF, MEM_OUT_BUF, IS_LLC, SHARED_LLC, NEXT_IS_POC, FLUSH_FORWARD, BANK_HASH, SET_HASH, READ_MERGE, READ_MERGE_LINE, PORT_STAGES, AMO_ENABLE, NUM_CACHES, PASSTHRU, ARB_TAG_WIDTH, CACHE_MEM_TAG_WIDTH, BYPASS_TAG_WIDTH, NC_TAG_WIDTH, MEM_TAG_WIDTH, PAIR_ARB, LOG_NUM_INPUTS · input ×2 (clk[1], reset[1]) · output ×1 (req_empty[1]) · 子模块 VX_mem_bus_if ×4
- `VX_mem_bus_widen__pidd715fc7` · 参数 SRC_SIZE, DST_SIZE, P, D, TS, TD
- `VX_mem_bus_widen__pi7a1333f7` · 参数 SRC_SIZE, DST_SIZE, P, D, TS, TD
- `VX_core__pi3cf66ad2` · 参数 INSTANCE_ID, FW · input ×4 (clk[1], reset[1], core_id[1], dcache_path_drained[1]) · output ×2 (lsu_busy[1], busy[1]) · 子模块 VX_warp_shared_if ×1, VX_lsu_mem_if ×1, VX_mem_bus_if ×5, VX_dcr_csr_if ×1, VX_dcr_flush_if ×3, VX_dcr_data ×1, VX_csr_mpm ×1, VX_mem_bus_arb ×1, VX_dcr_flush ×1, VX_slice_sched_if ×1, VX_scheduler ×1, VX_sfu_shared ×1, VX_mem_unit ×1
- `VX_csr_mpm` · 参数 INSTANCE_ID · input ×2 (cycles[44], instret[44])
- `VX_dcr_data` · 参数 INSTANCE_ID · input ×3 (clk[1], reset[1], core_id[1]) · output ×1 (flush_op[?])
- `VX_scheduler` · 参数 INSTANCE_ID, FW, SW, SCHED_STALL_TIMEOUT · input ×6 (committed_warps[4], clk[1], reset[1], core_id[1]) · output ×6 (cycles[44], instret[44], active_warps[4], busy[1]) · 子模块 VX_cta_dispatch ×1, VX_warp_shared_unit ×1, VX_popcount ×1, VX_pipe_register ×1
- `VX_sfu_shared` · 参数 INSTANCE_ID, NB, REQ_OUT_BUF · input ×2 (clk[1], reset[1])
- `VX_cache_wrap__pia9c03d05` · 参数 INSTANCE_ID, TAG_SEL_IDX, NUM_REQS, MEM_PORTS, CACHE_SIZE, LINE_SIZE, NUM_BANKS, NUM_WAYS, WORD_SIZE, SECTOR_SIZE, CRSQ_SIZE, MSHR_SIZE, MRSQ_SIZE, MREQ_SIZE, LATENCY, WRITE_ENABLE, WRITEBACK, DIRTY_BYTES, LAZY_FETCH, WRITE_AROUND, REPL_POLICY, TAG_WIDTH, NC_ENABLE, PASSTHRU, CORE_OUT_BUF, MEM_OUT_BUF, CORE_REQ_SKID, IS_LLC, SHARED_LLC, NEXT_IS_POC, FLUSH_FORWARD, BANK_HASH, SET_HASH, READ_MERGE, READ_MERGE_LINE, PORT_STAGES, AMO_ENABLE, WRSP_PORTS, CACHE_MEM_TAG_WIDTH, BYPASS_TAG_WIDTH, NC_TAG_WIDTH, MEM_TAG_WIDTH, BYPASS_ENABLE, MEM_XBAR_OMEGA, RSP_XBAR_OMEGA, BYPASS_MEM_OUT_BUF, BYPASS_CORE_OUT_BUF · input ×2 (clk[1], reset[1]) · output ×1 (req_empty[1]) · 子模块 VX_mem_bus_if ×8
- `VX_cache_wrap__pif8a52df1` · 参数 INSTANCE_ID, TAG_SEL_IDX, NUM_REQS, MEM_PORTS, CACHE_SIZE, LINE_SIZE, NUM_BANKS, NUM_WAYS, WORD_SIZE, SECTOR_SIZE, CRSQ_SIZE, MSHR_SIZE, MRSQ_SIZE, MREQ_SIZE, LATENCY, WRITE_ENABLE, WRITEBACK, DIRTY_BYTES, LAZY_FETCH, WRITE_AROUND, REPL_POLICY, TAG_WIDTH, NC_ENABLE, PASSTHRU, CORE_OUT_BUF, MEM_OUT_BUF, CORE_REQ_SKID, IS_LLC, SHARED_LLC, NEXT_IS_POC, FLUSH_FORWARD, BANK_HASH, SET_HASH, READ_MERGE, READ_MERGE_LINE, PORT_STAGES, AMO_ENABLE, WRSP_PORTS, CACHE_MEM_TAG_WIDTH, BYPASS_TAG_WIDTH, NC_TAG_WIDTH, MEM_TAG_WIDTH, BYPASS_ENABLE, MEM_XBAR_OMEGA, RSP_XBAR_OMEGA, BYPASS_MEM_OUT_BUF, BYPASS_CORE_OUT_BUF · input ×2 (clk[1], reset[1]) · output ×1 (req_empty[1]) · 子模块 VX_mem_bus_if ×8
- `VX_stream_fork__D2d` · 参数 NUM_OUTPUTS, DATAW, OUT_BUF, EAGER · input ×5 (data_in[45], clk[1], reset[1], valid_in[1]) · output ×3 (ready_in[1], valid_out[1], data_out[?])
- `VX_stream_fork__D3_E1` · 参数 NUM_OUTPUTS, DATAW, OUT_BUF, EAGER · input ×5 (data_in[3], clk[1], reset[1], valid_in[1]) · output ×3 (ready_in[1], valid_out[1], data_out[?])
- `VX_cache_wrap__pi12016dd5` · 参数 INSTANCE_ID, TAG_SEL_IDX, NUM_REQS, MEM_PORTS, CACHE_SIZE, LINE_SIZE, NUM_BANKS, NUM_WAYS, WORD_SIZE, SECTOR_SIZE, CRSQ_SIZE, MSHR_SIZE, MRSQ_SIZE, MREQ_SIZE, LATENCY, WRITE_ENABLE, WRITEBACK, DIRTY_BYTES, LAZY_FETCH, WRITE_AROUND, REPL_POLICY, TAG_WIDTH, NC_ENABLE, PASSTHRU, CORE_OUT_BUF, MEM_OUT_BUF, CORE_REQ_SKID, IS_LLC, SHARED_LLC, NEXT_IS_POC, FLUSH_FORWARD, BANK_HASH, SET_HASH, READ_MERGE, READ_MERGE_LINE, PORT_STAGES, AMO_ENABLE, WRSP_PORTS, CACHE_MEM_TAG_WIDTH, BYPASS_TAG_WIDTH, NC_TAG_WIDTH, MEM_TAG_WIDTH, BYPASS_ENABLE, MEM_XBAR_OMEGA, RSP_XBAR_OMEGA, BYPASS_MEM_OUT_BUF, BYPASS_CORE_OUT_BUF · input ×2 (clk[1], reset[1]) · output ×1 (req_empty[1]) · 子模块 VX_mem_bus_if ×4
- `VX_cache_wrap__pif997d11e` · 参数 INSTANCE_ID, TAG_SEL_IDX, NUM_REQS, MEM_PORTS, CACHE_SIZE, LINE_SIZE, NUM_BANKS, NUM_WAYS, WORD_SIZE, SECTOR_SIZE, CRSQ_SIZE, MSHR_SIZE, MRSQ_SIZE, MREQ_SIZE, LATENCY, WRITE_ENABLE, WRITEBACK, DIRTY_BYTES, LAZY_FETCH, WRITE_AROUND, REPL_POLICY, TAG_WIDTH, NC_ENABLE, PASSTHRU, CORE_OUT_BUF, MEM_OUT_BUF, CORE_REQ_SKID, IS_LLC, SHARED_LLC, NEXT_IS_POC, FLUSH_FORWARD, BANK_HASH, SET_HASH, READ_MERGE, READ_MERGE_LINE, PORT_STAGES, AMO_ENABLE, WRSP_PORTS, CACHE_MEM_TAG_WIDTH, BYPASS_TAG_WIDTH, NC_TAG_WIDTH, MEM_TAG_WIDTH, BYPASS_ENABLE, MEM_XBAR_OMEGA, RSP_XBAR_OMEGA, BYPASS_MEM_OUT_BUF, BYPASS_CORE_OUT_BUF · input ×2 (clk[1], reset[1]) · output ×1 (req_empty[1]) · 子模块 VX_mem_bus_if ×8
- `VX_compute_slice__pif09fae26` · 参数 INSTANCE_ID, SLICE_STR, SW · input ×13 (cycles[44], instret[44], mtvec[32], active_warps[4]) · output ×6 (mtvec_wr_data[32], committed_wis[4], mtvec_wr_valid[1], lsu_sched_empty[1]) · 子模块 VX_decode_if ×1, VX_branch_ctl_if ×1, VX_warp_ctl_if ×1, VX_sched_csr_if ×1, VX_slice_sched_if ×1, VX_frontend_slice ×1, VX_backend_slice ×1
- `VX_mem_unit__pia39ca010` · 参数 INSTANCE_ID, LMEM_ADDR_WIDTH, DCACHE_PRIVATE, FLUSH_LANES · input ×3 (clk[1], reset[1], flush_op[?]) · output ×1 (busy[1]) · 子模块 VX_mem_bus_if ×2, VX_lmem_unit ×1, VX_dcr_flush_if ×1
- `VX_cta_dispatch` · 参数 INSTANCE_ID, NUM_LANES, NUM_CTA_SLOTS, LANE_WIDTH, LCNT_WIDTH, CS_BITS, LMEM_SIZE, NUM_SLICES, SLICE_WIDTH, SLICE_WARPS, FULL_W, LMEM_LOG, PROD_W, TID_STEP, TID_STAGES · input ×5 (active_warps[4], warp_done_wid[2], clk[1], reset[1]) · output ×9 (cta_PC[32], cta_param[32], cta_fire[1], cta_init[1]) · 子模块 VX_dp_ram ×1, VX_popcount ×1, VX_priority_encoder ×1
- `VX_warp_shared_unit` · 参数 INSTANCE_ID, NUM_REQS, REQ_DATAW, SEL_W, DIRECT, ACT_DATAW, AW_LEVELS, AW_SIZE · input ×4 (active_warps[4], clk[1], reset[1], core_id[1]) · output ×10 (wspawn_pc[32], wspawn_mscratch[32], bar_unlock_mask[4], wspawn_wmask[4]) · 子模块 VX_stream_arb ×1, VX_bar_unit ×1
- `VX_dcr_bus_if`
- `VX_dcr_csr_if`
- `VX_dcr_flush__pie5a59cd8` · 参数 WORD_SIZE, TAG_WIDTH, REQ_OUT_BUF, RSP_OUT_BUF · input ×3 (clk[1], reset[1], flush_op[?]) · 子模块 VX_mem_bus_if ×4, VX_mem_bus_connect ×3, VX_mem_bus_arb ×1
- `VX_cache_bypass__pi4df6c0a8` · 参数 NUM_REQS, MEM_PORTS, TAG_SEL_IDX, CACHE_ENABLE, WORD_SIZE, LINE_SIZE, CORE_ADDR_WIDTH, CORE_TAG_WIDTH, MEM_ADDRW, MEM_TAG_IN_WIDTH, CORE_OUT_BUF, MEM_OUT_BUF, DIRECT_PASSTHRU, CORE_DATA_WIDTH, WORDS_PER_LINE, WSEL_BITS, CORE_TAG_ID_WIDTH, MEM_TAG_ID_WIDTH, MEM_TAG_NC1_WIDTH, MEM_TAG_NC2_WIDTH, MEM_TAG_OUT_WIDTH, NC_PORTS · input ×2 (clk[1], reset[1]) · output ×1 (req_empty[1]) · 子模块 VX_mem_bus_if ×10, VX_mem_bus_switch ×1, VX_mem_bus_arb ×2
- `VX_cache__pi83323a6d` · 参数 INSTANCE_ID, NUM_REQS, MEM_PORTS, CACHE_SIZE, LINE_SIZE, NUM_BANKS, NUM_WAYS, WORD_SIZE, SECTOR_SIZE, CRSQ_SIZE, MSHR_SIZE, MRSQ_SIZE, MREQ_SIZE, LATENCY, WRITE_ENABLE, WRITEBACK, DIRTY_BYTES, LAZY_FETCH, WRITE_AROUND, REPL_POLICY, TAG_WIDTH, CORE_OUT_BUF, MEM_OUT_BUF, CORE_REQ_SKID, IS_LLC, SHARED_LLC, NEXT_IS_POC, FLUSH_FORWARD, BANK_HASH, SET_HASH, READ_MERGE, READ_MERGE_LINE, PORT_STAGES, AMO_ENABLE, WRSP_ENABLE, REQ_SEL_WIDTH, WORD_SEL_WIDTH, MSHR_ADDR_WIDTH, MEM_TAG_WIDTH, WORDS_PER_LINE, WORD_WIDTH, WORD_SEL_BITS, BANK_SEL_BITS, BANK_SEL_WIDTH, LINE_ADDR_WIDTH, MERGE_GROUP, DO_READ_MERGE, MERGE_LINE, SLOT_WIDTH, SLOTS_WIDTH, RSP_WORDS, BANK_TAG_WIDTH, CORE_REQ_DATAW, CORE_RSP_DATAW, BANK_MEM_TAG_WIDTH, MEM_REQ_DATAW, MEM_RSP_DATAW, MEM_PORTS_SEL_BITS, MEM_PORTS_SEL_WIDTH, MEM_ARB_SEL_BITS, REQ_XBAR_BUF, CORE_REQ_STAGE, CORE_RSP_STAGE, REQ_ARB_FANOUT, REQ_XBAR_SLICE_SLOTS, REQ_XBAR_SIZE, CORE_REQ_SKID_ON, CORE_RSP_BUF_ENABLE, MEM_REQ_BUF_ENABLE · input ×3 (clk[1], reset[1], nc_req_empty[1]) · 子模块 VX_cache_init ×1, VX_mem_bus_if ×1, VX_stream_omega ×2, VX_elastic_buffer ×1
- `VX_cache_bypass__pif516eb22` · 参数 NUM_REQS, MEM_PORTS, TAG_SEL_IDX, CACHE_ENABLE, WORD_SIZE, LINE_SIZE, CORE_ADDR_WIDTH, CORE_TAG_WIDTH, MEM_ADDRW, MEM_TAG_IN_WIDTH, CORE_OUT_BUF, MEM_OUT_BUF, DIRECT_PASSTHRU, CORE_DATA_WIDTH, WORDS_PER_LINE, WSEL_BITS, CORE_TAG_ID_WIDTH, MEM_TAG_ID_WIDTH, MEM_TAG_NC1_WIDTH, MEM_TAG_NC2_WIDTH, MEM_TAG_OUT_WIDTH, NC_PORTS · input ×2 (clk[1], reset[1]) · output ×1 (req_empty[1]) · 子模块 VX_mem_bus_if ×14, VX_mem_bus_switch ×1, VX_mem_bus_arb ×2
- `VX_cache__pie05bb450` · 参数 INSTANCE_ID, NUM_REQS, MEM_PORTS, CACHE_SIZE, LINE_SIZE, NUM_BANKS, NUM_WAYS, WORD_SIZE, SECTOR_SIZE, CRSQ_SIZE, MSHR_SIZE, MRSQ_SIZE, MREQ_SIZE, LATENCY, WRITE_ENABLE, WRITEBACK, DIRTY_BYTES, LAZY_FETCH, WRITE_AROUND, REPL_POLICY, TAG_WIDTH, CORE_OUT_BUF, MEM_OUT_BUF, CORE_REQ_SKID, IS_LLC, SHARED_LLC, NEXT_IS_POC, FLUSH_FORWARD, BANK_HASH, SET_HASH, READ_MERGE, READ_MERGE_LINE, PORT_STAGES, AMO_ENABLE, WRSP_ENABLE, REQ_SEL_WIDTH, WORD_SEL_WIDTH, MSHR_ADDR_WIDTH, MEM_TAG_WIDTH, WORDS_PER_LINE, WORD_WIDTH, WORD_SEL_BITS, BANK_SEL_BITS, BANK_SEL_WIDTH, LINE_ADDR_WIDTH, MERGE_GROUP, DO_READ_MERGE, MERGE_LINE, SLOT_WIDTH, SLOTS_WIDTH, RSP_WORDS, BANK_TAG_WIDTH, CORE_REQ_DATAW, CORE_RSP_DATAW, BANK_MEM_TAG_WIDTH, MEM_REQ_DATAW, MEM_RSP_DATAW, MEM_PORTS_SEL_BITS, MEM_PORTS_SEL_WIDTH, MEM_ARB_SEL_BITS, REQ_XBAR_BUF, CORE_REQ_STAGE, CORE_RSP_STAGE, REQ_ARB_FANOUT, REQ_XBAR_SLICE_SLOTS, REQ_XBAR_SIZE, CORE_REQ_SKID_ON, CORE_RSP_BUF_ENABLE, MEM_REQ_BUF_ENABLE · input ×3 (clk[1], reset[1], nc_req_empty[1]) · 子模块 VX_cache_init ×1, VX_mem_bus_if ×2, VX_stream_omega ×2, VX_elastic_buffer ×1
- `VX_frontend_slice__IBz614ff525` · 参数 INSTANCE_ID, SLICE_STR, SW, LW · input ×12 (issued[4], committed[4], clk[1], reset[1]) · output ×4 (pending_alm_empty[4], dvstack_ptr[?], dvstack_mscratch[?], csr_rd[?]) · 子模块 VX_schedule_if ×1, VX_fetch_if ×1, VX_decode_if ×1, VX_decode_sched_if ×1, VX_mem_bus_if ×2, VX_icache_l0 ×1, VX_warp_sched ×1, VX_fetch ×1, VX_decode ×1
- `VX_backend_slice__pi6d2fdba4` · 参数 INSTANCE_ID, SLICE_STR · input ×5 (clk[1], reset[1], core_id[1], slice_id[1]) · output ×6 (committed_wis[4], warp_issued_wis[2], warp_issued[1], lsu_sched_empty[1]) · 子模块 VX_dispatch_if ×4, VX_commit_if ×4, VX_writeback_if ×1, VX_issue_slice ×1, VX_pipe_register ×2, VX_execute_slice ×1, VX_commit_slice ×1
- `VX_lmem_unit__pi0e988004` · 参数 INSTANCE_ID, SIZE, NUM_BLOCKS, NUM_LANES, NUM_BANKS, WORD_SIZE, ADDR_WIDTH, TAG_WIDTH, DMA_WR_ENABLE, DMA_RD_ENABLE, DMA_RD_GATHER, DMA_TAG_WIDTH, AMO_ENABLE, STORE_MERGE, MULTI_REQ, WORD_WIDTH, NUM_WORDS, WORDS_PER_BANK, BANK_ADDR_WIDTH, BLOCK_BITS, BLOCK_WIDTH, DMA_SHARED, NUM_CTX, RSP_QUEUE_SIZE, DONE_WIDTH, AMO_OP_WIDTH, AMO_CMP_WIDTH, AMO_WIDE_ENABLE, LANE_SB_WIDTH, PAYLOAD_WIDTH, ATTR_WIDTH · input ×2 (clk[1], reset[1]) · 子模块 VX_lmem_engine ×1, VX_popcount ×1
- `VX_dcr_flush__pif43983d1` · 参数 WORD_SIZE, TAG_WIDTH, REQ_OUT_BUF, RSP_OUT_BUF · input ×3 (clk[1], reset[1], flush_op[?]) · 子模块 VX_mem_bus_if ×4, VX_mem_bus_connect ×3, VX_mem_bus_arb ×1
- `VX_bar_unit` · 参数 INSTANCE_ID, PHASE_REG, EVENT_WIDTH, COUNT_W, BAR_STATEW, GBAR_REQW, USE_GBAR · input ×8 (read_addr[5], active_warps[4], req_wid[2], clk[1]) · output ×3 (unlock_mask[4], read_phase[1], unlock_valid[1]) · 子模块 VX_dp_ram ×1
- `VX_commit_slice` · 参数 INSTANCE_ID, OUT_DATAW, ARB_DATAW · input ×2 (clk[1], reset[1]) · output ×1 (committed_wis[4]) · 子模块 VX_commit_if ×1, VX_pipe_register ×1
- `VX_decode` · 参数 INSTANCE_ID, OUT_DATAW · input ×3 (clk[1], reset[1], slice_id[1]) · 子模块 VX_elastic_buffer ×1
- `VX_issue_slice` · 参数 INSTANCE_ID · input ×3 (clk[1], reset[1], slice_id[1]) · output ×2 (warp_issued_wis[2], warp_issued[1]) · 子模块 VX_ibuffer_if ×4, VX_scoreboard_if ×1, VX_operands_if ×1, VX_ibuffer ×1, VX_scoreboard ×1, VX_operands ×1, VX_dispatcher ×1
- `VX_warp_sched` · 参数 INSTANCE_ID, SW, LW, NPA, NPS, NPS_BITS, PSW, KW · input ×12 (issued[4], committed[4], ibuf_pop[4], clk[1]) · output ×4 (pending_alm_empty[4], dvstack_ptr[?], dvstack_mscratch[?], csr_rd[?]) · 子模块 VX_priority_encoder ×1, VX_uuid_gen ×1, VX_elastic_buffer ×1
- `VX_dcr_flush_if`
- `VX_kmu_bus_if`
- `VX_mem_bus_idle_master__pi0f4b6634`
- `VX_mem_bus_connect__pib6702ade` · 参数 UUID_TAG, READ_ONLY, TS, TD
- `VX_mem_bus_idle_slave__pi0867a1db`
- `VX_mem_bus_connect__pidb51acee` · 参数 UUID_TAG, READ_ONLY, TS, TD
- `VX_mem_bus_connect__pi0804a62d` · 参数 UUID_TAG, READ_ONLY, TS, TD
- `VX_mem_bus_connect__pi870384d4` · 参数 UUID_TAG, READ_ONLY, TS, TD
- `VX_mem_bus_connect__pi4a5efc97` · 参数 UUID_TAG, READ_ONLY, TS, TD
- `VX_mem_bus_arb__piabe994e6` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATA_SIZE, TAG_WIDTH, TAG_SEL_IDX, REQ_OUT_BUF, RSP_OUT_BUF, ARBITER, STICKY, ADDR_WIDTH, ATTR_WIDTH, DATA_WIDTH, LOG_NUM_REQS, REQ_DATAW, RSP_DATAW, SEL_COUNT, SEL_W · input ×2 (clk[1], reset[1]) · 子模块 VX_stream_arb ×1
- `VX_mem_req_pending__N2` · 参数 NUM_INPUTS, NUM_OUTPUTS, SIZE · input ×4 (in_fire[2], clk[1], reset[1], out_fire[1]) · output ×1 (empty[1])
- `VX_mem_bus_connect__pic0ee620e` · 参数 UUID_TAG, READ_ONLY, TS, TD
- `VX_mem_bus_arb__pia2d90bd0` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATA_SIZE, TAG_WIDTH, TAG_SEL_IDX, REQ_OUT_BUF, RSP_OUT_BUF, ARBITER, STICKY, ADDR_WIDTH, ATTR_WIDTH, DATA_WIDTH, LOG_NUM_REQS, REQ_DATAW, RSP_DATAW, SEL_COUNT, SEL_W · input ×2 (clk[1], reset[1]) · 子模块 VX_stream_arb ×1
- `VX_mem_bus_connect__pi870a8ca1` · 参数 UUID_TAG, READ_ONLY, TS, TD
- `VX_mem_bus_arb__pi628af887` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATA_SIZE, TAG_WIDTH, TAG_SEL_IDX, REQ_OUT_BUF, RSP_OUT_BUF, ARBITER, STICKY, ADDR_WIDTH, ATTR_WIDTH, DATA_WIDTH, LOG_NUM_REQS, REQ_DATAW, RSP_DATAW, SEL_COUNT, SEL_W · input ×2 (clk[1], reset[1]) · 子模块 VX_stream_arb ×1
- `VX_mem_bus_connect__pi8ffa261a` · 参数 UUID_TAG, READ_ONLY, TS, TD
- `VX_mem_bus_arb__pi98cfaaba` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATA_SIZE, TAG_WIDTH, TAG_SEL_IDX, REQ_OUT_BUF, RSP_OUT_BUF, ARBITER, STICKY, ADDR_WIDTH, ATTR_WIDTH, DATA_WIDTH, LOG_NUM_REQS, REQ_DATAW, RSP_DATAW, SEL_COUNT, SEL_W · input ×2 (clk[1], reset[1]) · 子模块 VX_stream_arb ×1
- `VX_mem_bus_arb__piae189f13` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATA_SIZE, TAG_WIDTH, TAG_SEL_IDX, REQ_OUT_BUF, RSP_OUT_BUF, ARBITER, STICKY, ADDR_WIDTH, ATTR_WIDTH, DATA_WIDTH, LOG_NUM_REQS, REQ_DATAW, RSP_DATAW, SEL_COUNT, SEL_W · input ×2 (clk[1], reset[1]) · 子模块 VX_stream_arb ×1
- `VX_mem_bus_arb__pif8dd29ae` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATA_SIZE, TAG_WIDTH, TAG_SEL_IDX, REQ_OUT_BUF, RSP_OUT_BUF, ARBITER, STICKY, ADDR_WIDTH, ATTR_WIDTH, DATA_WIDTH, LOG_NUM_REQS, REQ_DATAW, RSP_DATAW, SEL_COUNT, SEL_W · input ×2 (clk[1], reset[1]) · 子模块 VX_stream_arb ×1
- `VX_mem_bus_idle_master__pi6fdfd0ce`
- `VX_mem_bus_connect__pid711091b` · 参数 UUID_TAG, READ_ONLY, TS, TD
- `VX_mem_bus_arb__pi876dba21` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATA_SIZE, TAG_WIDTH, TAG_SEL_IDX, REQ_OUT_BUF, RSP_OUT_BUF, ARBITER, STICKY, ADDR_WIDTH, ATTR_WIDTH, DATA_WIDTH, LOG_NUM_REQS, REQ_DATAW, RSP_DATAW, SEL_COUNT, SEL_W · input ×2 (clk[1], reset[1]) · 子模块 VX_stream_arb ×1
- `VX_mem_bus_switch__pi81a390bc` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATA_SIZE, ADDR_WIDTH, TAG_WIDTH, ATTR_WIDTH, REQ_OUT_BUF, RSP_OUT_BUF, ARBITER, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, DATA_WIDTH, REQ_DATAW, RSP_DATAW · input ×3 (clk[1], reset[1], bus_sel[?]) · 子模块 VX_stream_switch ×1, VX_stream_arb ×1
- `VX_mem_bus_arb__pib10cc496` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATA_SIZE, TAG_WIDTH, TAG_SEL_IDX, REQ_OUT_BUF, RSP_OUT_BUF, ARBITER, STICKY, ADDR_WIDTH, ATTR_WIDTH, DATA_WIDTH, LOG_NUM_REQS, REQ_DATAW, RSP_DATAW, SEL_COUNT, SEL_W · input ×2 (clk[1], reset[1]) · 子模块 VX_stream_arb ×1
- `VX_mem_bus_idle_slave__pidbb27c8f`
- `VX_cache_init__N1_F0_T39_RB1` · 参数 NUM_REQS, NUM_BANKS, MEM_PORTS, FLUSH_FORWARD, NEXT_IS_POC, TAG_WIDTH, REQ_STAGE, XBAR_SIZE, REQ_SEL_WIDTH, STATE_IDLE, STATE_WAIT1, STATE_FLUSH, STATE_WAIT2, STATE_FORWARD, STATE_RESPOND, HOLD_REG, RSP_TREE · input ×18 (clk[1], reset[1], flush_req_mask[1], flush_walk_mask[1]) · output ×15 (flush_rsp_tag[57], flush_uuid[44], flush_hold[1], dbg_stall[1]) · 子模块 VX_priority_encoder ×1
- `VX_stream_omega__pifb9b90ff` · 参数 NUM_INPUTS, NUM_OUTPUTS, RADIX, DATAW, ARBITER, OUT_BUF, MAX_FANOUT, PERF_CTR_BITS, IN_WIDTH, OUT_WIDTH, BUF_KIND, VALID_HOLDS · input ×6 (clk[1], reset[1], valid_in[1], ready_out[1]) · output ×6 (collisions[32], ready_in[1], valid_out[1], empty[1])
- `VX_cache_req_port__pif64ce5cc` · 参数 NUM_BANKS, WORD_SIZE, WORD_SEL_BITS, ADDR_WIDTH, TAG_WIDTH, MERGE_GROUP, BANK_HASH, SET_HASH, LINE_SEL_BITS, SHARED_LLC, WRITEBACK, SLOTS_WIDTH, REQ_STAGE, BANK_SEL_BITS, BANK_SEL_WIDTH, WORD_SEL_WIDTH, LINE_ADDR_WIDTH, MERGE_WIDTH, BANK_TAG_WIDTH, ATTR_WIDTH, DATAW · input ×19 (in_data[64], in_tag[57], in_addr[29], in_attr[15]) · output ×11 (bank_data[174], in_ready[1], flush[1], flush_walk[1]) · 子模块 VX_demux ×1
- `VX_cache_bank__pi966cb425` · 参数 INSTANCE_ID, BANK_HASH, SET_HASH, NUM_REQS, CACHE_SIZE, LINE_SIZE, NUM_BANKS, NUM_WAYS, WORD_SIZE, SECTOR_SIZE, CRSQ_SIZE, MSHR_SIZE, MRSQ_SIZE, MREQ_SIZE, WRITE_ENABLE, WRITEBACK, DIRTY_BYTES, LAZY_FETCH, WRITE_AROUND, REPL_POLICY, TAG_WIDTH, CORE_OUT_BUF, MEM_OUT_BUF, IS_LLC, AMO_ENABLE, WRSP_ENABLE, LATENCY, RSP_WORDS, RSP_WSEL_OFFS, RSP_WSEL_STRIDE, MERGE_GROUP, MSHR_ADDR_WIDTH, MEM_TAG_WIDTH, REQ_SEL_WIDTH, WORD_SEL_WIDTH, PIPELINE_STAGES, PIPE_EX, MREQ_QUEUE_SIZE, CRSQ_QUEUE_SIZE, STALL_FREE_GRANTS, SEC · input ×20 (mem_rsp_data[512], core_req_data[64], core_req_tag[57], mem_rsp_tag[48]) · output ×15 (mem_req_data[512], mem_req_byteen[64], core_rsp_tag[57], mem_req_tag[48]) · 子模块 VX_cache_flush ×1, VX_pipe_register ×8, VX_onehot_encoder ×2, VX_cache_repl ×1, VX_cache_tags ×1, VX_cache_data ×1, VX_popcount ×1, VX_pending_size ×1, VX_cache_mshr ×1, VX_elastic_buffer ×1, VX_priority_encoder ×1, VX_fifo_queue ×1
- `VX_stream_omega__N1_NB1_D79_O3` · 参数 NUM_INPUTS, NUM_OUTPUTS, RADIX, DATAW, ARBITER, OUT_BUF, MAX_FANOUT, PERF_CTR_BITS, IN_WIDTH, OUT_WIDTH, BUF_KIND, VALID_HOLDS · input ×6 (clk[1], reset[1], valid_in[1], ready_out[1]) · output ×6 (collisions[32], ready_in[1], valid_out[1], empty[1])
- `VX_stream_omega__pi33d6f231` · 参数 NUM_INPUTS, NUM_OUTPUTS, RADIX, DATAW, ARBITER, OUT_BUF, MAX_FANOUT, PERF_CTR_BITS, IN_WIDTH, OUT_WIDTH, BUF_KIND, VALID_HOLDS · input ×6 (clk[1], reset[1], valid_in[1], ready_out[1]) · output ×6 (collisions[32], ready_in[1], valid_out[1], empty[1])
- `VX_mem_bus_switch__pi8d0ff2ea` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATA_SIZE, ADDR_WIDTH, TAG_WIDTH, ATTR_WIDTH, REQ_OUT_BUF, RSP_OUT_BUF, ARBITER, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, DATA_WIDTH, REQ_DATAW, RSP_DATAW · input ×3 (clk[1], reset[1], bus_sel[?]) · 子模块 VX_stream_switch ×1, VX_stream_arb ×1
- `VX_mem_bus_arb__pib484ae56` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATA_SIZE, TAG_WIDTH, TAG_SEL_IDX, REQ_OUT_BUF, RSP_OUT_BUF, ARBITER, STICKY, ADDR_WIDTH, ATTR_WIDTH, DATA_WIDTH, LOG_NUM_REQS, REQ_DATAW, RSP_DATAW, SEL_COUNT, SEL_W · input ×2 (clk[1], reset[1]) · 子模块 VX_stream_arb ×1
- `VX_mem_bus_connect__pi91b9ceeb` · 参数 UUID_TAG, READ_ONLY, TS, TD
- `VX_mem_bus_connect__pibb172e99` · 参数 UUID_TAG, READ_ONLY, TS, TD
- `VX_mem_bus_arb__pie77d1ab1` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATA_SIZE, TAG_WIDTH, TAG_SEL_IDX, REQ_OUT_BUF, RSP_OUT_BUF, ARBITER, STICKY, ADDR_WIDTH, ATTR_WIDTH, DATA_WIDTH, LOG_NUM_REQS, REQ_DATAW, RSP_DATAW, SEL_COUNT, SEL_W · input ×2 (clk[1], reset[1]) · 子模块 VX_stream_arb ×1
- `VX_mem_req_pending__N4_NB2` · 参数 NUM_INPUTS, NUM_OUTPUTS, SIZE · input ×4 (in_fire[4], out_fire[2], clk[1], reset[1]) · output ×1 (empty[1])
- `VX_cache_init__pi7a03d282` · 参数 NUM_REQS, NUM_BANKS, MEM_PORTS, FLUSH_FORWARD, NEXT_IS_POC, TAG_WIDTH, REQ_STAGE, XBAR_SIZE, REQ_SEL_WIDTH, STATE_IDLE, STATE_WAIT1, STATE_FLUSH, STATE_WAIT2, STATE_FORWARD, STATE_RESPOND, HOLD_REG, RSP_TREE · input ×18 (flush_req_mask[2], flush_walk_mask[2], flush_work_mask[2], rsp_pending[2]) · output ×15 (flush_rsp_tag[48], flush_uuid[44], dbg_stall[2], rsp_take[2]) · 子模块 VX_priority_encoder ×1
- `VX_stream_omega__pidae5576e` · 参数 NUM_INPUTS, NUM_OUTPUTS, RADIX, DATAW, ARBITER, OUT_BUF, MAX_FANOUT, PERF_CTR_BITS, IN_WIDTH, OUT_WIDTH, BUF_KIND, VALID_HOLDS · input ×6 (valid_in[2], ready_out[2], clk[1], reset[1]) · output ×6 (collisions[32], ready_in[2], valid_out[2], empty[1])
- `VX_cache_req_port__pi5d7bd087` · 参数 NUM_BANKS, WORD_SIZE, WORD_SEL_BITS, ADDR_WIDTH, TAG_WIDTH, MERGE_GROUP, BANK_HASH, SET_HASH, LINE_SEL_BITS, SHARED_LLC, WRITEBACK, SLOTS_WIDTH, REQ_STAGE, BANK_SEL_BITS, BANK_SEL_WIDTH, WORD_SEL_WIDTH, LINE_ADDR_WIDTH, MERGE_WIDTH, BANK_TAG_WIDTH, ATTR_WIDTH, DATAW · input ×19 (in_data[64], in_tag[48], in_addr[29], in_attr[15]) · output ×11 (bank_data[166], bank_valid[2], in_ready[1], flush[1]) · 子模块 VX_demux ×1
- `VX_cache_bank__pi47236e72` · 参数 INSTANCE_ID, BANK_HASH, SET_HASH, NUM_REQS, CACHE_SIZE, LINE_SIZE, NUM_BANKS, NUM_WAYS, WORD_SIZE, SECTOR_SIZE, CRSQ_SIZE, MSHR_SIZE, MRSQ_SIZE, MREQ_SIZE, WRITE_ENABLE, WRITEBACK, DIRTY_BYTES, LAZY_FETCH, WRITE_AROUND, REPL_POLICY, TAG_WIDTH, CORE_OUT_BUF, MEM_OUT_BUF, IS_LLC, AMO_ENABLE, WRSP_ENABLE, LATENCY, RSP_WORDS, RSP_WSEL_OFFS, RSP_WSEL_STRIDE, MERGE_GROUP, MSHR_ADDR_WIDTH, MEM_TAG_WIDTH, REQ_SEL_WIDTH, WORD_SEL_WIDTH, PIPELINE_STAGES, PIPE_EX, MREQ_QUEUE_SIZE, CRSQ_QUEUE_SIZE, STALL_FREE_GRANTS, SEC · input ×20 (mem_rsp_data[512], core_req_data[64], core_req_tag[50], mem_rsp_tag[48]) · output ×15 (mem_req_data[512], mem_req_byteen[64], core_rsp_tag[50], mem_req_tag[48]) · 子模块 VX_cache_flush ×1, VX_pipe_register ×8, VX_onehot_encoder ×2, VX_cache_repl ×1, VX_cache_tags ×1, VX_cache_data ×1, VX_popcount ×1, VX_pending_size ×1, VX_cache_mshr ×1, VX_elastic_buffer ×1, VX_priority_encoder ×1, VX_fifo_queue ×1
- `VX_stream_omega__pi568c6e96` · 参数 NUM_INPUTS, NUM_OUTPUTS, RADIX, DATAW, ARBITER, OUT_BUF, MAX_FANOUT, PERF_CTR_BITS, IN_WIDTH, OUT_WIDTH, BUF_KIND, VALID_HOLDS · input ×6 (valid_in[2], ready_out[2], clk[1], reset[1]) · output ×6 (collisions[32], ready_in[2], valid_out[2], empty[1])
- `VX_icache_l0__pi75b965db` · 参数 INSTANCE_ID, LINES, LINE_SIZE, BEATS, WORD_SIZE, TAG_WIDTH, CORE_ADDR_WIDTH, MEM_ADDR_WIDTH, MEM_TAG_WIDTH, BEAT_SIZE, WPB, WBW, WBW_W, BW, BW_W, WSELW, NW, NS, SETS, LADDRW, TW, INFO_W, CTAG_W, REQ_W · input ×3 (clk[1], reset[1], flush[1]) · 子模块 VX_bypass_buffer ×1, VX_dp_ram ×1, VX_elastic_buffer ×1
- `VX_fetch__IBza0404fd1` · 参数 INSTANCE_ID, NUM_WARPS, WID_W, WORD_W · input ×2 (clk[1], reset[1]) · 子模块 VX_dp_ram ×1, VX_elastic_buffer ×1
- `VX_execute_slice__pi1544555a` · 参数 INSTANCE_ID, SLICE_STR · input ×5 (clk[1], reset[1], core_id[1], slice_id[1]) · output ×3 (lsu_sched_empty[1], lsu_store_empty[1], lsu_busy[1]) · 子模块 VX_execute_if ×4, VX_result_if ×4, VX_lane_dispatch ×4, VX_alu_block ×1, VX_lane_gather ×4, VX_lsu_block ×1, VX_sfu_block ×1, VX_fpu_csr_if ×1, VX_fpu_block ×1, VX_csr_fpu ×1
- `VX_lmem_engine__T2f_P24_AB5` · 参数 INSTANCE_ID, NUM_LANES, NUM_BANKS, WORD_SIZE, ADDR_WIDTH, TAG_WIDTH, PAYLOAD_WIDTH, ATTR_WIDTH, NUM_BLOCKS, RSP_QUEUE_SIZE, STORE_MERGE, NUM_CTX, WORD_WIDTH, BLOCK_WIDTH, DONE_WIDTH, BANK_ADDR_WIDTH, BANK_SEL_BITS, BANK_SEL_WIDTH, CREDIT_WIDTH, RSP_DATAW, UNIT_SIZE, NUM_UNITS, MERGE_ENABLE, NL, MULTI, S0_DATAW, BANK_DATAW, META_WIDTH · input ×17 (req_attr[5], clk[1], reset[1], req_valid[1]) · output ×19 (bank_attr[5], bank_valid[4], bank_rw[4], req_ready[1]) · 子模块 VX_elastic_buffer ×1, VX_pipe_register ×1
- `VX_lmem_bank__W4_P24_AB5` · 参数 SIZE, WORD_SIZE, DMA_ENABLE, AMO_ENABLE, PAYLOAD_WIDTH, ATTR_WIDTH, WORD_WIDTH, BANK_ADDR_WIDTH, AMO_OP_WIDTH · input ×18 (a_payload[36], dma_wdata[32], wide_wdata[32], dma_addr[10]) · output ×2 (sram_rdata_a[32], a_rdata[32]) · 子模块 VX_sp_ram ×1
- `VX_mem_bus_connect__pi7671acf3` · 参数 UUID_TAG, READ_ONLY, TS, TD
- `VX_mem_bus_arb__pi0f626d3e` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATA_SIZE, TAG_WIDTH, TAG_SEL_IDX, REQ_OUT_BUF, RSP_OUT_BUF, ARBITER, STICKY, ADDR_WIDTH, ATTR_WIDTH, DATA_WIDTH, LOG_NUM_REQS, REQ_DATAW, RSP_DATAW, SEL_COUNT, SEL_W · input ×2 (clk[1], reset[1]) · 子模块 VX_stream_arb ×1
- `VX_csr_fpu` · 参数 WID_STRIDE, NUM_CSR_PORTS, NUM_FPU_PORTS, FCSR_W, NUM_ENTRIES, STRIDE_BITS, ENTRY_W · input ×5 (clk[1], reset[1], csr_wid[?], csr_wr_sel[?]) · output ×1 (csr_rd_data[?])
- `VX_dispatcher` · 参数 INSTANCE_ID, OUT_DATAW · input ×3 (clk[1], reset[1], slice_id[1]) · output ×1 (fu_release[4])
- `VX_ibuffer` · 参数 INSTANCE_ID, OUT_DATAW · input ×2 (clk[1], reset[1])
- `VX_operands` · 参数 INSTANCE_ID, OUT_DATAW, OUT_ARB_STICKY · input ×2 (clk[1], reset[1]) · 子模块 VX_operands_if ×1, VX_stream_arb ×1
- `VX_scoreboard` · 参数 INSTANCE_ID, IN_DATAW, OUT_DATAW, OUT_BUF, LOG_NUM_REQS · input ×3 (fu_release[4], clk[1], reset[1]) · 子模块 VX_ibuffer_if ×4, VX_generic_arbiter ×1, VX_elastic_buffer ×1
- `VX_uuid_gen` · 参数 NUM_WARPS, GNW_WIDTH, LW · input ×7 (wid[2], extra_lid[2], clk[1], reset[1]) · output ×1 (uuid[44]) · 子模块 VX_dp_ram ×1
- `VX_warp_sched_ctx` · 参数 INSTANCE_ID, IBUF_CW, MEPC_LSB, FS_RESET, FS_WMASK, PC_LO, PC_HI · input ×38 (cta_PC[32], cta_param[32], wspawn_pc[32], wspawn_mscratch[32]) · output ×13 (pc[32], mscratch[32], mstatus[32], mepc[32]) · 子模块 VX_onehot_mux ×1, VX_pending_size ×1
- `VX_decode_sched_if`
- `VX_fetch_if`
- `VX_schedule_if`
- `VX_slice_sched_if` · 参数 SW, LW, FW
- `VX_gbar_bus_if`
- `VX_bits_insert__N30_S3` · 参数 N, S, POS · input ×2 (data_in[48], ins_in[3]) · output ×1 (data_out[51])
- `VX_bits_remove__N33_S3` · 参数 N, S, POS · input ×1 (data_in[51]) · output ×2 (data_out[48], sel_out[3])
- `VX_bits_insert__N34` · 参数 N, S, POS · input ×2 (data_in[52], ins_in[1]) · output ×1 (data_out[53])
- `VX_bits_remove__N35` · 参数 N, S, POS · input ×1 (data_in[53]) · output ×2 (data_out[52], sel_out[1])
- `VX_bits_insert__N38` · 参数 N, S, POS · input ×2 (data_in[56], ins_in[1]) · output ×1 (data_out[57])
- `VX_bits_remove__N39` · 参数 N, S, POS · input ×1 (data_in[57]) · output ×2 (data_out[56], sel_out[1])
- `VX_cache_flush__C4000_NB4` · 参数 CACHE_SIZE, LINE_SIZE, NUM_BANKS, NUM_WAYS, WRITEBACK, CTR_WIDTH, CTR_LAST, STATE_IDLE, STATE_INIT, STATE_WAIT1, STATE_FLUSH, STATE_WAIT2, STATE_DONE · input ×7 (clk[1], reset[1], flush_begin[1], flush_skip[1]) · output ×5 (flush_line[6], flush_way[2], flush_end[1], flush_init[1])
- `VX_cache_repl__C4000_NB4` · 参数 CACHE_SIZE, LINE_SIZE, NUM_BANKS, NUM_WAYS, REPL_POLICY, WAY_SEL_WIDTH, WAYS_POW2 · input ×12 (touch_line[6], repl_line[6], repl_line_n[6], way_valid[4]) · output ×2 (repl_way_oh[4], repl_way[2])
- `VX_cache_tags__pi22e26e2d` · 参数 CACHE_SIZE, LINE_SIZE, NUM_BANKS, NUM_WAYS, WORD_SIZE, SECTOR_SIZE, REPL_POLICY, WRITEBACK, LAZY_FETCH, AMO_ENABLE, SEC · input ×20 (line_tag[20], line_idx[6], line_idx_n[6], fill_way_oh[4]) · output ×11 (evict_tag[20], tag_matches[4], way_valid[4], line_present[4]) · 子模块 VX_dp_ram ×2, VX_pipe_register ×1
- `VX_cache_data__pid77d7805` · 参数 CACHE_SIZE, LINE_SIZE, NUM_BANKS, NUM_WAYS, WORD_SIZE, SECTOR_SIZE, WRITE_ENABLE, WRITEBACK, DIRTY_BYTES, LAZY_FETCH, WAY_SEL_BITS, DATA_RAM_DEPTH, DATA_ADDR_WIDTH · input ×29 (write_word[64], mask_byteen[8], write_byteen[8], read_words[8]) · output ×3 (read_data[512], evict_byteen[64], evict_sec_full[1]) · 子模块 VX_onehot_encoder ×1
- `VX_cache_mshr__pi26a986c7` · 参数 INSTANCE_ID, BANK_HASH, SET_HASH, CACHE_SIZE, NUM_WAYS, LINE_SIZE, SECTOR_SIZE, NUM_BANKS, MSHR_SIZE, DATA_WIDTH, AMO_ENABLE, AMO_PASSTHRU, WORD_SEL_WIDTH, LAZY_FETCH, MSHR_ADDR_WIDTH · input ×32 (allocate_data[143], deq_req_uuid[44], alc_req_uuid[44], fin_req_uuid[44]) · output ×23 (dequeue_data[143], fill_addr[26], dequeue_addr[26], dequeue_id[4]) · 子模块 VX_priority_encoder ×2, VX_dp_ram ×1
- `VX_bits_insert__N33` · 参数 N, S, POS · input ×2 (data_in[51], ins_in[1]) · output ×1 (data_out[52])
- `VX_bits_remove__N34` · 参数 N, S, POS · input ×1 (data_in[52]) · output ×2 (data_out[51], sel_out[1])
- `VX_cache_flush__pi221a76ff` · 参数 CACHE_SIZE, LINE_SIZE, NUM_BANKS, NUM_WAYS, WRITEBACK, CTR_WIDTH, CTR_LAST, STATE_IDLE, STATE_INIT, STATE_WAIT1, STATE_FLUSH, STATE_WAIT2, STATE_DONE · input ×7 (clk[1], reset[1], flush_begin[1], flush_skip[1]) · output ×5 (flush_line[5], flush_way[2], flush_end[1], flush_init[1])
- `VX_cache_repl__C4000_N2_NB4` · 参数 CACHE_SIZE, LINE_SIZE, NUM_BANKS, NUM_WAYS, REPL_POLICY, WAY_SEL_WIDTH, WAYS_POW2 · input ×12 (touch_line[5], repl_line[5], repl_line_n[5], way_valid[4]) · output ×2 (repl_way_oh[4], repl_way[2])
- `VX_cache_tags__pi90333ec0` · 参数 CACHE_SIZE, LINE_SIZE, NUM_BANKS, NUM_WAYS, WORD_SIZE, SECTOR_SIZE, REPL_POLICY, WRITEBACK, LAZY_FETCH, AMO_ENABLE, SEC · input ×20 (line_tag[20], line_idx[5], line_idx_n[5], fill_way_oh[4]) · output ×11 (evict_tag[20], tag_matches[4], way_valid[4], line_present[4]) · 子模块 VX_dp_ram ×2, VX_pipe_register ×1
- `VX_cache_data__pi1d2cfa9a` · 参数 CACHE_SIZE, LINE_SIZE, NUM_BANKS, NUM_WAYS, WORD_SIZE, SECTOR_SIZE, WRITE_ENABLE, WRITEBACK, DIRTY_BYTES, LAZY_FETCH, WAY_SEL_BITS, DATA_RAM_DEPTH, DATA_ADDR_WIDTH · input ×29 (write_word[64], mask_byteen[8], write_byteen[8], read_words[8]) · output ×3 (read_data[512], evict_byteen[64], evict_sec_full[1]) · 子模块 VX_onehot_encoder ×1
- `VX_cache_mshr__pi3ab6f6e6` · 参数 INSTANCE_ID, BANK_HASH, SET_HASH, CACHE_SIZE, NUM_WAYS, LINE_SIZE, SECTOR_SIZE, NUM_BANKS, MSHR_SIZE, DATA_WIDTH, AMO_ENABLE, AMO_PASSTHRU, WORD_SEL_WIDTH, LAZY_FETCH, MSHR_ADDR_WIDTH · input ×32 (allocate_data[136], deq_req_uuid[44], alc_req_uuid[44], fin_req_uuid[44]) · output ×23 (dequeue_data[136], fill_addr[25], dequeue_addr[25], dequeue_id[4]) · 子模块 VX_priority_encoder ×2, VX_dp_ram ×1
- `VX_split_join__W2_O1` · 参数 INSTANCE_ID, NUM_WARPS, WID_W, OUT_REG · input ×8 (wid[2], stack_wid[2], clk[1], reset[1]) · output ×7 (join_pc[32], join_tmask[4], join_wid[2], stack_ptr[2])
- `VX_csr_cta__N4` · 参数 NUM_WARPS, LW_WIDTH · input ×10 (warp_waddr[2], id_waddr[2], id_wdata[2], rd_lid[2]) · output ×3 (rd_cta_rank[2], sched_cta_id[2], rd_lane[?]) · 子模块 VX_dp_ram ×1
- `VX_lane_dispatch__pia9adb508` · 参数 BLOCK_SIZE, NUM_LANES, OUT_BUF, NUM_PORTS, SHFL, IN_DATAW, OUT_DATAW, BLOCK_SIZE_W, NUM_PACKETS, LPID_BITS, LPID_WIDTH, GPID_BITS, GPID_WIDTH, BATCH_COUNT, BATCH_COUNT_W, ISSUE_W, DATA_IN_TMASK_OFF, DATA_IN_OPDS_OFF, OPS_W · input ×3 (clk[1], reset[1], port_base[1])
- `VX_alu_block__pi9ddb7705` · 参数 INSTANCE_ID, BLOCK_STR, NUM_LANES, PARTIAL_BW, PE_COUNT, PE_SEL_BITS, PE_IDX_INT, PE_IDX_MDV · input ×3 (clk[1], reset[1], block_idx[1]) · 子模块 VX_execute_if ×2, VX_result_if ×3, VX_pe_switch ×1, VX_alu_int ×1, VX_alu_muldiv ×1
- `VX_lane_gather__pia11e4226` · 参数 BLOCK_SIZE, NUM_LANES, OUT_BUF, NUM_PORTS, BLOCK_SIZE_W, NUM_PACKETS, LPID_BITS, LPID_WIDTH, DATAW, DATA_WIS_OFF, PORT_W · input ×2 (clk[1], reset[1])
- `VX_lane_dispatch__pi4f927b43` · 参数 BLOCK_SIZE, NUM_LANES, OUT_BUF, NUM_PORTS, SHFL, IN_DATAW, OUT_DATAW, BLOCK_SIZE_W, NUM_PACKETS, LPID_BITS, LPID_WIDTH, GPID_BITS, GPID_WIDTH, BATCH_COUNT, BATCH_COUNT_W, ISSUE_W, DATA_IN_TMASK_OFF, DATA_IN_OPDS_OFF, OPS_W · input ×3 (clk[1], reset[1], port_base[1])
- `VX_lsu_block__pi0c9a625d` · 参数 INSTANCE_ID, NUM_LANES, PID_BITS, LSUQ_SIZEW, REQ_ASHIFT, MEM_ASHIFT, MEM_ADDRW, LMEM_BLK_LSB, LMEM_BLK_BASE, TAG_WIDTH, STK_W, SWZ_STAGE, NUM_PAIRS, PKT_TRACK, PKT_CTR_BITS, SEL_W · input ×3 (clk[1], reset[1], core_id[1]) · output ×3 (sched_empty[1], store_empty[1], busy[1]) · 子模块 VX_result_if ×2, VX_execute_if ×2, VX_elastic_buffer ×4, VX_lsu_sched_if ×1, VX_lsu_mem_path ×1, VX_stream_arb ×1
- `VX_lane_gather__pi48611a9f` · 参数 BLOCK_SIZE, NUM_LANES, OUT_BUF, NUM_PORTS, BLOCK_SIZE_W, NUM_PACKETS, LPID_BITS, LPID_WIDTH, DATAW, DATA_WIS_OFF, PORT_W · input ×2 (clk[1], reset[1])
- `VX_sfu_block__pi0e6d49c8` · 参数 INSTANCE_ID, NUM_LANES, PE_COUNT, PE_SEL_BITS, PE_IDX_WCTL, PE_IDX_CSRS · input ×6 (fcsr_rd_data[8], clk[1], reset[1], core_id[1]) · output ×3 (fcsr_wr_data[8], fcsr_wr_sel[3], fcsr_wid[2]) · 子模块 VX_execute_if ×2, VX_result_if ×2, VX_pe_switch ×1, VX_wctl_unit ×1, VX_dp_ram ×1, VX_csr_unit ×1
- `VX_fpu_block__pi37404b17` · 参数 INSTANCE_ID, NUM_LANES, PARTIAL_BW, TAG_WIDTH, FP64_LANES, FP64_SPLIT, FP64_BATCHES, BATCH_W · input ×3 (clk[1], reset[1], block_idx[1]) · 子模块 VX_index_buffer ×1, VX_fpu_csr_if ×1, VX_pipe_register ×1, VX_elastic_buffer ×1
- `VX_bits_insert__N2f` · 参数 N, S, POS · input ×2 (data_in[47], ins_in[1]) · output ×1 (data_out[48])
- `VX_bits_remove__N30` · 参数 N, S, POS · input ×1 (data_in[48]) · output ×2 (data_out[47], sel_out[1])
- `VX_lsu_agu` · input ×4 (base[32], stride[32], offset[12], pack[2]) · output ×1 (lin_addr[32]) · 子模块 VX_csa_32 ×1
- `VX_lsu_agu_swz` · 参数 PAGE_TABLE_END, OM_APERTURE_BASE · input ×1 (lin_addr[32]) · output ×1 (addr[32])
- `VX_opc_unit` · 参数 INSTANCE_ID, NUM_BANKS, OUT_BUF, REQ_SEL_WIDTH, BANK_SEL_BITS, BANK_SEL_WIDTH, BANK_DATA_WIDTH, BANK_DATA_SIZE, BANK_SIZE, BANK_ADDR_WIDTH, REG_REM_BITS, META_DATAW, OUT_DATAW · input ×2 (clk[1], reset[1]) · 子模块 VX_stream_xbar ×1, VX_nz_iterator ×1, VX_pipe_buffer ×2, VX_elastic_buffer ×1
- `VX_scoreboard_table` · 参数 INSTANCE_ID, NUM_OPDS, XREG_ACC, FFLAGS_CNT_W · input ×19 (wb_rd_onehot[64], wb_uuid[44], wb_PC[32], wb_rd[6]) · output ×1 (operands_ready[1])
- `VX_uop_sequencer` · 参数 INSTANCE_ID, UOP_SEL_W · input ×2 (clk[1], reset[1]) · 子模块 VX_priority_encoder ×1, VX_uop_packld ×1
- `VX_fpu_csr_if`
- `VX_commit_if`
- `VX_decode_if`
- `VX_dispatch_if`
- `VX_onehot_mux__D2e_N4` · 参数 DATAW, N, MODEL, LUT_OPT · input ×2 (sel_in[4], data_in[?]) · output ×1 (data_out[46])
- `VX_sp_ram__pi567bdf44` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×7 (wdata[32], addr[10], wren[4], clk[1]) · output ×1 (rdata[32])
- `VX_sp_ram__pi6b002be4` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×7 (wdata[64], addr[8], clk[1], reset[1]) · output ×1 (rdata[64])
- `VX_sp_ram__pi46ab7abd` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×7 (wdata[64], wren[8], addr[7], clk[1]) · output ×1 (rdata[64])
- `VX_ipdom_stack__W24_D3_WB2` · 参数 WIDTH, DEPTH, NUM_WARPS, WID_W, ADDRW, BRAM_DATAW, BRAM_SIZE, BRAW_ADDRW · input ×7 (d_val[36], wid[2], rd_ptr[2], clk[1]) · output ×5 (q_val[36], q_idx[1], empty[1], full[1]) · 子模块 VX_dp_ram ×1
- `VX_onehot_mux__D20_N6` · 参数 DATAW, N, MODEL, LUT_OPT · input ×2 (sel_in[6], data_in[?]) · output ×1 (data_out[32])
- `VX_pe_switch__pi89bf5b7f` · 参数 PE_COUNT, REQ_OUT_BUF, RSP_OUT_BUF, ARBITER, PE_SEL_BITS, REQ_DATAW, RSP_DATAW · input ×3 (clk[1], reset[1], pe_sel[1]) · 子模块 VX_stream_switch ×1, VX_stream_arb ×1
- `VX_alu_int__pi369013a8` · 参数 INSTANCE_ID, NUM_LANES, LANE_BITS, LANE_WIDTH, WARP_PACKETS, WARP_PID_W, WG_SIZE, RSP_DATAW · input ×3 (clk[1], reset[1], block_idx[1]) · 子模块 VX_elastic_buffer ×1, VX_pipe_register ×1
- `VX_alu_muldiv__pi93414ab1` · 参数 INSTANCE_ID, NUM_LANES, TAG_WIDTH · input ×2 (clk[1], reset[1]) · 子模块 VX_shift_register ×1, VX_elastic_adapter ×1, VX_serial_div ×1, VX_stream_arb ×1
- `VX_lsu_mem_path__pie42654ca` · 参数 INSTANCE_ID, NUM_CLIENTS · input ×2 (clk[1], reset[1]) · output ×3 (sched_empty[1], store_empty[1], busy[1]) · 子模块 VX_lsu_mem_if ×4, VX_lsu_sched_if ×1, VX_lsu_scheduler ×1, VX_lmem_switch ×1, VX_mem_bus_if ×2, VX_lsu_adapter ×1
- `VX_wctl_unit__pi05982fe1` · 参数 INSTANCE_ID, NUM_LANES, PID_BITS, WCTL_WIDTH, LSU_BLOCK_BITS, SH_IDLE, SH_WAIT, SH_DONE, SH_DIRECT · input ×2 (clk[1], reset[1]) · 子模块 VX_find_first ×1, VX_popcount ×2, VX_pipe_register ×1, VX_elastic_buffer ×1
- `VX_csr_unit__pi048ad4c7` · 参数 INSTANCE_ID, NUM_LANES, PID_BITS, LANE_BITS, CTA_READ_LATENCY · input ×5 (fcsr_rd_data[8], clk[1], reset[1], core_id[1]) · output ×3 (fcsr_wr_data[8], fcsr_wr_sel[3], fcsr_wid[2]) · 子模块 VX_csr_data ×1, VX_elastic_buffer ×1
- `VX_fpu_datapath__N4_T4_O3` · 参数 NUM_LANES, TAG_WIDTH, OUT_BUF, FLEN, FMA_LATENCY, FDIV_LATENCY, FSQRT_LATENCY, FMA64_SPLIT_EN, DIVSQRT64_SPLIT_EN · input ×14 (mask_in[4], tag_in[4], op_type[4], frm[3]) · output ×6 (fflags[5], tag_out[4], ready_in[1], has_fflags[1]) · 子模块 VX_fpu_std ×1
- `VX_csr_data` · 参数 INSTANCE_ID, LIVE_CYCLE, LIVE_CYCLE_H, LIVE_INSTRET, LIVE_INSTRET_H, LIVE_THREADS, LIVE_WARPS, LIVE_FFLAGS, LIVE_FRM, LIVE_FCSR, LIVE_CTA_RANK, LIVE_CTA_SIZE, LIVE_BLOCK_ID, LIVE_BLOCK_DIM, LIVE_GRID_DIM, LIVE_LMEM_ADDR, LIVE_CLUSTER, LIVE_ENTRY, LIVE_SATP, LIVE_MTVEC, NUM_LIVE, WR_MSCRATCH, WR_SATP, WR_FFLAGS, WR_FRM, WR_FCSR, WR_MTVEC, WR_TRAP, NUM_WR · input ×12 (req_uuid[44], req_src[32], req_addr[12], fcsr_rd_data[8]) · output ×3 (read_data[32], fcsr_wr_data[8], fcsr_wr_sel[3])
- `VX_uop_packld` · input ×6 (uop_idx[8], clk[1], reset[1], start[1]) · output ×2 (uop_count[8], ibuf_out[?])
- `VX_branch_ctl_if`
- `VX_ibuffer_if`
- `VX_operands_if`
- `VX_scoreboard_if`
- `VX_warp_ctl_if`
- `VX_warp_shared_if`
- `VX_writeback_if`
- `VX_elastic_adapter` · input ×5 (clk[1], reset[1], valid_in[1], ready_out[1]) · output ×3 (ready_in[1], valid_out[1], strobe[1])
- `VX_stream_xbar__pi810e5e71` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, ARBITER, OUT_BUF, MAX_FANOUT, PERF_CTR_BITS, IN_WIDTH, OUT_WIDTH · input ×6 (clk[1], reset[1], valid_in[1], ready_out[1]) · output ×5 (collisions[32], ready_in[1], valid_out[1], data_out[?]) · 子模块 VX_pipe_register ×1, VX_popcount ×1
- `VX_stream_xbar__piabbe1b19` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, ARBITER, OUT_BUF, MAX_FANOUT, PERF_CTR_BITS, IN_WIDTH, OUT_WIDTH · input ×6 (clk[1], reset[1], valid_in[1], ready_out[1]) · output ×5 (collisions[32], ready_in[1], valid_out[1], data_out[?]) · 子模块 VX_pipe_register ×1, VX_popcount ×1
- `VX_stream_xbar__pi1e4c65f8` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, ARBITER, OUT_BUF, MAX_FANOUT, PERF_CTR_BITS, IN_WIDTH, OUT_WIDTH · input ×6 (clk[1], reset[1], valid_in[1], ready_out[1]) · output ×5 (collisions[32], ready_in[1], valid_out[1], data_out[?]) · 子模块 VX_pipe_register ×1, VX_popcount ×1
- `VX_stream_xbar__pi34fe1c3d` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, ARBITER, OUT_BUF, MAX_FANOUT, PERF_CTR_BITS, IN_WIDTH, OUT_WIDTH · input ×6 (valid_in[2], ready_out[2], clk[1], reset[1]) · output ×5 (collisions[32], ready_in[2], valid_out[2], data_out[?]) · 子模块 VX_pipe_register ×1, VX_popcount ×1
- `VX_stream_xbar__pif5a5a87b` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, ARBITER, OUT_BUF, MAX_FANOUT, PERF_CTR_BITS, IN_WIDTH, OUT_WIDTH · input ×6 (valid_in[2], ready_out[2], clk[1], reset[1]) · output ×5 (collisions[32], ready_in[2], valid_out[2], data_out[?]) · 子模块 VX_pipe_register ×1, VX_popcount ×1
- `VX_execute_if__N4` · 参数 NUM_LANES
- `VX_result_if__N4` · 参数 NUM_LANES
- `VX_mux__D20_N4` · 参数 DATAW, N, LN · input ×2 (sel_in[2], data_in[?]) · output ×1 (data_out[32])
- `VX_stream_xbar__N3_Azef7ac116` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, ARBITER, OUT_BUF, MAX_FANOUT, PERF_CTR_BITS, IN_WIDTH, OUT_WIDTH · input ×6 (ready_out[4], valid_in[3], clk[1], reset[1]) · output ×5 (valid_out[4], ready_in[3], collisions[2], data_out[?]) · 子模块 VX_pipe_register ×1, VX_popcount ×1
- `VX_nz_iterator__D4_N1` · 参数 DATAW, KEYW, N, OUT_REG, LPID_WIDTH · input ×5 (clk[1], reset[1], valid_in[1], next[1]) · output ×5 (data_out[4], valid_out[1], pid[1], sop[1])
- `VX_opc_gpr_bank__B40` · 参数 NUM_BANKS, BANK_SIZE, SEL_W, ADDRW, REG_W, BANK_SEL_BITS, BANK_DATA_WIDTH, BANK_DATA_SIZE · input ×13 (wr_byteen[16], wr_addr[6], rd_reg[4], bank_id[2]) · output ×1 (rd_data[?]) · 子模块 VX_dp_ram ×1
- `VX_alu_int_lane__N4` · 参数 NUM_LANES, WG_SIZE, SHIFT_IMM_BITS, WG_BITS · input ×14 (in1[32], in2[32], in2_imm[32], last_in1[32]) · output ×5 (shr_zic_result[32], shr_result_w[32], msc_result[32], msc_result_w[32])
- `VX_alu_shfl_lane__N4` · 参数 NUM_LANES, LANE_BITS · input ×6 (sel[32], self_data[32], tmask[4], lane_id[2]) · output ×1 (result[32])
- `VX_multiplier__pi94993019` · 参数 A_WIDTH, B_WIDTH, R_WIDTH, SIGNED, LATENCY · input ×4 (dataa[33], datab[33], clk[1], enable[1]) · output ×1 (result[66]) · 子模块 VX_pipe_register ×1
- `VX_serial_div__L4` · 参数 WIDTHN, WIDTHD, WIDTHQ, WIDTHR, LANES, SIGN_STEPS, STEPS, CNTRW · input ×6 (clk[1], reset[1], strobe[1], is_signed[1]) · output ×3 (busy[1], quotient[?], remainder[?])
- `VX_lsu_scheduler__pi2491a6c2` · 参数 INSTANCE_ID, NUM_CLIENTS, NUM_LANES, CORE_QUEUE_SIZE, MEM_QUEUE_SIZE, PENDING_SIZE, CLIENT_ID_BITS, SCHED_TAG_WIDTH · input ×2 (clk[1], reset[1]) · output ×1 (empty[1]) · 子模块 VX_mem_scheduler ×1
- `VX_lmem_switch__pia73dcd4b` · 参数 GLOBAL_OUT_BUF, LOCAL_OUT_BUF, RSP_OUT_BUF, ARBITER, REQ_DATAW, RSP_DATAW · input ×2 (clk[1], reset[1]) · 子模块 VX_elastic_buffer ×2, VX_stream_arb ×1
- `VX_lsu_adapter__pi17369660` · 参数 NUM_LANES, DATA_SIZE, TAG_WIDTH, TAG_SEL_BITS, ARBITER, REQ_OUT_BUF, RSP_OUT_BUF, REQ_ADDR_WIDTH, REQ_DATA_WIDTH, RSP_DATA_WIDTH · input ×2 (clk[1], reset[1]) · 子模块 VX_stream_unpack ×1, VX_stream_pack ×1
- `VX_fpu_std__O3` · 参数 NUM_LANES, TAG_WIDTH, OUT_BUF, FLEN, FMA_LATENCY, FDIV_LATENCY, FSQRT_LATENCY, NUM_PES_FMA, NUM_PES_FMA64, NUM_PES_DIV, NUM_PES_CVT, NUM_PES_NCP, FMA64_SPLIT, FMA_HAS_F64, FPU_FMA, FPU_DIVSQRT, FPU_CVT, FPU_NCP, FPU_FMA64, NUM_FPCORES, FPCORES_BITS, CVT_LATENCY, REQ_DATAW, RSP_DATAW · input ×14 (mask_in[4], tag_in[4], op_type[4], frm[3]) · output ×6 (fflags[5], tag_out[4], ready_in[1], has_fflags[1]) · 子模块 VX_stream_switch ×1, VX_stream_arb ×1
- `VX_fdivsqrt_unit` · 参数 LATENCY, FLEN, HAS_D, SUPER_MAN, SUPER_SIG, PRE_LATENCY, INI_LATENCY, CONV_LATENCY, NRM_LATENCY, SCALE_DIV, SCALE_SQRT, W_BITS, CS_BITS, NR_BITS, NR_STAGES, EXP_W, SQRT_LEAD, EXC_LO, FRM_LO, SGN_LO, EXP_LO, QI_LO, QB_LO, DS_LO, W_LO, WC_LO, NRO_LO, SQ_LO, ISD_LO, STAGE_W, INI_SIG_LO, INI_SIGB_LO, INI_EXPD_LO, INI_EXPS_LO, INI_SGND_LO, INI_SGNS_LO, INI_NRO_LO, INI_W0SQ_LO, INI_S0SQ_LO, INI_EXCDV_LO, INI_EXCSQ_LO, INI_FRM_LO, INI_SQRT_LO, INI_ISD_LO, INI_W, SH_W, CONV_W · input ×9 (dataa[32], datab[32], frm[3], fmt[2]) · output ×2 (result[32], fflags[5]) · 子模块 VX_lzc ×2, VX_pipe_register ×4, VX_fp_rounding ×1
- `VX_lsu_sched_if`
- `VX_sched_csr_if`
- `VX_popcount` · 参数 MODEL, N, M · input ×1 (data_in[1]) · output ×1 (data_out[1])
- `VX_serial_div_lane` · 参数 WIDTHN, WIDTHD, WIDTHQ, WIDTHR, SIGN_STEPS, MIN_ND, SUBW, L_WIDTH · input ×8 (numer[32], denom[32], clk[1], strobe[1]) · output ×2 (quotient[32], remainder[32])
- `VX_mem_bus_if__D40_T35` · 参数 DATA_SIZE, ATTR_WIDTH, TAG_WIDTH, ADDR_WIDTH
- `VX_mem_bus_if__D8_T39` · 参数 DATA_SIZE, ATTR_WIDTH, TAG_WIDTH, ADDR_WIDTH
- `VX_mem_bus_if__D40_T30` · 参数 DATA_SIZE, ATTR_WIDTH, TAG_WIDTH, ADDR_WIDTH
- `VX_mem_bus_if__D8_T30` · 参数 DATA_SIZE, ATTR_WIDTH, TAG_WIDTH, ADDR_WIDTH
- `VX_mem_bus_if__D40_T34` · 参数 DATA_SIZE, ATTR_WIDTH, TAG_WIDTH, ADDR_WIDTH
- `VX_stream_arb__D20` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (clk[1], reset[1], valid_in[1], ready_out[1]) · output ×4 (ready_in[1], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_arb__D5` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (clk[1], reset[1], valid_in[1], ready_out[1]) · output ×4 (ready_in[1], valid_out[1], data_out[?], sel_out[?])
- `VX_lsu_mem_if__N4_D4_T2f` · 参数 NUM_LANES, DATA_SIZE, TAG_WIDTH, USER_WIDTH, ADDR_WIDTH
- `VX_mem_bus_if__D8_T38` · 参数 DATA_SIZE, ATTR_WIDTH, TAG_WIDTH, ADDR_WIDTH
- `VX_mem_bus_if__D10_T2d_A6_ABa` · 参数 DATA_SIZE, ATTR_WIDTH, TAG_WIDTH, ADDR_WIDTH
- `VX_mem_bus_if__D10_T2e_A6_ABa` · 参数 DATA_SIZE, ATTR_WIDTH, TAG_WIDTH, ADDR_WIDTH
- `VX_mem_bus_if__D8_T2f` · 参数 DATA_SIZE, ATTR_WIDTH, TAG_WIDTH, ADDR_WIDTH
- `VX_stream_arb__Dae` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (clk[1], reset[1], valid_in[1], ready_out[1]) · output ×4 (ready_in[1], valid_out[1], data_out[?], sel_out[?])
- `VX_mem_bus_if__D40_T33` · 参数 DATA_SIZE, ATTR_WIDTH, TAG_WIDTH, ADDR_WIDTH
- `VX_stream_arb__N2_Da6` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[2], clk[1], reset[1], ready_out[1]) · output ×4 (ready_in[2], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_arb__N2_D70_O2` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[2], clk[1], reset[1], ready_out[1]) · output ×4 (ready_in[2], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_arb__D5b` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (clk[1], reset[1], valid_in[1], ready_out[1]) · output ×4 (ready_in[1], valid_out[1], data_out[?], sel_out[?])
- `VX_mem_bus_if__D4_T2e` · 参数 DATA_SIZE, ATTR_WIDTH, TAG_WIDTH, ADDR_WIDTH
- `VX_mem_bus_if__D4_T2f` · 参数 DATA_SIZE, ATTR_WIDTH, TAG_WIDTH, ADDR_WIDTH
- `VX_stream_arb__piecfe21e8` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[2], clk[1], reset[1], ready_out[1]) · output ×4 (ready_in[2], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_switch__NB2_D234_O3` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS · input ×6 (ready_out[2], clk[1], reset[1], valid_in[1]) · output ×3 (valid_out[2], ready_in[1], data_out[?])
- `VX_popcount__N2` · 参数 MODEL, N, M · input ×1 (data_in[2]) · output ×1 (data_out[2])
- `VX_stream_arb__D79` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (clk[1], reset[1], valid_in[1], ready_out[1]) · output ×4 (ready_in[1], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_arb__D29a` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (clk[1], reset[1], valid_in[1], ready_out[1]) · output ×4 (ready_in[1], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_arb__D230` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (clk[1], reset[1], valid_in[1], ready_out[1]) · output ×4 (ready_in[1], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_arb__Da5` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (clk[1], reset[1], valid_in[1], ready_out[1]) · output ×4 (ready_in[1], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_arb__D70` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (clk[1], reset[1], valid_in[1], ready_out[1]) · output ×4 (ready_in[1], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_arb__D29e` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (clk[1], reset[1], valid_in[1], ready_out[1]) · output ×4 (ready_in[1], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_arb__D234` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (clk[1], reset[1], valid_in[1], ready_out[1]) · output ×4 (ready_in[1], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_arb__pi80f167c7` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[2], clk[1], reset[1], ready_out[1]) · output ×4 (ready_in[2], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_switch__NB2_D78` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS · input ×6 (ready_out[2], clk[1], reset[1], valid_in[1]) · output ×3 (valid_out[2], ready_in[1], data_out[?])
- `VX_stream_switch__N2_NB2_D29f` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS · input ×6 (valid_in[2], ready_out[2], clk[1], reset[1]) · output ×3 (ready_in[2], valid_out[2], data_out[?])
- `VX_stream_arb__N2_NB2_D235` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[2], ready_out[2], clk[1], reset[1]) · output ×4 (ready_in[2], valid_out[2], data_out[?], sel_out[?])
- `VX_stream_arb__N2_NB2_D29f` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[2], ready_out[2], clk[1], reset[1]) · output ×4 (ready_in[2], valid_out[2], data_out[?], sel_out[?])
- `VX_stream_switch__N2_NB4_Da5` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS · input ×6 (ready_out[4], valid_in[2], clk[1], reset[1]) · output ×3 (valid_out[4], ready_in[2], data_out[?])
- `VX_stream_arb__N4_NB2_D70_O3` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[4], ready_out[2], clk[1], reset[1]) · output ×4 (ready_in[4], valid_out[2], data_out[?], sel_out[?])
- `VX_stream_arb__pi167bd9ae` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[2], ready_out[2], clk[1], reset[1]) · output ×4 (ready_in[2], valid_out[2], data_out[?], sel_out[?])
- `VX_stream_arb__pi584ddd54` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[2], ready_out[2], clk[1], reset[1]) · output ×4 (ready_in[2], valid_out[2], data_out[?], sel_out[?])
- `VX_stream_arb__N4_NB2_D29d_O3` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[4], ready_out[2], clk[1], reset[1]) · output ×4 (ready_in[4], valid_out[2], data_out[?], sel_out[?])
- `VX_stream_switch__N2_NB4_D233` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS · input ×6 (ready_out[4], valid_in[2], clk[1], reset[1]) · output ×3 (valid_out[4], ready_in[2], data_out[?])
- `VX_popcount__N4` · 参数 MODEL, N, M · input ×1 (data_in[4]) · output ×1 (data_out[3])
- `VX_stream_arb__N3_Dea` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[3], clk[1], reset[1], ready_out[1]) · output ×4 (ready_in[3], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_arb__pi95cf5682` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[2], clk[1], reset[1], ready_out[1]) · output ×4 (ready_in[2], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_arb__pib33be026` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[2], clk[1], reset[1], ready_out[1]) · output ×4 (ready_in[2], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_switch__NB2_D6f` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS · input ×6 (ready_out[2], clk[1], reset[1], valid_in[1]) · output ×3 (valid_out[2], ready_in[1], data_out[?])
- `VX_stream_arb__D207` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (clk[1], reset[1], valid_in[1], ready_out[1]) · output ×4 (ready_in[1], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_arb__pi2903df7a` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[2], clk[1], reset[1], ready_out[1]) · output ×4 (ready_in[2], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_switch__D205_NB2` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS · input ×6 (ready_out[2], clk[1], reset[1], valid_in[1]) · output ×3 (valid_out[2], ready_in[1], data_out[?])
- `VX_stream_arb__N2_De6_O3` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[2], clk[1], reset[1], ready_out[1]) · output ×4 (ready_in[2], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_arb__pica57275e` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[2], clk[1], reset[1], ready_out[1]) · output ×4 (ready_in[2], valid_out[1], data_out[?], sel_out[?])
- `VX_lsu_mem_if__N2_D8_T2f` · 参数 NUM_LANES, DATA_SIZE, TAG_WIDTH, USER_WIDTH, ADDR_WIDTH
- `VX_transpose__N2_M2` · 参数 DATAW, N, M · input ×1 (data_in[?]) · output ×1 (data_out[?])
- `VX_stream_arb__N2_D230_O2` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[2], clk[1], reset[1], ready_out[1]) · output ×4 (ready_in[2], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_arb__N2_D29a_O2` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[2], clk[1], reset[1], ready_out[1]) · output ×4 (ready_in[2], valid_out[1], data_out[?], sel_out[?])
- `VX_transpose__N4_M3` · 参数 DATAW, N, M · input ×1 (data_in[?]) · output ×1 (data_out[?])
- `VX_transpose__N3_M4` · 参数 DATAW, N, M · input ×1 (data_in[?]) · output ×1 (data_out[?])
- `VX_stream_arb__pi29d0656c` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[3], clk[1], reset[1], ready_out[1]) · output ×4 (ready_in[3], valid_out[1], data_out[?], sel_out[?])
- `VX_popcount__N3` · 参数 MODEL, N, M · input ×1 (data_in[3]) · output ×1 (data_out[2])
- `VX_mem_scheduler__pi786c909c` · 参数 INSTANCE_ID, CORE_REQS, MEM_CHANNELS, WORD_SIZE, LINE_SIZE, ADDR_WIDTH, USER_WIDTH, TAG_WIDTH, UUID_WIDTH, CORE_QUEUE_SIZE, MEM_QUEUE_SIZE, PENDING_SIZE, RSP_PARTIAL, RW_ENABLE, CORE_OUT_BUF, MEM_OUT_BUF, LUTRAM, REQQ_LUTRAM, IBUF_FREE_REG, WORD_WIDTH, LINE_WIDTH, COALESCE_ENABLE, PER_LINE_REQS, MERGED_REQS, MEM_BATCHES, MEM_BATCH_BITS, MEM_QUEUE_ADDRW, MEM_ADDR_WIDTH, MEM_TAG_WIDTH, PENDING_ADDRW, BATCH_SEL_WIDTH, STALL_TIMEOUT, TAG_ID_WIDTH, REQQ_TAG_WIDTH, MERGED_TAG_WIDTH, CORE_CHANNELS, CORE_BATCHES, CORE_BATCH_BITS · input ×16 (core_req_tag[118], mem_rsp_tag[47], core_req_mask[4], mem_rsp_mask[4]) · output ×20 (core_rsp_tag[118], mem_req_tag[47], core_rsp_mask[4], mem_req_mask[4]) · 子模块 VX_index_buffer ×1, VX_elastic_buffer ×2
- `VX_stream_arb__pide2db944` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[2], clk[1], reset[1], ready_out[1]) · output ×4 (ready_in[2], valid_out[1], data_out[?], sel_out[?])
- `VX_stream_unpack__pi5e16995f` · 参数 NUM_REQS, DATA_WIDTH, TAG_WIDTH, OUT_BUF · input ×7 (tag_in[47], mask_in[2], ready_out[2], clk[1]) · output ×4 (valid_out[2], ready_in[1], data_out[?], tag_out[?])
- `VX_stream_pack__N2_D40_T2f_TB3` · 参数 NUM_REQS, DATA_WIDTH, TAG_WIDTH, TAG_SEL_BITS, ARBITER, OUT_BUF · input ×6 (valid_in[2], clk[1], reset[1], ready_out[1]) · output ×5 (tag_out[47], ready_in[2], mask_out[2], valid_out[1])
- `VX_stream_switch__D194_NB4` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS · input ×6 (ready_out[4], clk[1], reset[1], valid_in[1]) · output ×3 (valid_out[4], ready_in[1], data_out[?])
- `VX_pe_serializer__pi798c22db` · 参数 NUM_LANES, NUM_PES, LATENCY, DATA_IN_WIDTH, DATA_OUT_WIDTH, SHARED_WIDTH, TAG_WIDTH, PE_REG, OUT_BUF, PE_ENABLES, SHARED_WIDTH_S, TAG_WIDTH_S, DEPTH, BATCH_SIZE, TAG_REG, SHIFT_TAGW, OUT_BYPASS, NUM_TAPS · input ×9 (shared_in[10], mask_in[4], tag_in[4], clk[1]) · output ×9 (pe_shared_out[10], pe_mask_out[4], mask_out[4], tag_out[4]) · 子模块 VX_pipe_register ×1
- `VX_fma_unit__L8` · 参数 LATENCY, MAN_BITS, EXP_BITS, USE_DSP, SUBNORM_ENABLE, EXCEPT_ENABLE, VENDOR_OK, IS_F32, IS_F64, W, XIL_FMA_LATENCY, XIL_FMA64_LATENCY, VENDOR_F64, VENDOR_LATENCY, USE_VENDOR_IP · input ×10 (dataa[32], datab[32], datac[32], op_type[4]) · output ×2 (result[32], fflags[5])
- `VX_pe_serializer__pi728c74ab` · 参数 NUM_LANES, NUM_PES, LATENCY, DATA_IN_WIDTH, DATA_OUT_WIDTH, SHARED_WIDTH, TAG_WIDTH, PE_REG, OUT_BUF, PE_ENABLES, SHARED_WIDTH_S, TAG_WIDTH_S, DEPTH, BATCH_SIZE, TAG_REG, SHIFT_TAGW, OUT_BYPASS, NUM_TAPS · input ×9 (shared_in[6], mask_in[4], tag_in[4], clk[1]) · output ×9 (pe_shared_out[6], pe_mask_out[4], mask_out[4], tag_out[4]) · 子模块 VX_pipe_register ×1
- `VX_pe_serializer__pi7303d7ce` · 参数 NUM_LANES, NUM_PES, LATENCY, DATA_IN_WIDTH, DATA_OUT_WIDTH, SHARED_WIDTH, TAG_WIDTH, PE_REG, OUT_BUF, PE_ENABLES, SHARED_WIDTH_S, TAG_WIDTH_S, DEPTH, BATCH_SIZE, TAG_REG, SHIFT_TAGW, OUT_BYPASS, NUM_TAPS · input ×9 (shared_in[11], mask_in[4], tag_in[4], clk[1]) · output ×9 (pe_shared_out[11], pe_mask_out[4], mask_out[4], tag_out[4]) · 子模块 VX_pipe_register ×1
- `VX_fcvt_unit__R20_O1` · 参数 LATENCY, FLEN, REGW, OUT_REG, SUBNORM_ENABLE, EXCEPT_ENABLE, HALF_ENABLE, F32_EXP, F32_MAN, F32_BIAS, F64_EXP, F64_MAN, F64_BIAS, F16_EXP, F16_MAN, F16_BIAS, HAS_D, HAS_H, SUPER_MAN, SUPER_EXP, S_MAN_WIDTH, S_EXP_WIDTH, LZC_RESULT_WIDTH, ALIGN_SH_WIDTH, HAS_I64, STG2_CYC, SRC_OFF_S, SRC_OFF_D, SRC_OFF_H · input ×12 (dataa[32], frm[3], src_fmt[2], dst_fmt[2]) · output ×2 (result[32], fflags[5]) · 子模块 VX_fp_classifier ×1, VX_pipe_register ×6, VX_lzc ×1, VX_fp_rounding ×1
- `VX_pe_serializer__pi9f66c7b8` · 参数 NUM_LANES, NUM_PES, LATENCY, DATA_IN_WIDTH, DATA_OUT_WIDTH, SHARED_WIDTH, TAG_WIDTH, PE_REG, OUT_BUF, PE_ENABLES, SHARED_WIDTH_S, TAG_WIDTH_S, DEPTH, BATCH_SIZE, TAG_REG, SHIFT_TAGW, OUT_BYPASS, NUM_TAPS · input ×9 (shared_in[9], mask_in[4], tag_in[4], clk[1]) · output ×9 (pe_shared_out[9], pe_mask_out[4], mask_out[4], tag_out[4]) · 子模块 VX_pipe_register ×1
- `VX_fncp_unit__L2_R20_O1` · 参数 LATENCY, FLEN, REGW, OUT_REG, F32_EXP, F32_MAN, F64_EXP, F64_MAN, HAS_D, F32_CANON_QNAN, NEG_INF, NEG_NORM, NEG_SUBNORM, NEG_ZERO, POS_ZERO, POS_SUBNORM, POS_NORM, POS_INF, QUT_NAN · input ×9 (dataa[32], datab[32], op_type[4], frm[3]) · output ×2 (result[32], fflags[5]) · 子模块 VX_fp_classifier ×2, VX_pipe_register ×2
- `VX_stream_arb__N4_D8a_O3` · 参数 NUM_INPUTS, NUM_OUTPUTS, DATAW, STICKY, ARBITER, MAX_FANOUT, OUT_BUF, NUM_REQS, SEL_COUNT, LOG_NUM_REQS, NUM_REQS_W · input ×5 (valid_in[4], clk[1], reset[1], ready_out[1]) · output ×4 (ready_in[4], valid_out[1], data_out[?], sel_out[?])
- `VX_bypass_buffer__pi0369fa35` · 参数 DATAW, PASSTHRU · input ×5 (data_in[175], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[175], ready_in[1], valid_out[1])
- `VX_bypass_buffer__pi257287bb` · 参数 DATAW, PASSTHRU · input ×5 (data_in[167], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[167], ready_in[1], valid_out[1])
- `VX_bypass_buffer__D4d` · 参数 DATAW, PASSTHRU · input ×5 (data_in[77], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[77], ready_in[1], valid_out[1])
- `VX_shift_register__D69_DB3_R1` · 参数 DATAW, RESETW, DEPTH, NUM_TAPS, TAP_START, TAP_STRIDE, INIT_VALUE · input ×4 (data_in[105], clk[1], reset[1], enable[1]) · output ×1 (data_out[?])
- `VX_mem_coalescer__pie67fc6d6` · 参数 INSTANCE_ID, NUM_REQS, ADDR_WIDTH, USER_WIDTH, DATA_IN_SIZE, DATA_OUT_SIZE, TAG_WIDTH, UUID_WIDTH, QUEUE_SIZE, IBUF_FREE_REG, PERF_CTR_BITS, DATA_IN_WIDTH, DATA_OUT_WIDTH, DATA_RATIO, DATA_RATIO_W, OUT_REQS, OUT_ADDR_WIDTH, QUEUE_ADDRW, OUT_TAG_WIDTH, TAG_ID_WIDTH, IBUF_DATA_WIDTH, STATE_WAIT, STATE_SEND · input ×17 (in_req_tag[47], out_rsp_tag[47], in_req_mask[4], out_rsp_mask[2]) · output ×16 (in_rsp_tag[47], out_req_tag[47], misses[44], in_rsp_mask[4]) · 子模块 VX_pipe_register ×1, VX_index_buffer ×1
- `VX_shift_register__pie7797b10` · 参数 DATAW, RESETW, DEPTH, NUM_TAPS, TAP_START, TAP_STRIDE, INIT_VALUE · input ×4 (data_in[9], clk[1], reset[1], enable[1]) · output ×1 (data_out[?])
- `VX_bypass_buffer__D9c` · 参数 DATAW, PASSTHRU · input ×5 (data_in[156], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[156], ready_in[1], valid_out[1])
- `VX_fma_unit_rtl__L8` · 参数 LATENCY, MAN_BITS, EXP_BITS, USE_DSP, SUBNORM_ENABLE, EXCEPT_ENABLE, INI_LATENCY, ALN_LATENCY, ACC_LATENCY, NRM_LATENCY, RND_LATENCY, MUL_LATENCY, FLOAT_BITS, EXP_IWIDTH, EXP_BIAS, EXP_MAX, SIG_BITS, PROD_BITS, ALN_BITS, ACC_BITS, LZC_BITS, NORM_WIN_BITS, DAZ, INI_DATAW, SPLIT_MUL, SIDE_W, SHIFT_BITS, FINE_BITS, ALN_DATAW, ACC_DATAW, EXP_ADJ, SH_W, STICK_IDX, NRM_DATAW, RND1_DATAW · input ×10 (dataa[32], datab[32], datac[32], op_type[4]) · output ×2 (result[32], fflags[5]) · 子模块 VX_fp_classifier ×3, VX_pipe_register ×7, VX_lzc ×1
- `VX_shift_register__pi6f241eb1` · 参数 DATAW, RESETW, DEPTH, NUM_TAPS, TAP_START, TAP_STRIDE, INIT_VALUE · input ×4 (data_in[9], clk[1], reset[1], enable[1]) · output ×1 (data_out[?])
- `VX_fp_rounding__D18` · 参数 DAT_WIDTH · input ×5 (abs_value_i[24], rnd_mode_i[3], round_sticky_bits_i[2], sign_i[1]) · output ×4 (abs_rounded_o[24], sign_o[1], exact_zero_o[1], round_up_o[1])
- `VX_shift_register__pi2b8cf92d` · 参数 DATAW, RESETW, DEPTH, NUM_TAPS, TAP_START, TAP_STRIDE, INIT_VALUE · input ×4 (data_in[9], clk[1], reset[1], enable[1]) · output ×1 (data_out[?])
- `VX_fp_rounding__D20` · 参数 DAT_WIDTH · input ×5 (abs_value_i[32], rnd_mode_i[3], round_sticky_bits_i[2], sign_i[1]) · output ×4 (abs_rounded_o[32], sign_o[1], exact_zero_o[1], round_up_o[1])
- `VX_shift_register__pi0ce74667` · 参数 DATAW, RESETW, DEPTH, NUM_TAPS, TAP_START, TAP_STRIDE, INIT_VALUE · input ×4 (data_in[9], clk[1], reset[1], enable[1]) · output ×1 (data_out[?])
- `VX_fp_classifier` · 参数 MAN_BITS, EXP_BITS · input ×2 (man_i[23], exp_i[8]) · output ×1 (clss_o[?])
- `VX_index_buffer__D66_Sa` · 参数 DATAW, SIZE, LUTRAM, FREE_REG, ADDRW · input ×6 (write_data[102], read_addr[4], clk[1], reset[1]) · output ×4 (read_data[102], write_addr[4], empty[1], full[1]) · 子模块 VX_allocator ×1, VX_dp_ram ×1
- `VX_index_buffer__D4a_S8_L1` · 参数 DATAW, SIZE, LUTRAM, FREE_REG, ADDRW · input ×6 (write_data[74], read_addr[3], clk[1], reset[1]) · output ×4 (read_data[74], write_addr[3], empty[1], full[1]) · 子模块 VX_allocator ×1, VX_dp_ram ×1
- `VX_index_buffer__Db_S8_F1` · 参数 DATAW, SIZE, LUTRAM, FREE_REG, ADDRW · input ×6 (write_data[11], read_addr[3], clk[1], reset[1]) · output ×4 (read_data[11], write_addr[3], empty[1], full[1]) · 子模块 VX_allocator ×1, VX_dp_ram ×1
- `VX_wallace_mul__N18_P30` · 参数 N, P, CPA_KS · input ×2 (a[24], b[24]) · output ×1 (p[48]) · 子模块 VX_csa_tree ×1, VX_ks_adder ×1
- `VX_allocator__Sa` · 参数 SIZE, FREE_REG, ADDRW · input ×5 (release_addr[4], clk[1], reset[1], acquire_en[1]) · output ×3 (acquire_addr[4], empty[1], full[1]) · 子模块 VX_priority_encoder ×1
- `VX_allocator__S8` · 参数 SIZE, FREE_REG, ADDRW · input ×5 (release_addr[3], clk[1], reset[1], acquire_en[1]) · output ×3 (acquire_addr[3], empty[1], full[1]) · 子模块 VX_priority_encoder ×1
- `VX_allocator__S8_F1` · 参数 SIZE, FREE_REG, ADDRW · input ×5 (release_addr[3], clk[1], reset[1], acquire_en[1]) · output ×3 (acquire_addr[3], empty[1], full[1]) · 子模块 VX_priority_encoder ×1
- `VX_csa_tree__N18_W30_S30` · 参数 N, W, K, BAL, S, CLUSTER_W, NUM_CLUSTERS, TOP_N, DEPTH, MAX_WN, WN · input ×1 (operands[?]) · output ×2 (sum[48], carry[48])
- `VX_ks_adder__N30` · 参数 N, BYPASS · input ×3 (dataa[48], datab[48], cin[1]) · output ×2 (sum[48], cout[1])
- `VX_csa_block__N6_W30_S38` · 参数 N, W, S, LEVELS_4TO2, TOTAL_LEVELS, WN_CALC, WN · input ×1 (operands[?]) · output ×2 (sum[56], carry[56])
- `VX_csa_32__N20` · 参数 N, WIDTH_O · input ×3 (a[32], b[32], c[32]) · output ×2 (sum[34], carry[34])
- `VX_csa_42__N38_W3a` · 参数 N, WIDTH_O · input ×4 (a[56], b[56], c[56], d[56]) · output ×2 (sum[58], carry[58])
- `VX_csa_42__N3a_W3c` · 参数 N, WIDTH_O · input ×4 (a[58], b[58], c[58], d[58]) · output ×2 (sum[60], carry[60])
- `VX_csa_42__N30_W32` · 参数 N, WIDTH_O · input ×4 (a[48], b[48], c[48], d[48]) · output ×2 (sum[50], carry[50])
- `VX_csa_42__N31_W33` · 参数 N, WIDTH_O · input ×4 (a[49], b[49], c[49], d[49]) · output ×2 (sum[51], carry[51])
- `FullAdder` · input ×3 (a[1], b[1], cin[1]) · output ×2 (sum[1], cout[1])
- `counter_5to3` · input ×5 (x1[1], x2[1], x3[1], x4[1]) · output ×3 (sum[1], carry[1], cout[1])
- `VX_elastic_buffer__D163_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[355], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[355], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D2d_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[45], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[45], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D3_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[3], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[3], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D230_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[560], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[560], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D3b_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[59], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[59], ready_in[1], valid_out[1])
- `VX_elastic_buffer__pi14a3f285` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[560], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[560], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D33_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[51], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[51], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D7b_S2` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[123], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[123], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D75_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[117], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[117], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D56_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[86], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[86], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D54_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[84], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[84], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D4c_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[76], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[76], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D9d_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[157], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[157], ready_in[1], valid_out[1])
- `VX_elastic_buffer__Dfc_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[252], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[252], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D9f_S4_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[159], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[159], ready_in[1], valid_out[1])
- `VX_generic_arbiter__pidd1504e1` · 参数 NUM_REQS, TYPE, STICKY, LOG_NUM_REQS · input ×4 (requests[4], clk[1], reset[1], grant_ready[1]) · output ×3 (grant_onehot[4], grant_index[2], grant_valid[1])
- `VX_elastic_buffer__D99_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[153], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[153], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D205_S4_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[517], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[517], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D205_S4` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[517], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[517], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D205_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[517], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[517], ready_in[1], valid_out[1])
- `VX_elastic_buffer__De6_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[230], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[230], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D205_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[517], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[517], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D285_S2` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[645], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[645], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D305_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[773], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[773], ready_in[1], valid_out[1])
- `VX_elastic_buffer__De6_S2` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[230], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[230], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D66_S2` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[102], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[102], ready_in[1], valid_out[1])
- `VX_elastic_buffer__De6_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[230], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[230], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D207_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[519], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[519], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D10e` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[270], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[270], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D6a_S2` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[106], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[106], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D230_S2` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[560], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[560], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D79_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[121], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[121], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D29b_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[667], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[667], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D178_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[376], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[376], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D20_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[32], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[32], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D5_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[5], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[5], ready_in[1], valid_out[1])
- `VX_elastic_buffer__Dae_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[174], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[174], ready_in[1], valid_out[1])
- `VX_generic_arbiter__pidc95dc48` · 参数 NUM_REQS, TYPE, STICKY, LOG_NUM_REQS · input ×4 (requests[2], clk[1], reset[1], grant_ready[1]) · output ×3 (grant_onehot[2], grant_index[1], grant_valid[1])
- `VX_elastic_buffer__Da7_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[167], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[167], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D71_S2` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[113], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[113], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D5b_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[91], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[91], ready_in[1], valid_out[1])
- `VX_generic_arbiter__N2` · 参数 NUM_REQS, TYPE, STICKY, LOG_NUM_REQS · input ×4 (requests[2], clk[1], reset[1], grant_ready[1]) · output ×3 (grant_onehot[2], grant_index[1], grant_valid[1])
- `VX_elastic_buffer__D29f_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[671], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[671], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D234_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[564], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[564], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D79_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[121], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[121], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D29a_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[666], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[666], ready_in[1], valid_out[1])
- `VX_elastic_buffer__Da5_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[165], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[165], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D70_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[112], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[112], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D29e_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[670], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[670], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D234_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[564], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[564], ready_in[1], valid_out[1])
- `VX_generic_arbiter__N2_S1` · 参数 NUM_REQS, TYPE, STICKY, LOG_NUM_REQS · input ×4 (requests[2], clk[1], reset[1], grant_ready[1]) · output ×3 (grant_onehot[2], grant_index[1], grant_valid[1])
- `VX_elastic_buffer__Dae_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[174], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[174], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D78_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[120], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[120], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D29f_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[671], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[671], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D235_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[565], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[565], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D71_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[113], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[113], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D29e_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[670], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[670], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D233_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[563], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[563], ready_in[1], valid_out[1])
- `VX_generic_arbiter__pidbfa43d7` · 参数 NUM_REQS, TYPE, STICKY, LOG_NUM_REQS · input ×4 (requests[3], clk[1], reset[1], grant_ready[1]) · output ×3 (grant_onehot[3], grant_index[2], grant_valid[1])
- `VX_elastic_buffer__Dec_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[236], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[236], ready_in[1], valid_out[1])
- `VX_elastic_buffer__Deb_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[235], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[235], ready_in[1], valid_out[1])
- `VX_elastic_buffer__Da5_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[165], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[165], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D6f_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[111], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[111], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D207_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[519], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[519], ready_in[1], valid_out[1])
- `VX_elastic_buffer__De7_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[231], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[231], ready_in[1], valid_out[1])
- `VX_elastic_buffer__De7_S2` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[231], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[231], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D231_S2` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[561], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[561], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D29b_S2` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[667], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[667], ready_in[1], valid_out[1])
- `VX_generic_arbiter__N3` · 参数 NUM_REQS, TYPE, STICKY, LOG_NUM_REQS · input ×4 (requests[3], clk[1], reset[1], grant_ready[1]) · output ×3 (grant_onehot[3], grant_index[2], grant_valid[1])
- `VX_elastic_buffer__D6_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[6], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[6], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D178_S4_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[376], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[376], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D178_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[376], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[376], ready_in[1], valid_out[1])
- `VX_elastic_buffer__Dfc_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[252], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[252], ready_in[1], valid_out[1])
- `VX_elastic_buffer__Db4_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[180], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[180], ready_in[1], valid_out[1])
- `VX_elastic_buffer__Da4_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[164], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[164], ready_in[1], valid_out[1])
- `VX_elastic_buffer__Db1_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[177], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[177], ready_in[1], valid_out[1])
- `VX_elastic_buffer__D194_S0` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[404], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[404], ready_in[1], valid_out[1])
- `VX_generic_arbiter__pi21120086` · 参数 NUM_REQS, TYPE, STICKY, LOG_NUM_REQS · input ×4 (requests[4], clk[1], reset[1], grant_ready[1]) · output ×3 (grant_onehot[4], grant_index[2], grant_valid[1])
- `VX_elastic_buffer__D8c_S2_O1` · 参数 DATAW, SIZE, OUT_REG, LUTRAM · input ×5 (data_in[140], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[140], ready_in[1], valid_out[1])
- `VX_fifo_queue__D29a_DB4_A2` · 参数 DATAW, DEPTH, ALM_FULL, ALM_EMPTY, OUT_REG, LUTRAM, SIZEW · input ×5 (data_in[666], clk[1], reset[1], push[1]) · output ×6 (data_out[666], size[3], empty[1], alm_empty[1]) · 子模块 VX_pending_size ×1
- `VX_fifo_queue__D299_DB10_Ae_O1` · 参数 DATAW, DEPTH, ALM_FULL, ALM_EMPTY, OUT_REG, LUTRAM, SIZEW · input ×5 (data_in[665], clk[1], reset[1], push[1]) · output ×6 (data_out[665], size[5], empty[1], alm_empty[1]) · 子模块 VX_pending_size ×1
- `VX_fifo_queue__D4_DB4_A2_O1` · 参数 DATAW, DEPTH, ALM_FULL, ALM_EMPTY, OUT_REG, LUTRAM, SIZEW · input ×5 (data_in[4], clk[1], reset[1], push[1]) · output ×6 (data_out[4], size[3], empty[1], alm_empty[1]) · 子模块 VX_pending_size ×1
- `VX_fifo_queue__Db4_DB8_L1` · 参数 DATAW, DEPTH, ALM_FULL, ALM_EMPTY, OUT_REG, LUTRAM, SIZEW · input ×5 (data_in[180], clk[1], reset[1], push[1]) · output ×6 (data_out[180], size[4], empty[1], alm_empty[1]) · 子模块 VX_pending_size ×1
- `VX_pipe_buffer__D9f` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[159], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[159], ready_in[1], valid_out[1])
- `VX_pipe_buffer__Da4_R1` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[164], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[164], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D93_R1` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[147], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[147], ready_in[1], valid_out[1])
- `VX_stream_buffer__pia07741f1` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[59], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[59], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D3b_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[59], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[59], ready_in[1], valid_out[1])
- `VX_fifo_queue__pi33bea95c` · 参数 DATAW, DEPTH, ALM_FULL, ALM_EMPTY, OUT_REG, LUTRAM, SIZEW · input ×5 (data_in[560], clk[1], reset[1], push[1]) · output ×6 (data_out[560], size[3], empty[1], alm_empty[1]) · 子模块 VX_pending_size ×1
- `VX_pipe_buffer__D230_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[560], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[560], ready_in[1], valid_out[1])
- `VX_stream_buffer__pif6da9fc0` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[51], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[51], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D33_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[51], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[51], ready_in[1], valid_out[1])
- `VX_stream_buffer__D7b` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[123], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[123], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D7b_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[123], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[123], ready_in[1], valid_out[1])
- `VX_stream_buffer__piad2c231e` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[117], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[117], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D75_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[117], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[117], ready_in[1], valid_out[1])
- `VX_stream_buffer__pif678e4de` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[86], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[86], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D56_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[86], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[86], ready_in[1], valid_out[1])
- `VX_stream_buffer__pi50d3a7aa` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[84], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[84], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D54_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[84], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[84], ready_in[1], valid_out[1])
- `VX_stream_buffer__picd3c108c` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[76], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[76], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D4c_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[76], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[76], ready_in[1], valid_out[1])
- `VX_stream_buffer__pi5c2b8d17` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[252], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[252], ready_in[1], valid_out[1])
- `VX_pipe_buffer__Dfc_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[252], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[252], ready_in[1], valid_out[1])
- `VX_fifo_queue__pie6d3b175` · 参数 DATAW, DEPTH, ALM_FULL, ALM_EMPTY, OUT_REG, LUTRAM, SIZEW · input ×5 (data_in[159], clk[1], reset[1], push[1]) · output ×6 (data_out[159], size[3], empty[1], alm_empty[1]) · 子模块 VX_pending_size ×1
- `VX_pipe_buffer__D9f_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[159], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[159], ready_in[1], valid_out[1])
- `VX_rr_arbiter__N4_S1` · 参数 NUM_REQS, MODEL, LOG_NUM_REQS, STICKY, LUT_OPT, OR_TREE · input ×4 (requests[4], clk[1], reset[1], grant_ready[1]) · output ×3 (grant_onehot[4], grant_index[2], grant_valid[1])
- `VX_stream_buffer__pi7cfec293` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[153], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[153], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D99_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[153], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[153], ready_in[1], valid_out[1])
- `VX_fifo_queue__pidb3aaeb9` · 参数 DATAW, DEPTH, ALM_FULL, ALM_EMPTY, OUT_REG, LUTRAM, SIZEW · input ×5 (data_in[517], clk[1], reset[1], push[1]) · output ×6 (data_out[517], size[3], empty[1], alm_empty[1]) · 子模块 VX_pending_size ×1
- `VX_pipe_buffer__D205_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[517], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[517], ready_in[1], valid_out[1])
- `VX_fifo_queue__D205_DB4` · 参数 DATAW, DEPTH, ALM_FULL, ALM_EMPTY, OUT_REG, LUTRAM, SIZEW · input ×5 (data_in[517], clk[1], reset[1], push[1]) · output ×6 (data_out[517], size[3], empty[1], alm_empty[1]) · 子模块 VX_pending_size ×1
- `VX_stream_buffer__pi43b4456d` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[517], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[517], ready_in[1], valid_out[1])
- `VX_stream_buffer__D285` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[645], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[645], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D285_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[645], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[645], ready_in[1], valid_out[1])
- `VX_stream_buffer__De6` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[230], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[230], ready_in[1], valid_out[1])
- `VX_pipe_buffer__De6_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[230], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[230], ready_in[1], valid_out[1])
- `VX_stream_buffer__D66` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[102], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[102], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D66_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[102], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[102], ready_in[1], valid_out[1])
- `VX_stream_buffer__pi5358faa7` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[230], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[230], ready_in[1], valid_out[1])
- `VX_stream_buffer__pi542273b8` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[519], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[519], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D207_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[519], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[519], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D10e` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[270], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[270], ready_in[1], valid_out[1])
- `VX_stream_buffer__D6a` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[106], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[106], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D6a_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[106], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[106], ready_in[1], valid_out[1])
- `VX_stream_buffer__D230` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[560], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[560], ready_in[1], valid_out[1])
- `VX_stream_buffer__pi317fdc55` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[121], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[121], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D79_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[121], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[121], ready_in[1], valid_out[1])
- `VX_stream_buffer__pibcecfb32` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[667], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[667], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D29b_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[667], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[667], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D178` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[376], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[376], ready_in[1], valid_out[1])
- `VX_rr_arbiter__N2` · 参数 NUM_REQS, MODEL, LOG_NUM_REQS, STICKY, LUT_OPT, OR_TREE · input ×4 (requests[2], clk[1], reset[1], grant_ready[1]) · output ×3 (grant_onehot[2], grant_index[1], grant_valid[1])
- `VX_stream_buffer__D71` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[113], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[113], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D71_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[113], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[113], ready_in[1], valid_out[1])
- `VX_priority_arbiter__N2` · 参数 NUM_REQS, STICKY, LOG_NUM_REQS · input ×4 (requests[2], clk[1], reset[1], grant_ready[1]) · output ×3 (grant_onehot[2], grant_index[1], grant_valid[1])
- `VX_stream_buffer__pi6a636851` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[671], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[671], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D29f_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[671], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[671], ready_in[1], valid_out[1])
- `VX_stream_buffer__pi0bc07668` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[564], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[564], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D234_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[564], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[564], ready_in[1], valid_out[1])
- `VX_priority_arbiter__N2_S1` · 参数 NUM_REQS, STICKY, LOG_NUM_REQS · input ×4 (requests[2], clk[1], reset[1], grant_ready[1]) · output ×3 (grant_onehot[2], grant_index[1], grant_valid[1])
- `VX_stream_buffer__pi1413c28b` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[174], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[174], ready_in[1], valid_out[1])
- `VX_pipe_buffer__Dae_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[174], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[174], ready_in[1], valid_out[1])
- `VX_stream_buffer__pia7c6e176` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[113], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[113], ready_in[1], valid_out[1])
- `VX_stream_buffer__pif9b1784f` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[670], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[670], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D29e_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[670], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[670], ready_in[1], valid_out[1])
- `VX_rr_arbiter__N3` · 参数 NUM_REQS, MODEL, LOG_NUM_REQS, STICKY, LUT_OPT, OR_TREE · input ×4 (requests[3], clk[1], reset[1], grant_ready[1]) · output ×3 (grant_onehot[3], grant_index[2], grant_valid[1])
- `VX_pipe_buffer__Deb` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[235], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[235], ready_in[1], valid_out[1])
- `VX_stream_buffer__pi268f25fa` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[165], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[165], ready_in[1], valid_out[1])
- `VX_pipe_buffer__Da5_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[165], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[165], ready_in[1], valid_out[1])
- `VX_stream_buffer__pi326b6607` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[231], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[231], ready_in[1], valid_out[1])
- `VX_pipe_buffer__De7_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[231], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[231], ready_in[1], valid_out[1])
- `VX_stream_buffer__De7` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[231], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[231], ready_in[1], valid_out[1])
- `VX_stream_buffer__D231` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[561], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[561], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D231_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[561], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[561], ready_in[1], valid_out[1])
- `VX_stream_buffer__D29b` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[667], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[667], ready_in[1], valid_out[1])
- `VX_priority_arbiter__N3` · 参数 NUM_REQS, STICKY, LOG_NUM_REQS · input ×4 (requests[3], clk[1], reset[1], grant_ready[1]) · output ×3 (grant_onehot[3], grant_index[2], grant_valid[1])
- `VX_fifo_queue__pie6b32489` · 参数 DATAW, DEPTH, ALM_FULL, ALM_EMPTY, OUT_REG, LUTRAM, SIZEW · input ×5 (data_in[376], clk[1], reset[1], push[1]) · output ×6 (data_out[376], size[3], empty[1], alm_empty[1]) · 子模块 VX_pending_size ×1
- `VX_pipe_buffer__D178_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[376], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[376], ready_in[1], valid_out[1])
- `VX_pipe_buffer__Db4` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[180], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[180], ready_in[1], valid_out[1])
- `VX_stream_buffer__piea845cae` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[164], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[164], ready_in[1], valid_out[1])
- `VX_pipe_buffer__Da4_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[164], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[164], ready_in[1], valid_out[1])
- `VX_rr_arbiter__N4` · 参数 NUM_REQS, MODEL, LOG_NUM_REQS, STICKY, LUT_OPT, OR_TREE · input ×4 (requests[4], clk[1], reset[1], grant_ready[1]) · output ×3 (grant_onehot[4], grant_index[2], grant_valid[1])
- `VX_stream_buffer__piff20ed4b` · 参数 DATAW, OUT_REG, PASSTHRU · input ×5 (data_in[140], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[140], ready_in[1], valid_out[1])
- `VX_pipe_buffer__D8c_DB0` · 参数 DATAW, RESETW, DEPTH · input ×5 (data_in[140], clk[1], reset[1], valid_in[1]) · output ×3 (data_out[140], ready_in[1], valid_out[1])
- `VX_pipe_register` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (clk[1], reset[1], enable[1], data_in[1]) · output ×1 (data_out[1])
- `VX_priority_encoder` · 参数 N, REVERSE, MODEL, LN · input ×1 (data_in[1]) · output ×3 (onehot_out[1], index_out[1], valid_out[1])
- `VX_pipe_register__pi4f3a73e2` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (clk[1], reset[1], enable[1], data_in[1]) · output ×1 (data_out[1])
- `VX_pipe_register__R1` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (clk[1], reset[1], enable[1], data_in[1]) · output ×1 (data_out[1])
- `VX_dp_ram__D3_S4_Rzde012190_O1` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[3], waddr[2], raddr[2], clk[1]) · output ×1 (rdata[3])
- `VX_priority_encoder__N4` · 参数 N, REVERSE, MODEL, LN · input ×1 (data_in[4]) · output ×3 (onehot_out[4], index_out[2], valid_out[1])
- `VX_pipe_register__D48_R2` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[72], clk[1], reset[1], enable[1]) · output ×1 (data_out[72])
- `VX_pipe_register__D2_R2` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[2], clk[1], reset[1], enable[1]) · output ×1 (data_out[2])
- `VX_pending_size__Sc_I2` · 参数 SIZE, INCRW, DECRW, ALM_FULL, ALM_EMPTY, SIZEW · input ×4 (incr[2], clk[1], reset[1], decr[1]) · output ×5 (size[4], empty[1], alm_empty[1], full[1])
- `VX_demux__N1` · 参数 DATAW, N, MODEL, LN · input ×2 (sel_in[1], data_in[1]) · output ×1 (data_out[?])
- `VX_pipe_register__Dca_R1` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[202], clk[1], reset[1], enable[1]) · output ×1 (data_out[202])
- `VX_onehot_encoder__N4` · 参数 N, REVERSE, MODEL, LN · input ×1 (data_in[4]) · output ×2 (data_out[2], valid_out[1])
- `VX_pipe_register__DB0` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (clk[1], reset[1], enable[1], data_in[1]) · output ×1 (data_out[1])
- `VX_pipe_register__Dca_R1_DB0` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[202], clk[1], reset[1], enable[1]) · output ×1 (data_out[202])
- `VX_pipe_register__Da4_R1` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[164], clk[1], reset[1], enable[1]) · output ×1 (data_out[164])
- `VX_pipe_register__Da4_R1_DB0` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[164], clk[1], reset[1], enable[1]) · output ×1 (data_out[164])
- `VX_pipe_register__D200_DB0` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[512], clk[1], reset[1], enable[1]) · output ×1 (data_out[512])
- `VX_pipe_register__D1a_DB0` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[26], clk[1], reset[1], enable[1]) · output ×1 (data_out[26])
- `VX_pending_size__S10_D2` · 参数 SIZE, INCRW, DECRW, ALM_FULL, ALM_EMPTY, SIZEW · input ×4 (decr[2], clk[1], reset[1], incr[1]) · output ×5 (size[5], empty[1], alm_empty[1], full[1])
- `VX_pending_size__S18_I3_D2` · 参数 SIZE, INCRW, DECRW, ALM_FULL, ALM_EMPTY, SIZEW · input ×4 (incr[3], decr[2], clk[1], reset[1]) · output ×5 (size[5], empty[1], alm_empty[1], full[1])
- `VX_priority_encoder__N2` · 参数 N, REVERSE, MODEL, LN · input ×1 (data_in[2]) · output ×3 (onehot_out[2], index_out[1], valid_out[1])
- `VX_demux__N2` · 参数 DATAW, N, MODEL, LN · input ×2 (sel_in[1], data_in[1]) · output ×1 (data_out[?])
- `VX_pipe_register__Dc2_R1` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[194], clk[1], reset[1], enable[1]) · output ×1 (data_out[194])
- `VX_pipe_register__Dc2_R1_DB0` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[194], clk[1], reset[1], enable[1]) · output ×1 (data_out[194])
- `VX_pipe_register__D9c_R1` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[156], clk[1], reset[1], enable[1]) · output ×1 (data_out[156])
- `VX_pipe_register__D9c_R1_DB0` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[156], clk[1], reset[1], enable[1]) · output ×1 (data_out[156])
- `VX_pipe_register__D5_R5` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[5], clk[1], reset[1], enable[1]) · output ×1 (data_out[5])
- `VX_pipe_register__D7_R7` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[7], clk[1], reset[1], enable[1]) · output ×1 (data_out[7])
- `VX_pipe_register__D7_R7_DB0` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[7], clk[1], reset[1], enable[1]) · output ×1 (data_out[7])
- `VX_pipe_register__D2_R2_DB0` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[2], clk[1], reset[1], enable[1]) · output ×1 (data_out[2])
- `VX_pipe_register__D19_DB0` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[25], clk[1], reset[1], enable[1]) · output ×1 (data_out[25])
- `VX_dp_ram__Dd_S20_O1_L1` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[13], waddr[5], raddr[5], clk[1]) · output ×1 (rdata[13])
- `VX_dp_ram__S20` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (waddr[5], raddr[5], clk[1], reset[1]) · output ×1 (rdata[1])
- `VX_dp_ram__pib268fdce` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[64], waddr[8], raddr[8], clk[1]) · output ×1 (rdata[64])
- `VX_dp_ram__pi5cf0c6c7` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[38], waddr[2], raddr[2], clk[1]) · output ×1 (rdata[38])
- `VX_pipe_register__D4_R4` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[4], clk[1], reset[1], enable[1]) · output ×1 (data_out[4])
- `VX_pipe_register__D3d_R1_DB2` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[61], clk[1], reset[1], enable[1]) · output ×1 (data_out[61])
- `VX_pipe_register__Db5_R1` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[181], clk[1], reset[1], enable[1]) · output ×1 (data_out[181])
- `VX_dp_ram__pi887bd763` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (waddr[6], raddr[6], wdata[2], clk[1]) · output ×1 (rdata[2])
- `VX_pipe_register__D14_R14` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[20], clk[1], reset[1], enable[1]) · output ×1 (data_out[20])
- `VX_pipe_register__D6_R6` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[6], clk[1], reset[1], enable[1]) · output ×1 (data_out[6])
- `VX_dp_ram__pi2b9b1590` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[80], waddr[6], raddr[6], wren[4]) · output ×1 (rdata[80])
- `VX_dp_ram__pi833ec878` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (waddr[6], raddr[6], wren[4], wdata[4]) · output ×1 (rdata[4])
- `VX_pipe_register__Dc_Rc` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[12], clk[1], reset[1], enable[1]) · output ×1 (data_out[12])
- `VX_priority_encoder__N10` · 参数 N, REVERSE, MODEL, LN · input ×1 (data_in[16]) · output ×3 (onehot_out[16], index_out[4], valid_out[1])
- `VX_dp_ram__D8f_S10_O1` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[143], waddr[4], raddr[4], clk[1]) · output ×1 (rdata[143])
- `VX_dp_ram__pi4bacd510` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (waddr[5], raddr[5], wdata[2], clk[1]) · output ×1 (rdata[2])
- `VX_dp_ram__pi5de8a388` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[80], waddr[5], raddr[5], wren[4]) · output ×1 (rdata[80])
- `VX_dp_ram__pi11ae13bb` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (waddr[5], raddr[5], wren[4], wdata[4]) · output ×1 (rdata[4])
- `VX_dp_ram__picb153a23` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[64], waddr[7], raddr[7], clk[1]) · output ×1 (rdata[64])
- `VX_dp_ram__pi3bea25ac` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (waddr[7], raddr[7], clk[1], reset[1]) · output ×1 (rdata[1])
- `VX_dp_ram__D88_S10_O1` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[136], waddr[4], raddr[4], clk[1]) · output ×1 (rdata[136])
- `VX_pipe_register__D29_R1` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[41], clk[1], reset[1], enable[1]) · output ×1 (data_out[41])
- `VX_pending_size__S100` · 参数 SIZE, INCRW, DECRW, ALM_FULL, ALM_EMPTY, SIZEW · input ×4 (clk[1], reset[1], incr[1], decr[1]) · output ×5 (size[9], empty[1], alm_empty[1], full[1])
- `VX_dp_ram__pid1e3063d` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[50], waddr[2], raddr[2], clk[1]) · output ×1 (rdata[50])
- `VX_dp_ram__D20_S4_L1` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[32], waddr[2], raddr[2], clk[1]) · output ×1 (rdata[32])
- `VX_pending_size__S4` · 参数 SIZE, INCRW, DECRW, ALM_FULL, ALM_EMPTY, SIZEW · input ×4 (clk[1], reset[1], incr[1], decr[1]) · output ×5 (size[3], empty[1], alm_empty[1], full[1])
- `VX_dp_ram__piccafbd0b` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[338], waddr[2], raddr[2], clk[1]) · output ×1 (rdata[338])
- `VX_pipe_register__D8_R1` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[8], clk[1], reset[1], enable[1]) · output ×1 (data_out[8])
- `VX_dp_ram__D25_Sc_Rzde012190` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[37], waddr[4], raddr[4], clk[1]) · output ×1 (rdata[37])
- `VX_priority_encoder__R1` · 参数 N, REVERSE, MODEL, LN · input ×1 (data_in[1]) · output ×3 (onehot_out[1], index_out[1], valid_out[1])
- `VX_priority_encoder__N4_R1` · 参数 N, REVERSE, MODEL, LN · input ×1 (data_in[4]) · output ×3 (onehot_out[4], index_out[2], valid_out[1])
- `VX_pipe_register__D2a_R1` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[42], clk[1], reset[1], enable[1]) · output ×1 (data_out[42])
- `VX_pipe_register__D42` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[66], clk[1], reset[1], enable[1]) · output ×1 (data_out[66])
- `VX_pipe_register__D39_R1` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[57], clk[1], reset[1], enable[1]) · output ×1 (data_out[57])
- `VX_demux__N4` · 参数 DATAW, N, MODEL, LN · input ×2 (sel_in[2], data_in[1]) · output ×1 (data_out[?])
- `VX_pipe_register__D3_R3` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[3], clk[1], reset[1], enable[1]) · output ×1 (data_out[3])
- `VX_dp_ram__pidebe7bb6` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[128], wren[16], waddr[6], raddr[6]) · output ×1 (rdata[128])
- `VX_pipe_register__D42_DB2` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[66], clk[1], reset[1], enable[1]) · output ×1 (data_out[66])
- `VX_dp_ram__D20_S8_L1` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[32], waddr[3], raddr[3], clk[1]) · output ×1 (rdata[32])
- `VX_dp_ram__D4_S8_L1` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[4], waddr[3], raddr[3], clk[1]) · output ×1 (rdata[4])
- `VX_pipe_register__D18e_R4_DB0` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[398], clk[1], reset[1], enable[1]) · output ×1 (data_out[398])
- `VX_pipe_register__D10a_R4_DB0` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[266], clk[1], reset[1], enable[1]) · output ×1 (data_out[266])
- `VX_pipe_register__D92` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[146], clk[1], reset[1], enable[1]) · output ×1 (data_out[146])
- `VX_pipe_register__D8d` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[141], clk[1], reset[1], enable[1]) · output ×1 (data_out[141])
- `VX_pipe_register__D43` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[67], clk[1], reset[1], enable[1]) · output ×1 (data_out[67])
- `VX_pipe_register__D25` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[37], clk[1], reset[1], enable[1]) · output ×1 (data_out[37])
- `VX_pipe_register__D8f_R4_DB0` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[143], clk[1], reset[1], enable[1]) · output ×1 (data_out[143])
- `VX_pipe_register__pic1bfb63c` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[62], clk[1], reset[1], enable[1]) · output ×1 (data_out[62])
- `VX_pipe_register__D58` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[88], clk[1], reset[1], enable[1]) · output ×1 (data_out[88])
- `VX_pipe_register__D45` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[69], clk[1], reset[1], enable[1]) · output ×1 (data_out[69])
- `VX_pipe_register__D44` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[68], clk[1], reset[1], enable[1]) · output ×1 (data_out[68])
- `VX_pipe_register__D4a` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[74], clk[1], reset[1], enable[1]) · output ×1 (data_out[74])
- `VX_pipe_register__D10d_R4_DB0` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[269], clk[1], reset[1], enable[1]) · output ×1 (data_out[269])
- `VX_pipe_register__D59` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[89], clk[1], reset[1], enable[1]) · output ×1 (data_out[89])
- `VX_pipe_register__D21` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[33], clk[1], reset[1], enable[1]) · output ×1 (data_out[33])
- `VX_pipe_register__pi6f08de98` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[382], clk[1], reset[1], enable[1]) · output ×1 (data_out[382])
- `VX_pipe_register__D65` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[101], clk[1], reset[1], enable[1]) · output ×1 (data_out[101])
- `VX_pipe_register__D30_DB2` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[48], clk[1], reset[1], enable[1]) · output ×1 (data_out[48])
- `VX_pipe_register__D35_DB2` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[53], clk[1], reset[1], enable[1]) · output ×1 (data_out[53])
- `VX_pipe_register__D7c` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[124], clk[1], reset[1], enable[1]) · output ×1 (data_out[124])
- `VX_pipe_register__D4e` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[78], clk[1], reset[1], enable[1]) · output ×1 (data_out[78])
- `VX_pipe_register__D56` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[86], clk[1], reset[1], enable[1]) · output ×1 (data_out[86])
- `VX_pipe_register__D69` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[105], clk[1], reset[1], enable[1]) · output ×1 (data_out[105])
- `VX_dp_ram__D66_Sa` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[102], waddr[4], raddr[4], clk[1]) · output ×1 (rdata[102])
- `VX_dp_ram__D4a_S8_L1` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[74], waddr[3], raddr[3], clk[1]) · output ×1 (rdata[74])
- `VX_dp_ram__Db_S8` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[11], waddr[3], raddr[3], clk[1]) · output ×1 (rdata[11])
- `VX_priority_encoder__Na` · 参数 N, REVERSE, MODEL, LN · input ×1 (data_in[10]) · output ×3 (onehot_out[10], index_out[4], valid_out[1])
- `VX_priority_encoder__N8` · 参数 N, REVERSE, MODEL, LN · input ×1 (data_in[8]) · output ×3 (onehot_out[8], index_out[3], valid_out[1])
- `VX_pending_size__S4_A2` · 参数 SIZE, INCRW, DECRW, ALM_FULL, ALM_EMPTY, SIZEW · input ×4 (clk[1], reset[1], incr[1], decr[1]) · output ×5 (size[3], empty[1], alm_empty[1], full[1])
- `VX_dp_ram__D29a_S4` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[666], waddr[2], raddr[2], clk[1]) · output ×1 (rdata[666])
- `VX_pending_size__S10_Ae` · 参数 SIZE, INCRW, DECRW, ALM_FULL, ALM_EMPTY, SIZEW · input ×4 (clk[1], reset[1], incr[1], decr[1]) · output ×5 (size[5], empty[1], alm_empty[1], full[1])
- `VX_dp_ram__D299_S10_Oz461fae86` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[665], waddr[4], raddr[4], clk[1]) · output ×1 (rdata[665])
- `VX_dp_ram__D4_S4_Oz461fae86` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[4], waddr[2], raddr[2], clk[1]) · output ×1 (rdata[4])
- `VX_pending_size__S8_A7` · 参数 SIZE, INCRW, DECRW, ALM_FULL, ALM_EMPTY, SIZEW · input ×4 (clk[1], reset[1], incr[1], decr[1]) · output ×5 (size[4], empty[1], alm_empty[1], full[1])
- `VX_dp_ram__Db4_S8_L1` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[180], waddr[3], raddr[3], clk[1]) · output ×1 (rdata[180])
- `VX_pipe_register__Da0_R1` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[160], clk[1], reset[1], enable[1]) · output ×1 (data_out[160])
- `VX_pipe_register__Da5_R2` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[165], clk[1], reset[1], enable[1]) · output ×1 (data_out[165])
- `VX_pipe_register__D94_R2` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[148], clk[1], reset[1], enable[1]) · output ×1 (data_out[148])
- `VX_pending_size__S4_A3` · 参数 SIZE, INCRW, DECRW, ALM_FULL, ALM_EMPTY, SIZEW · input ×4 (clk[1], reset[1], incr[1], decr[1]) · output ×5 (size[3], empty[1], alm_empty[1], full[1])
- `VX_dp_ram__D230_S4_Oz461fae86` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[560], waddr[2], raddr[2], clk[1]) · output ×1 (rdata[560])
- `VX_dp_ram__D9f_S4_Oz461fae86` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[159], waddr[2], raddr[2], clk[1]) · output ×1 (rdata[159])
- `VX_dp_ram__D205_S4_Oz461fae86` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[517], waddr[2], raddr[2], clk[1]) · output ×1 (rdata[517])
- `VX_dp_ram__D205_S4` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[517], waddr[2], raddr[2], clk[1]) · output ×1 (rdata[517])
- `VX_pipe_register__D10f_R1` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[271], clk[1], reset[1], enable[1]) · output ×1 (data_out[271])
- `VX_pipe_register__D179_R1` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[377], clk[1], reset[1], enable[1]) · output ×1 (data_out[377])
- `VX_pipe_register__Dec_R1` · 参数 DATAW, RESETW, DEPTH, INIT_VALUE · input ×4 (data_in[236], clk[1], reset[1], enable[1]) · output ×1 (data_out[236])
- `VX_priority_encoder__N3` · 参数 N, REVERSE, MODEL, LN · input ×1 (data_in[3]) · output ×3 (onehot_out[3], index_out[2], valid_out[1])
- `VX_dp_ram__D178_S4_Oz461fae86` · 参数 DATAW, SIZE, WRENW, OUT_REG, LUTRAM, RDW_MODE, RESET_RAM, INIT_ENABLE, INIT_FILE, INIT_VALUE, ADDRW, WSELW · input ×8 (wdata[376], waddr[2], raddr[2], clk[1]) · output ×1 (rdata[376])
- `VX_lzc__N18` · 参数 N, REVERSE, LOGN · input ×1 (data_in[24]) · output ×2 (data_out[5], valid_out[1])
- `VX_lzc__N20` · 参数 N, REVERSE, LOGN · input ×1 (data_in[32]) · output ×2 (data_out[5], valid_out[1])
- `VX_lzc__N34` · 参数 N, REVERSE, LOGN · input ×1 (data_in[52]) · output ×2 (data_out[6], valid_out[1])
- `VX_lzc__N4_R1` · 参数 N, REVERSE, LOGN · input ×1 (data_in[4]) · output ×2 (data_out[2], valid_out[1])
- `VX_lzc__N10_R1` · 参数 N, REVERSE, LOGN · input ×1 (data_in[16]) · output ×2 (data_out[4], valid_out[1])
- `VX_lzc__Na_R1` · 参数 N, REVERSE, LOGN · input ×1 (data_in[10]) · output ×2 (data_out[4], valid_out[1])
- `VX_lzc__N8_R1` · 参数 N, REVERSE, LOGN · input ×1 (data_in[8]) · output ×2 (data_out[3], valid_out[1])
- `VX_lzc__N3_R1` · 参数 N, REVERSE, LOGN · input ×1 (data_in[3]) · output ×2 (data_out[2], valid_out[1])
- `VX_find_first__N2_D30` · 参数 N, DATAW, REVERSE, LOGN, TL, TN · input ×2 (valid_in[2], data_in[?]) · output ×2 (data_out[48], valid_out[1])
- `VX_find_first__N4_D42_R1` · 参数 N, DATAW, REVERSE, LOGN, TL, TN · input ×2 (valid_in[4], data_in[?]) · output ×2 (data_out[66], valid_out[1])
- `VX_find_first__N4_D20` · 参数 N, DATAW, REVERSE, LOGN, TL, TN · input ×2 (valid_in[4], data_in[?]) · output ×2 (data_out[32], valid_out[1])
- `VX_find_first__N4_D2_R1` · 参数 N, DATAW, REVERSE, LOGN, TL, TN · input ×2 (valid_in[4], data_in[?]) · output ×2 (data_out[2], valid_out[1])
- `VX_find_first__pi24a785c7` · 参数 N, DATAW, REVERSE, LOGN, TL, TN · input ×2 (valid_in[24], data_in[?]) · output ×2 (data_out[5], valid_out[1])
- `VX_find_first__pi3fcc96d5` · 参数 N, DATAW, REVERSE, LOGN, TL, TN · input ×2 (valid_in[32], data_in[?]) · output ×2 (data_out[5], valid_out[1])
- `VX_find_first__pi575b1778` · 参数 N, DATAW, REVERSE, LOGN, TL, TN · input ×2 (valid_in[52], data_in[?]) · output ×2 (data_out[6], valid_out[1])
- `VX_find_first__N4_D2` · 参数 N, DATAW, REVERSE, LOGN, TL, TN · input ×2 (valid_in[4], data_in[?]) · output ×2 (data_out[2], valid_out[1])
- `VX_find_first__N10_D4` · 参数 N, DATAW, REVERSE, LOGN, TL, TN · input ×2 (valid_in[16], data_in[?]) · output ×2 (data_out[4], valid_out[1])
- `VX_find_first__Na_D4` · 参数 N, DATAW, REVERSE, LOGN, TL, TN · input ×2 (valid_in[10], data_in[?]) · output ×2 (data_out[4], valid_out[1])
- `VX_find_first__N8_D3` · 参数 N, DATAW, REVERSE, LOGN, TL, TN · input ×2 (valid_in[8], data_in[?]) · output ×2 (data_out[3], valid_out[1])
- `VX_find_first__N3_D2` · 参数 N, DATAW, REVERSE, LOGN, TL, TN · input ×2 (valid_in[3], data_in[?]) · output ×2 (data_out[2], valid_out[1])

## Vortex 连接

- VX_pipe_register → boundary (1) · busy[1]
- VX_kmu → boundary (1) · busy[1]
- boundary → VX_kmu (6) · dcr_req_data[32], dcr_req_addr[12], dcr_req_rw[1]
- boundary → VX_cache_wrap (2) · clk[1], reset[1]
- boundary → VX_kmu_bus_arb (2) · clk[1], reset[1]
- boundary → VX_dcr_arb (2) · clk[1], reset[1]
- boundary → VX_gbar_arb (2) · clk[1], reset[1]
- boundary → VX_gbar_unit (2) · clk[1], reset[1]
- boundary → VX_pipe_register (2) · clk[1], reset[1]
- VX_kmu → VX_pipe_register (1) · kmu_busy[1]
- VX_cache_wrap → VX_pipe_register (1) · l3_req_empty[1]

## VX_cluster__pi92fbfa17 连接

- VX_pipe_register → boundary (1) · busy[1]
- boundary → VX_kmu_bus_arb (2) · clk[1], reset[1]
- boundary → VX_gbar_arb (2) · clk[1], reset[1]
- boundary → VX_cache_wrap (2) · clk[1], reset[1]
- boundary → VX_dcr_arb (2) · clk[1], reset[1]
- boundary → VX_pipe_register (2) · clk[1], reset[1]
- VX_cache_wrap → VX_pipe_register (1) · l2_req_empty[1]

## VX_socket__Mz1b95a5af 连接

- VX_pipe_register → boundary (1) · busy[1]
- boundary → VX_kmu_bus_arb (2) · clk[1], reset[1]
- boundary → VX_gbar_arb (2) · clk[1], reset[1]
- boundary → VX_cache_cluster (2) · clk[1], reset[1]
- boundary → VX_dcr_arb (2) · clk[1], reset[1]
- boundary → VX_pipe_register (2) · clk[1], reset[1]
- VX_cache_cluster → VX_pipe_register (1) · mem_req_empty[1]

## VX_dcr_arb 连接

- boundary → VX_stream_fork (2) · clk[1], reset[1]
- boundary → VX_stream_arb (2) · clk[1], reset[1]

## VX_gbar_arb 连接

- boundary → VX_stream_arb (2) · clk[1], reset[1]
- boundary → VX_stream_fork (2) · clk[1], reset[1]

## VX_cache_cluster__pie2e1f70e 连接


## VX_cache_cluster__pie4bdf171 连接


## VX_core__pi3cf66ad2 连接

- VX_scheduler → boundary (1) · busy[1]
- VX_mem_unit → boundary (1) · busy[1]
- boundary → VX_dcr_data (3) · core_id[1], clk[1], reset[1]
- boundary → VX_mem_bus_arb (2) · clk[1], reset[1]
- boundary → VX_dcr_flush (2) · clk[1], reset[1]
- boundary → VX_scheduler (3) · core_id[1], clk[1], reset[1]
- boundary → VX_sfu_shared (2) · clk[1], reset[1]
- boundary → VX_mem_unit (2) · clk[1], reset[1]
- VX_dcr_data → VX_dcr_flush (1) · dcr_flush_op[?]
- VX_dcr_data → VX_mem_unit (1) · dcr_flush_op[?]
- VX_scheduler → VX_csr_mpm (2) · sched_cycles[44], sched_instret[44]

## VX_scheduler 连接

- VX_pipe_register → boundary (1) · busy[1]
- VX_cta_dispatch → boundary (2) · busy[1], cta_bcast[?]
- boundary → VX_cta_dispatch (2) · clk[1], reset[1]
- boundary → VX_warp_shared_unit (3) · core_id[1], clk[1], reset[1]
- boundary → VX_pipe_register (2) · clk[1], reset[1]
- VX_cta_dispatch → VX_pipe_register (1) · cta_fire[1]
- VX_warp_shared_unit → VX_cta_dispatch (2) · cta_warp_done_wid[2], cta_warp_done[1]

## VX_cache_wrap__pia9c03d05 连接


## VX_cache_wrap__pif8a52df1 连接


## VX_cache_wrap__pi12016dd5 连接


## VX_cache_wrap__pif997d11e 连接


## VX_compute_slice__pif09fae26 连接

- boundary → VX_frontend_slice (5) · core_id[1], icache_flush[1], slice_id[1]
- boundary → VX_backend_slice (5) · core_id[1], slice_id[1], cta_bcast[?]
- VX_backend_slice → boundary (4) · committed_wis[4], lsu_busy[1], lsu_sched_empty[1]
- VX_backend_slice → VX_frontend_slice (1) · committed_wis[4]

## VX_mem_unit__pia39ca010 连接

- boundary → VX_lmem_unit (2) · clk[1], reset[1]

## VX_cta_dispatch 连接

- boundary → VX_dp_ram (2) · clk[1], reset[1]
- VX_priority_encoder → VX_dp_ram (1) · rem_warps_waddr[2]

## VX_warp_shared_unit 连接

- boundary → VX_bar_unit (4) · active_warps[4], core_id[1], clk[1]
- VX_stream_arb → VX_bar_unit (1) · bar_read_addr[5]
- VX_bar_unit → boundary (2) · bar_unlock_mask[4], bar_unlock_valid[1]
- boundary → VX_stream_arb (2) · clk[1], reset[1]

## VX_dcr_flush__pie5a59cd8 连接

- boundary → VX_mem_bus_arb (2) · clk[1], reset[1]

## VX_cache_bypass__pi4df6c0a8 连接

- boundary → VX_mem_bus_switch (2) · clk[1], reset[1]
- boundary → VX_mem_bus_arb (2) · clk[1], reset[1]

## VX_cache__pi83323a6d 连接

- boundary → VX_cache_init (3) · nc_req_empty[1], clk[1], reset[1]
- boundary → VX_stream_omega (2) · clk[1], reset[1]
- boundary → VX_elastic_buffer (2) · clk[1], reset[1]
- VX_cache_init → VX_elastic_buffer (4) · flush_rsp_tag_w[57], flush_rsp_idx_w[1], flush_rsp_onehot_w[1]
- VX_elastic_buffer → VX_cache_init (1) · flush_rsp_ready_w[1]

## VX_cache_bypass__pif516eb22 连接

- boundary → VX_mem_bus_switch (2) · clk[1], reset[1]
- boundary → VX_mem_bus_arb (2) · clk[1], reset[1]

## VX_cache__pie05bb450 连接

- boundary → VX_cache_init (3) · nc_req_empty[1], clk[1], reset[1]
- boundary → VX_stream_omega (2) · clk[1], reset[1]
- boundary → VX_elastic_buffer (2) · clk[1], reset[1]
- VX_cache_init → VX_elastic_buffer (4) · flush_rsp_tag_w[48], flush_rsp_onehot_w[2], flush_rsp_idx_w[1]
- VX_elastic_buffer → VX_cache_init (1) · flush_rsp_ready_w[1]
- VX_stream_omega → VX_cache_init (1) · mem_req_empty[1]

## VX_frontend_slice__IBz614ff525 连接

- boundary → VX_warp_sched (11) · committed[4], issued[4], core_id[1]
- boundary → VX_icache_l0 (3) · icache_flush[1], clk[1], reset[1]
- boundary → VX_fetch (2) · clk[1], reset[1]
- boundary → VX_decode (3) · slice_id[1], clk[1], reset[1]
- VX_warp_sched → boundary (4) · pending_alm_empty[4], csr_rd[?], dvstack_mscratch[?]

## VX_backend_slice__pi6d2fdba4 连接

- boundary → VX_issue_slice (3) · slice_id[1], clk[1], reset[1]
- boundary → VX_pipe_register (2) · clk[1], reset[1]
- boundary → VX_execute_slice (5) · core_id[1], slice_id[1], cta_bcast[?]
- boundary → VX_commit_slice (2) · clk[1], reset[1]
- VX_commit_slice → boundary (1) · committed_wis[4]
- VX_issue_slice → VX_pipe_register (2) · issue_wis[2], issue_fire[1]
- VX_execute_slice → boundary (3) · lsu_busy[1], lsu_sched_empty[1], lsu_store_empty[1]
- VX_pipe_register → boundary (2) · warp_issued_wis[2], warp_issued[1]

## VX_lmem_unit__pi0e988004 连接

- VX_popcount → VX_lmem_engine (1) · a_rsp_done[1]
- boundary → VX_lmem_engine (2) · clk[1], reset[1]

## VX_dcr_flush__pif43983d1 连接

- boundary → VX_mem_bus_arb (2) · clk[1], reset[1]

## VX_bar_unit 连接

- boundary → VX_dp_ram (4) · store_raddr[5], store_state_write[1], clk[1]

## VX_commit_slice 连接

- boundary → VX_pipe_register (2) · clk[1], reset[1]
- VX_pipe_register → boundary (1) · committed_wis[4]

## VX_decode 连接

- boundary → VX_elastic_buffer (2) · clk[1], reset[1]

## VX_issue_slice 连接

- boundary → VX_ibuffer (2) · clk[1], reset[1]
- boundary → VX_scoreboard (2) · clk[1], reset[1]
- boundary → VX_operands (2) · clk[1], reset[1]
- boundary → VX_dispatcher (3) · slice_id[1], clk[1], reset[1]
- VX_dispatcher → VX_scoreboard (1) · fu_release[4]

## VX_warp_sched 连接

- VX_priority_encoder → VX_uuid_gen (2) · cand_lid[2], sched_fire[1]
- VX_priority_encoder → VX_elastic_buffer (2) · cand_lid[2], cand_valid[1]
- boundary → VX_uuid_gen (4) · core_id[1], slice_id[1], clk[1]
- boundary → VX_elastic_buffer (2) · clk[1], reset[1]
- VX_elastic_buffer → VX_uuid_gen (1) · sched_fire[1]
- VX_uuid_gen → VX_elastic_buffer (1) · sched_uuid[44]

## VX_mem_bus_arb__piabe994e6 连接

- boundary → VX_stream_arb (2) · clk[1], reset[1]

## VX_mem_bus_arb__pia2d90bd0 连接

- boundary → VX_stream_arb (2) · clk[1], reset[1]

## VX_mem_bus_arb__pi628af887 连接

- boundary → VX_stream_arb (2) · clk[1], reset[1]

## VX_mem_bus_arb__pi98cfaaba 连接

- boundary → VX_stream_arb (2) · clk[1], reset[1]

## VX_mem_bus_arb__piae189f13 连接

- boundary → VX_stream_arb (2) · clk[1], reset[1]

## VX_mem_bus_arb__pif8dd29ae 连接

- boundary → VX_stream_arb (2) · clk[1], reset[1]

## VX_mem_bus_arb__pi876dba21 连接

- boundary → VX_stream_arb (2) · clk[1], reset[1]

## VX_mem_bus_switch__pi81a390bc 连接

- boundary → VX_stream_switch (3) · bus_sel[?], clk[1], reset[1]
- boundary → VX_stream_arb (2) · clk[1], reset[1]

## VX_mem_bus_arb__pib10cc496 连接

- boundary → VX_stream_arb (2) · clk[1], reset[1]

## VX_cache_init__N1_F0_T39_RB1 连接

- VX_priority_encoder → boundary (4) · flush_rsp_idx[1], flush_rsp_onehot[1], flush_rsp_valid[1]
- boundary → boundary (2) · mem_flush_valid[1], rsp_take[1]
- boundary → VX_priority_encoder (1) · rsp_pending[1]

## VX_cache_req_port__pif64ce5cc 连接

- VX_demux → boundary (1) · bank_valid[1]
- boundary → boundary (6) · flush[15], flush_op[15], flush_walk[15]

## VX_cache_bank__pi966cb425 连接

- boundary → VX_cache_mshr (7) · fill_id[48], core_req_addr[26], creq_addr_sel[26]
- boundary → VX_cache_flush (5) · flush_begin[1], flush_ready[1], flush_skip[1]
- boundary → VX_pipe_register (2) · clk[1], reset[1]
- boundary → VX_cache_repl (2) · clk[1], reset[1]
- boundary → VX_cache_tags (2) · clk[1], reset[1]
- boundary → VX_cache_data (2) · clk[1], reset[1]
- boundary → VX_pending_size (3) · core_req_fire[1], clk[1], reset[1]
- boundary → VX_elastic_buffer (3) · core_rsp_ready[1], clk[1], reset[1]
- boundary → VX_fifo_queue (3) · mreq_queue_pop[1], clk[1], reset[1]
- VX_cache_flush → VX_pending_size (1) · core_req_fire[1]
- VX_cache_mshr → VX_pending_size (1) · core_req_fire[143]
- VX_pipe_register → VX_pending_size (1) · core_req_fire[202]
- VX_pending_size → VX_pending_size (1) · core_req_fire[1]
- VX_elastic_buffer → VX_pending_size (1) · core_req_fire[1]
- VX_cache_flush → boundary (3) · core_req_ready[1], flush_end[1], mem_rsp_ready[1]
- VX_cache_mshr → boundary (2) · core_req_ready[143], mem_rsp_ready[143]
- VX_pipe_register → boundary (2) · core_req_ready[202], mem_rsp_ready[202]
- boundary → boundary (1) · core_req_ready[1]
- VX_pending_size → boundary (1) · core_req_ready[1]
- VX_elastic_buffer → boundary (7) · core_rsp_data[123], core_rsp_idx[123], core_rsp_tag[123]
- VX_pipe_register → VX_pipe_register (3) · creq_hit_order_hazard_st0[202], st1[164], stP[164]
- VX_cache_mshr → VX_pipe_register (1) · creq_hit_order_hazard_st0[1]
- VX_pipe_register → VX_elastic_buffer (2) · crsp_in_idx[164], crsp_in_tag[164]
- VX_cache_mshr → VX_elastic_buffer (3) · crsp_in_idx[143], crsp_in_tag[143], fwd_head[143]
- VX_elastic_buffer → VX_cache_mshr (5) · crsp_queue_ready[1], fill_fire[1], fwd_fire[1]
- VX_pipe_register → VX_cache_tags (9) · do_fill_st0[202], do_flush_st0[202], do_init_st0[202]
- VX_pipe_register → VX_cache_data (11) · fbuf_line[512], do_fill_std[202], do_flush_std[202]
- VX_pipe_register → VX_cache_repl (6) · do_init_st0[202], line_idx_st0[202], repl_allocate_st0[202]
- VX_cache_repl → VX_cache_tags (4) · fill_way_oh_st0[4], victim_way_oh[4], evict_way_st0[2]
- VX_cache_flush → VX_cache_mshr (3) · fill_fire[1], replay_ready[1], replay_ready_ns[1]
- VX_cache_mshr → VX_cache_mshr (5) · fill_fire[143], fwd_fire[143], fwd_head_ns[143]
- VX_pipe_register → VX_cache_mshr (9) · fill_fire[202], mshr_allocate_st0[202], needs_data_st0[202]
- VX_cache_flush → VX_cache_flush (1) · flush_ready[1]
- VX_cache_mshr → VX_cache_flush (2) · flush_ready[143], mshr_valid_empty[1]
- VX_pipe_register → VX_cache_flush (1) · flush_ready[202]
- VX_elastic_buffer → VX_cache_flush (1) · flush_ready[1]
- VX_cache_mshr → VX_popcount (2) · fwd_fire[143], replay_fire[143]
- VX_elastic_buffer → VX_popcount (3) · fwd_fire[1], mshr_release_fire[1], replay_fire[1]
- VX_elastic_buffer → VX_elastic_buffer (1) · fwd_head[1]
- VX_cache_tags → VX_onehot_encoder (2) · line_present_st0[4], tag_matches_st0[4]
- VX_fifo_queue → boundary (7) · mem_req_addr[666], mem_req_attr[666], mem_req_byteen[666]
- VX_fifo_queue → VX_fifo_queue (1) · mreq_queue_pop[1]
- VX_popcount → VX_pending_size (1) · mshr_dequeue[2]
- VX_pipe_register → VX_popcount (2) · replay_fire[202], mshr_release_fire[164]
- VX_fifo_queue → VX_cache_flush (1) · no_pending_req[1]
- VX_cache_tags → VX_cache_mshr (1) · partial_match_st0[1]
- VX_elastic_buffer → VX_pipe_register (1) · pipe_stall[1]
- VX_elastic_buffer → VX_cache_repl (1) · pipe_stall[1]
- VX_elastic_buffer → VX_cache_tags (1) · pipe_stall[1]
- VX_elastic_buffer → VX_cache_data (1) · pipe_stall[1]
- VX_cache_flush → VX_popcount (1) · replay_fire[1]
- VX_fifo_queue → VX_popcount (1) · replay_fire[1]
- VX_fifo_queue → VX_cache_mshr (2) · replay_ready[1], replay_ready_ns[1]
- VX_cache_tags → VX_cache_repl (1) · way_valid_st0[4]

## VX_mem_bus_switch__pi8d0ff2ea 连接

- boundary → VX_stream_switch (3) · bus_sel[?], clk[1], reset[1]
- boundary → VX_stream_arb (2) · clk[1], reset[1]

## VX_mem_bus_arb__pib484ae56 连接

- boundary → VX_stream_arb (2) · clk[1], reset[1]

## VX_mem_bus_arb__pie77d1ab1 连接

- boundary → VX_stream_arb (2) · clk[1], reset[1]

## VX_cache_init__pi7a03d282 连接

- VX_priority_encoder → boundary (4) · flush_rsp_onehot[2], rsp_take[2], flush_rsp_idx[1]
- boundary → boundary (2) · mem_flush_valid[1], rsp_take[1]
- boundary → VX_priority_encoder (1) · rsp_pending[2]

## VX_cache_req_port__pi5d7bd087 连接

- VX_demux → boundary (1) · bank_valid[2]
- boundary → boundary (6) · flush[15], flush_op[15], flush_walk[15]

## VX_cache_bank__pi47236e72 连接

- boundary → VX_cache_mshr (7) · fill_id[48], core_req_addr[25], creq_addr_sel[25]
- boundary → VX_cache_flush (5) · flush_begin[1], flush_ready[1], flush_skip[1]
- boundary → VX_pipe_register (2) · clk[1], reset[1]
- boundary → VX_cache_repl (2) · clk[1], reset[1]
- boundary → VX_cache_tags (2) · clk[1], reset[1]
- boundary → VX_cache_data (2) · clk[1], reset[1]
- boundary → VX_pending_size (3) · core_req_fire[1], clk[1], reset[1]
- boundary → VX_elastic_buffer (3) · core_rsp_ready[1], clk[1], reset[1]
- boundary → VX_fifo_queue (3) · mreq_queue_pop[1], clk[1], reset[1]
- VX_pipe_register → VX_pending_size (1) · core_req_fire[194]
- VX_cache_flush → VX_pending_size (1) · core_req_fire[1]
- VX_cache_mshr → VX_pending_size (1) · core_req_fire[136]
- VX_pending_size → VX_pending_size (1) · core_req_fire[1]
- VX_elastic_buffer → VX_pending_size (1) · core_req_fire[1]
- VX_fifo_queue → VX_pending_size (1) · core_req_fire[1]
- VX_priority_encoder → VX_pending_size (1) · core_req_fire[1]
- VX_cache_flush → boundary (3) · core_req_ready[1], flush_end[1], mem_rsp_ready[1]
- VX_cache_mshr → boundary (2) · core_req_ready[136], mem_rsp_ready[136]
- VX_pipe_register → boundary (2) · core_req_ready[194], mem_rsp_ready[194]
- boundary → boundary (1) · core_req_ready[1]
- VX_pending_size → boundary (1) · core_req_ready[1]
- VX_elastic_buffer → boundary (7) · core_rsp_data[117], core_rsp_idx[117], core_rsp_tag[117]
- VX_fifo_queue → boundary (9) · mem_req_addr[665], mem_req_attr[665], mem_req_byteen[665]
- VX_priority_encoder → boundary (2) · core_req_ready[1], mem_rsp_ready[1]
- VX_pipe_register → VX_pipe_register (4) · creq_hit_order_hazard_st0[194], pipe_stall[156], st1[156]
- VX_cache_mshr → VX_pipe_register (1) · creq_hit_order_hazard_st0[1]
- VX_pipe_register → VX_elastic_buffer (3) · crsp_in_idx[156], crsp_in_tag[156], fwd_head[156]
- VX_cache_mshr → VX_elastic_buffer (3) · crsp_in_idx[136], crsp_in_tag[136], fwd_head[136]
- VX_elastic_buffer → VX_cache_mshr (5) · crsp_queue_ready[1], fill_fire[1], fwd_fire[1]
- VX_pipe_register → VX_cache_tags (12) · do_fill_st0[194], do_flush_st0[194], do_init_st0[194]
- VX_pipe_register → VX_cache_data (13) · fbuf_line[512], do_fill_std[194], do_flush_std[194]
- VX_pipe_register → VX_cache_repl (7) · do_init_st0[194], line_idx_st0[194], repl_allocate_st0[194]
- VX_cache_repl → VX_cache_tags (4) · fill_way_oh_st0[4], victim_way_oh[4], evict_way_st0[2]
- VX_cache_flush → VX_cache_mshr (3) · fill_fire[1], replay_ready[1], replay_ready_ns[1]
- VX_cache_mshr → VX_cache_mshr (6) · fill_fire[136], fwd_fire[136], fwd_head_ns[136]
- VX_pipe_register → VX_cache_mshr (12) · fill_fire[194], mshr_allocate_st0[194], needs_data_st0[194]
- VX_fifo_queue → VX_cache_mshr (4) · fill_fire[1], fwd_fire[1], pipe_stall[1]
- VX_priority_encoder → VX_cache_mshr (4) · fill_fire[1], fwd_fire[1], pipe_stall[1]
- VX_cache_flush → VX_cache_flush (1) · flush_ready[1]
- VX_cache_mshr → VX_cache_flush (2) · flush_ready[136], mshr_valid_empty[1]
- VX_pipe_register → VX_cache_flush (1) · flush_ready[194]
- VX_elastic_buffer → VX_cache_flush (1) · flush_ready[1]
- VX_fifo_queue → VX_cache_flush (2) · flush_ready[1], no_pending_req[1]
- VX_priority_encoder → VX_cache_flush (1) · flush_ready[1]
- VX_cache_mshr → VX_popcount (3) · fwd_fire[136], park_fire[136], replay_fire[136]
- VX_elastic_buffer → VX_popcount (4) · fwd_fire[1], mshr_release_fire[1], park_fire[1]
- VX_pipe_register → VX_popcount (4) · park_fire[194], replay_fire[194], fwd_fire[156]
- VX_fifo_queue → VX_popcount (4) · fwd_fire[1], mshr_release_fire[1], park_fire[1]
- VX_priority_encoder → VX_popcount (4) · fwd_fire[1], mshr_release_fire[1], park_fire[1]
- VX_elastic_buffer → VX_elastic_buffer (1) · fwd_head[1]
- VX_fifo_queue → VX_elastic_buffer (1) · fwd_head[1]
- VX_priority_encoder → VX_elastic_buffer (1) · fwd_head[1]
- VX_cache_tags → VX_onehot_encoder (2) · line_present_st0[4], tag_matches_st0[4]
- VX_fifo_queue → VX_fifo_queue (1) · mreq_queue_pop[1]
- VX_popcount → VX_pending_size (1) · mshr_dequeue[2]
- VX_cache_flush → VX_popcount (2) · park_fire[1], replay_fire[1]
- VX_cache_tags → VX_cache_mshr (1) · partial_match_st0[1]
- VX_cache_tags → VX_cache_tags (1) · partial_miss_st0[1]
- VX_elastic_buffer → VX_pipe_register (1) · pipe_stall[1]
- VX_elastic_buffer → VX_cache_repl (1) · pipe_stall[1]
- VX_elastic_buffer → VX_cache_tags (1) · pipe_stall[1]
- VX_elastic_buffer → VX_cache_data (1) · pipe_stall[1]
- VX_fifo_queue → VX_pipe_register (1) · pipe_stall[1]
- VX_fifo_queue → VX_cache_repl (1) · pipe_stall[1]
- VX_fifo_queue → VX_cache_tags (1) · pipe_stall[1]
- VX_fifo_queue → VX_cache_data (1) · pipe_stall[1]
- VX_priority_encoder → VX_pipe_register (1) · pipe_stall[1]
- VX_priority_encoder → VX_cache_repl (1) · pipe_stall[1]
- VX_priority_encoder → VX_cache_tags (1) · pipe_stall[1]
- VX_priority_encoder → VX_cache_data (1) · pipe_stall[1]
- VX_cache_tags → VX_cache_repl (1) · way_valid_st0[4]
- VX_pipe_register → VX_priority_encoder (1) · wb_mask_cur[156]

## VX_icache_l0__pi75b965db 连接

- boundary → VX_bypass_buffer (2) · clk[1], reset[1]
- boundary → VX_dp_ram (2) · clk[1], reset[1]
- boundary → VX_elastic_buffer (2) · clk[1], reset[1]
- VX_bypass_buffer → VX_dp_ram (1) · hit_take[1]
- VX_bypass_buffer → VX_bypass_buffer (1) · r_take[1]
- VX_elastic_buffer → VX_bypass_buffer (1) · r_take[1]

## VX_fetch__IBza0404fd1 连接

- boundary → VX_dp_ram (2) · clk[1], reset[1]
- boundary → VX_elastic_buffer (2) · clk[1], reset[1]
- VX_elastic_buffer → VX_dp_ram (1) · icache_req_fire[1]

## VX_execute_slice__pi1544555a 连接

- boundary → VX_lane_dispatch (3) · slice_id[1], clk[1], reset[1]
- boundary → VX_alu_block (3) · slice_id[1], clk[1], reset[1]
- boundary → VX_lane_gather (2) · clk[1], reset[1]
- boundary → VX_lsu_block (3) · core_id[1], clk[1], reset[1]
- boundary → VX_sfu_block (5) · core_id[1], slice_id[1], cta_bcast[?]
- boundary → VX_fpu_block (3) · slice_id[1], clk[1], reset[1]
- boundary → VX_csr_fpu (2) · clk[1], reset[1]
- VX_csr_fpu → VX_sfu_block (1) · fcsr_rd_data[8]
- VX_sfu_block → VX_csr_fpu (3) · fcsr_wr_data[8], fcsr_wr_sel[3], fcsr_wid[2]
- VX_lsu_block → boundary (3) · lsu_busy[1], lsu_sched_empty[1], lsu_store_empty[1]

## VX_lmem_engine__T2f_P24_AB5 连接

- VX_elastic_buffer → boundary (2) · busy[1], req_ready[1]
- boundary → VX_elastic_buffer (4) · req_valid[1], s1_free[1], clk[1]
- boundary → VX_pipe_register (2) · clk[1], reset[1]
- boundary → boundary (4) · pass_amo[1], perf_held[1], perf_replay[1]

## VX_lmem_bank__W4_P24_AB5 连接

- VX_sp_ram → boundary (2) · a_rdata[32], sram_rdata_a[32]
- boundary → VX_sp_ram (5) · bank_sram_addr[10], sram_read[1], sram_write[1]

## VX_mem_bus_arb__pi0f626d3e 连接

- boundary → VX_stream_arb (2) · clk[1], reset[1]

## VX_operands 连接

- boundary → VX_stream_arb (2) · clk[1], reset[1]

## VX_scoreboard 连接

- VX_generic_arbiter → VX_elastic_buffer (3) · arb_index[2], data_out_w[2], valid_out_w[1]
- VX_elastic_buffer → VX_generic_arbiter (1) · arb_ready[1]
- boundary → VX_generic_arbiter (2) · clk[1], reset[1]
- boundary → VX_elastic_buffer (2) · clk[1], reset[1]

## VX_uuid_gen 连接

- boundary → VX_dp_ram (3) · incr[1], clk[1], reset[1]
- VX_dp_ram → VX_dp_ram (1) · uuid_cntr[32]

## VX_warp_sched_ctx 连接

- boundary → VX_onehot_mux (6) · br_pc[32], cta_PC[32], join_pc[32]
- boundary → VX_pending_size (4) · committed[1], issued[1], clk[1]
- VX_pending_size → boundary (2) · pending_alm_empty[1], pending_empty[1]

## VX_cache_tags__pi22e26e2d 连接

- boundary → VX_dp_ram (8) · line_idx[6], line_idx_n[6], victim_way_oh[4]
- boundary → VX_pipe_register (2) · clk[1], reset[1]
- VX_pipe_register → boundary (3) · dirty_clr_nwb[12], dirty_clr_wb[12], dirty_set[12]
- boundary → boundary (1) · evict_valid[2]

## VX_cache_data__pid77d7805 连接

- boundary → VX_onehot_encoder (1) · tag_matches[4]

## VX_cache_mshr__pi26a986c7 连接

- boundary → VX_dp_ram (4) · allocate_data[143], allocate_valid[1], clk[1]
- boundary → boundary (5) · allocate_pending[4], allocate_pending_ovl[4], allocate_pending_wr[4]
- VX_priority_encoder → boundary (1) · allocate_previd[4]
- VX_dp_ram → boundary (1) · dequeue_data[143]

## VX_cache_tags__pi90333ec0 连接

- boundary → VX_dp_ram (8) · line_idx[5], line_idx_n[5], victim_way_oh[4]
- boundary → VX_pipe_register (2) · clk[1], reset[1]
- VX_pipe_register → boundary (3) · dirty_clr_nwb[12], dirty_clr_wb[12], dirty_set[12]
- boundary → boundary (1) · evict_valid[2]

## VX_cache_data__pi1d2cfa9a 连接

- boundary → VX_onehot_encoder (1) · tag_matches[4]

## VX_cache_mshr__pi3ab6f6e6 连接

- boundary → VX_dp_ram (4) · allocate_data[136], allocate_valid[1], clk[1]
- boundary → boundary (6) · allocate_pending[4], allocate_pending_ovl[4], allocate_pending_wr[4]
- VX_priority_encoder → boundary (1) · allocate_previd[4]
- VX_dp_ram → boundary (1) · dequeue_data[136]

## VX_csr_cta__N4 连接

- boundary → VX_dp_ram (6) · warp_wdata[50], rd_lid[2], warp_waddr[2]
- VX_dp_ram → boundary (2) · rd_cta_rank[50], rd_lane[50]
- boundary → boundary (1) · sched_cta_id[2]

## VX_alu_block__pi9ddb7705 连接

- boundary → VX_alu_int (3) · block_idx[1], clk[1], reset[1]
- boundary → VX_pe_switch (2) · clk[1], reset[1]
- boundary → VX_alu_muldiv (2) · clk[1], reset[1]

## VX_lsu_block__pi0c9a625d 连接

- VX_lsu_mem_path → boundary (3) · busy[1], sched_empty[1], store_empty[1]
- boundary → VX_elastic_buffer (2) · clk[1], reset[1]
- boundary → VX_lsu_mem_path (2) · clk[1], reset[1]
- boundary → VX_stream_arb (2) · clk[1], reset[1]
- VX_elastic_buffer → VX_elastic_buffer (1) · lin_addr_agu[645]

## VX_sfu_block__pi0e6d49c8 连接

- boundary → VX_pe_switch (2) · clk[1], reset[1]
- boundary → VX_wctl_unit (2) · clk[1], reset[1]
- boundary → VX_dp_ram (3) · cta_bcast[338], clk[1], reset[1]
- boundary → VX_csr_unit (4) · fcsr_rd_data[8], core_id[1], clk[1]
- VX_dp_ram → VX_csr_unit (1) · cta_ctx[338]
- VX_csr_unit → boundary (3) · fcsr_wr_data[8], fcsr_wr_sel[3], fcsr_wid[2]

## VX_fpu_block__pi37404b17 连接

- boundary → VX_index_buffer (2) · clk[1], reset[1]
- boundary → VX_pipe_register (2) · clk[1], reset[1]
- boundary → VX_elastic_buffer (2) · clk[1], reset[1]
- VX_elastic_buffer → VX_index_buffer (1) · tag_release[1]

## VX_lsu_agu 连接

- boundary → VX_csa_32 (3) · addend_b[32], addend_c[32], base[32]

## VX_opc_unit 连接

- boundary → VX_stream_xbar (2) · clk[1], reset[1]
- boundary → VX_nz_iterator (2) · clk[1], reset[1]
- boundary → VX_pipe_buffer (2) · clk[1], reset[1]
- boundary → VX_elastic_buffer (2) · clk[1], reset[1]
- VX_stream_xbar → VX_pipe_buffer (3) · gpr_rd_opd[164], gpr_rd_reg[164], gpr_rd_valid[4]
- VX_pipe_buffer → VX_pipe_buffer (5) · gpr_rd_opd_st1[164], gpr_rd_valid_st1[164], pipe_mdata_st1[164]
- VX_pipe_buffer → VX_stream_xbar (1) · gpr_rd_ready[1]
- VX_pipe_buffer → VX_nz_iterator (1) · opd_last_fetch[1]
- VX_nz_iterator → VX_pipe_buffer (1) · pipe_mdata[4]
- VX_pipe_buffer → VX_elastic_buffer (2) · pipe_mdata_st2[147], pipe_valid_st2[1]
- VX_elastic_buffer → VX_pipe_buffer (1) · pipe_ready_st2[1]

## VX_uop_sequencer 连接

- boundary → VX_uop_packld (2) · clk[1], reset[1]

## VX_ipdom_stack__W24_D3_WB2 连接

- boundary → VX_dp_ram (5) · d_val[36], pop[1], push[1]
- boundary → boundary (2) · empty[2], full[2]
- VX_dp_ram → boundary (2) · q_idx[37], q_val[37]
- VX_dp_ram → VX_dp_ram (1) · q_val[37]

## VX_pe_switch__pi89bf5b7f 连接

- boundary → VX_stream_switch (3) · pe_sel[1], clk[1], reset[1]
- boundary → VX_stream_arb (2) · clk[1], reset[1]

## VX_alu_int__pi369013a8 连接

- VX_elastic_buffer → VX_pipe_register (5) · br_dest[270], br_enable[270], br_taken[270]
- boundary → VX_pipe_register (3) · br_wid[1], clk[1], reset[1]
- boundary → VX_elastic_buffer (2) · clk[1], reset[1]

## VX_alu_muldiv__pi93414ab1 连接

- boundary → VX_shift_register (2) · clk[1], reset[1]
- boundary → VX_elastic_adapter (2) · clk[1], reset[1]
- boundary → VX_serial_div (2) · clk[1], reset[1]
- boundary → VX_stream_arb (2) · clk[1], reset[1]
- VX_serial_div → VX_elastic_adapter (1) · div_busy[1]
- VX_stream_arb → VX_elastic_adapter (1) · div_ready_out[2]
- VX_elastic_adapter → VX_serial_div (1) · div_strode[1]
- VX_elastic_adapter → VX_stream_arb (1) · div_valid_out[1]
- VX_shift_register → VX_stream_arb (2) · mul_valid_out[2], mul_hdr_out[?]
- VX_stream_arb → VX_shift_register (1) · mul_ready_in[2]
- VX_shift_register → VX_shift_register (1) · mul_ready_in[1]

## VX_lsu_mem_path__pie42654ca 连接

- VX_lsu_scheduler → boundary (2) · busy[1], sched_empty[1]
- boundary → VX_lsu_scheduler (2) · clk[1], reset[1]
- boundary → VX_lmem_switch (2) · clk[1], reset[1]
- boundary → VX_lsu_adapter (2) · clk[1], reset[1]

## VX_wctl_unit__pi05982fe1 连接

- boundary → VX_pipe_register (2) · clk[1], reset[1]
- boundary → VX_elastic_buffer (2) · clk[1], reset[1]
- VX_elastic_buffer → VX_elastic_buffer (1) · exec_ok[1]
- VX_find_first → VX_pipe_register (3) · sjoin[66], tmc[66], tmc_valid[66]
- VX_popcount → VX_pipe_register (1) · split[3]

## VX_csr_unit__pi048ad4c7 连接

- boundary → VX_csr_data (5) · fcsr_rd_data[8], core_id[1], cta_ctx[?]
- boundary → VX_elastic_buffer (2) · clk[1], reset[1]
- VX_csr_data → boundary (2) · fcsr_wr_data[8], fcsr_wr_sel[3]

## VX_fpu_datapath__N4_T4_O3 连接

- boundary → VX_fpu_std (14) · mask_in[4], op_type[4], tag_in[4]
- VX_fpu_std → boundary (6) · fflags[5], tag_out[4], has_fflags[1]

## VX_stream_xbar__pi810e5e71 连接

- boundary → VX_pipe_register (2) · clk[1], reset[1]
- VX_pipe_register → VX_popcount (1) · per_cycle_collision_r[1]

## VX_stream_xbar__piabbe1b19 连接

- boundary → VX_pipe_register (2) · clk[1], reset[1]
- VX_pipe_register → VX_popcount (1) · per_cycle_collision_r[1]

## VX_stream_xbar__pi1e4c65f8 连接

- boundary → VX_pipe_register (2) · clk[1], reset[1]
- VX_pipe_register → VX_popcount (1) · per_cycle_collision_r[1]

## VX_stream_xbar__pi34fe1c3d 连接

- boundary → VX_pipe_register (2) · clk[1], reset[1]
- VX_pipe_register → VX_popcount (1) · per_cycle_collision_r[2]

## VX_stream_xbar__pif5a5a87b 连接

- boundary → VX_pipe_register (2) · clk[1], reset[1]
- VX_pipe_register → VX_popcount (1) · per_cycle_collision_r[2]

## VX_stream_xbar__N3_Azef7ac116 连接

- boundary → VX_pipe_register (2) · clk[1], reset[1]
- VX_pipe_register → VX_popcount (1) · per_cycle_collision_r[3]

## VX_opc_gpr_bank__B40 连接

- boundary → VX_dp_ram (7) · wr_data[128], wr_byteen[16], wr_addr[6]
- VX_dp_ram → boundary (1) · rd_data[128]

## VX_multiplier__pi94993019 连接

- boundary → VX_pipe_register (2) · enable[1], clk[1]
- VX_pipe_register → boundary (1) · result[66]

## VX_lsu_scheduler__pi2491a6c2 连接

- boundary → VX_mem_scheduler (2) · clk[1], reset[1]
- VX_mem_scheduler → boundary (1) · empty[1]

## VX_lmem_switch__pia73dcd4b 连接

- boundary → VX_elastic_buffer (2) · clk[1], reset[1]
- boundary → VX_stream_arb (2) · clk[1], reset[1]
- VX_elastic_buffer → VX_elastic_buffer (2) · req_global_ok[1], req_local_ok[1]

## VX_lsu_adapter__pi17369660 连接

- boundary → VX_stream_unpack (2) · clk[1], reset[1]
- boundary → VX_stream_pack (2) · clk[1], reset[1]

## VX_fpu_std__O3 连接

- boundary → VX_stream_switch (14) · core_select[4], mask_in[4], op_type[4]
- boundary → VX_stream_arb (3) · ready_out[1], clk[1], reset[1]
- VX_stream_arb → boundary (5) · fflags[5], tag_out[4], has_fflags[1]
- VX_stream_switch → boundary (1) · ready_in[1]

## VX_fdivsqrt_unit 连接

- boundary → VX_pipe_register (5) · ini_in[32], enable[1], mask[1]
- VX_pipe_register → VX_pipe_register (3) · pre_in[146], conv_in[141], nrm_fflags[67]
- boundary → VX_lzc (2) · f32a_sig[32], f32b_sig[32]
- VX_pipe_register → boundary (2) · fflags[37], result[37]
- VX_pipe_register → VX_fp_rounding (5) · s_frm[67], s_sign[67], sub_guard[67]

## VX_mem_scheduler__pi786c909c 连接

- boundary → VX_index_buffer (4) · ibuf_din[118], ibuf_push[1], clk[1]
- boundary → VX_elastic_buffer (4) · core_rsp_ready[1], mem_req_ready[1], clk[1]
- boundary → boundary (1) · core_req_ready[1]
- VX_index_buffer → boundary (3) · core_req_ready[1], core_req_ready_rd[1], req_queue_empty[1]
- VX_elastic_buffer → boundary (13) · mem_req_addr[376], mem_req_byteen[376], mem_req_data[376]
- VX_elastic_buffer → VX_index_buffer (1) · ibuf_pop[1]
- VX_index_buffer → VX_index_buffer (1) · ibuf_push[1]

## VX_pe_serializer__pi798c22db 连接

- boundary → VX_pipe_register (3) · shared_in[10], clk[1], reset[1]
- VX_pipe_register → boundary (3) · pe_data_out[398], pe_mask_out[398], pe_shared_out[398]

## VX_pe_serializer__pi728c74ab 连接

- boundary → VX_pipe_register (3) · shared_in[6], clk[1], reset[1]
- VX_pipe_register → boundary (3) · pe_data_out[266], pe_mask_out[266], pe_shared_out[266]

## VX_pe_serializer__pi7303d7ce 连接

- boundary → VX_pipe_register (3) · shared_in[11], clk[1], reset[1]
- VX_pipe_register → boundary (3) · pe_data_out[143], pe_mask_out[143], pe_shared_out[143]

## VX_fcvt_unit__R20_O1 连接

- boundary → VX_pipe_register (11) · input_sign_s0[32], mant_neg_s0[32], frm[3]
- VX_pipe_register → VX_pipe_register (70) · dst_d_s2[88], dst_h_s2[88], dst_l_s2[88]
- VX_fp_rounding → VX_pipe_register (3) · f2i_ovf_s4[1], res_mag_s4[1], rounded_sign_s4[1]
- VX_pipe_register → boundary (2) · fflags[37], result[37]
- VX_pipe_register → VX_fp_rounding (4) · frm_s4[68], input_sign_s4[68], pre_round_abs_s4[68]
- VX_lzc → VX_pipe_register (2) · renorm_shamt_s1[5], mant_is_zero_s1[1]
- VX_pipe_register → VX_lzc (1) · mant_raw_s1[62]

## VX_pe_serializer__pi9f66c7b8 连接

- boundary → VX_pipe_register (3) · shared_in[9], clk[1], reset[1]
- VX_pipe_register → boundary (3) · pe_data_out[269], pe_mask_out[269], pe_shared_out[269]

## VX_fncp_unit__L2_R20_O1 连接

- boundary → VX_fp_classifier (3) · a32_exp[32], a32_man[32], b32_op[32]
- boundary → VX_pipe_register (7) · dataa[32], datab[32], op_mod[4]
- VX_pipe_register → boundary (2) · fflags[33], result[33]

## VX_mem_coalescer__pie67fc6d6 连接

- boundary → VX_pipe_register (2) · clk[1], reset[1]
- boundary → VX_index_buffer (6) · ibuf_din[47], ibuf_pop[47], ibuf_raddr[47]
- VX_pipe_register → boundary (8) · empty[382], out_req_addr[382], out_req_byteen[382]
- boundary → boundary (4) · in_rsp_tag[47], empty[1], in_rsp_valid[1]
- VX_pipe_register → VX_index_buffer (2) · ibuf_din[382], ibuf_push[382]
- VX_index_buffer → boundary (1) · in_rsp_tag[11]

## VX_fma_unit_rtl__L8 连接

- VX_pipe_register → VX_pipe_register (51) · acc_sign[124], acc_sticky[124], acc_sum[124]
- VX_pipe_register → VX_lzc (1) · acc_sum[124]
- boundary → VX_pipe_register (13) · exc0[32], exp_c[32], exp_prod0[32]
- boundary → VX_fp_classifier (6) · e_a0[32], e_b0[32], e_c0[32]
- VX_fp_classifier → VX_pipe_register (6) · exc0[101], exp_c[101], exp_prod0[101]
- VX_pipe_register → boundary (2) · fflags[37], result[37]
- VX_lzc → VX_pipe_register (1) · lzc_predict[6]

## VX_index_buffer__D66_Sa 连接

- boundary → VX_allocator (5) · read_addr[4], acquire_en[1], release_en[1]
- boundary → VX_dp_ram (5) · write_data[102], read_addr[4], acquire_en[1]
- VX_allocator → boundary (3) · write_addr[4], empty[1], full[1]
- VX_dp_ram → boundary (1) · read_data[102]
- VX_allocator → VX_dp_ram (1) · write_addr[4]

## VX_index_buffer__D4a_S8_L1 连接

- boundary → VX_allocator (5) · read_addr[3], acquire_en[1], release_en[1]
- boundary → VX_dp_ram (5) · write_data[74], read_addr[3], acquire_en[1]
- VX_allocator → boundary (3) · write_addr[3], empty[1], full[1]
- VX_dp_ram → boundary (1) · read_data[74]
- VX_allocator → VX_dp_ram (1) · write_addr[3]

## VX_index_buffer__Db_S8_F1 连接

- boundary → VX_allocator (5) · read_addr[3], acquire_en[1], release_en[1]
- boundary → VX_dp_ram (5) · write_data[11], read_addr[3], acquire_en[1]
- VX_allocator → boundary (3) · write_addr[3], empty[1], full[1]
- VX_dp_ram → boundary (1) · read_data[11]
- VX_allocator → VX_dp_ram (1) · write_addr[3]

## VX_wallace_mul__N18_P30 连接

- VX_csa_tree → VX_ks_adder (2) · carry_vec[48], sum_vec[48]
- VX_ks_adder → boundary (1) · p[48]

## VX_allocator__Sa 连接


## VX_allocator__S8 连接


## VX_allocator__S8_F1 连接


## VX_fifo_queue__D29a_DB4_A2 连接

- VX_pending_size → boundary (5) · size[3], alm_empty[1], alm_full[1]
- boundary → VX_pending_size (4) · pop[1], push[1], clk[1]

## VX_fifo_queue__D299_DB10_Ae_O1 连接

- VX_pending_size → boundary (5) · size[5], alm_empty[1], alm_full[1]
- boundary → VX_pending_size (4) · pop[1], push[1], clk[1]

## VX_fifo_queue__D4_DB4_A2_O1 连接

- VX_pending_size → boundary (5) · size[3], alm_empty[1], alm_full[1]
- boundary → VX_pending_size (4) · pop[1], push[1], clk[1]

## VX_fifo_queue__Db4_DB8_L1 连接

- VX_pending_size → boundary (5) · size[4], alm_empty[1], alm_full[1]
- boundary → VX_pending_size (4) · pop[1], push[1], clk[1]

## VX_fifo_queue__pi33bea95c 连接

- VX_pending_size → boundary (5) · size[3], alm_empty[1], alm_full[1]
- boundary → VX_pending_size (4) · pop[1], push[1], clk[1]

## VX_fifo_queue__pie6d3b175 连接

- VX_pending_size → boundary (5) · size[3], alm_empty[1], alm_full[1]
- boundary → VX_pending_size (4) · pop[1], push[1], clk[1]

## VX_fifo_queue__pidb3aaeb9 连接

- VX_pending_size → boundary (5) · size[3], alm_empty[1], alm_full[1]
- boundary → VX_pending_size (4) · pop[1], push[1], clk[1]

## VX_fifo_queue__D205_DB4 连接

- VX_pending_size → boundary (5) · size[3], alm_empty[1], alm_full[1]
- boundary → VX_pending_size (4) · pop[1], push[1], clk[1]

## VX_fifo_queue__pie6b32489 连接

- VX_pending_size → boundary (5) · size[3], alm_empty[1], alm_full[1]
- boundary → VX_pending_size (4) · pop[1], push[1], clk[1]

## 提示

- Vortex: VX_dcr_bus_if ×3
- Vortex: VX_kmu_bus_if ×2
- Vortex: VX_mem_bus_if ×5
- Vortex: VX_gbar_bus_if ×2
- VX_cluster__pi92fbfa17: VX_mem_bus_if ×8
- VX_socket__Mz1b95a5af: VX_mem_bus_if ×14
- VX_socket__Mz1b95a5af: VX_cache_cluster ×2
- VX_cache_cluster__pie2e1f70e: VX_mem_bus_if ×2
- VX_cache_cluster__pie4bdf171: VX_mem_bus_if ×4
- VX_core__pi3cf66ad2: VX_mem_bus_if ×5
- VX_core__pi3cf66ad2: VX_dcr_flush_if ×3
- VX_cache_wrap__pia9c03d05: VX_mem_bus_if ×8
- VX_cache_wrap__pif8a52df1: VX_mem_bus_if ×8
- VX_cache_wrap__pi12016dd5: VX_mem_bus_if ×4
- VX_cache_wrap__pif997d11e: VX_mem_bus_if ×8
- VX_mem_unit__pia39ca010: VX_mem_bus_if ×2
- VX_dcr_flush__pie5a59cd8: VX_mem_bus_if ×4
- VX_dcr_flush__pie5a59cd8: VX_mem_bus_connect ×3
- VX_cache_bypass__pi4df6c0a8: VX_mem_bus_if ×10
- VX_cache_bypass__pi4df6c0a8: VX_mem_bus_arb ×2
- VX_cache__pi83323a6d: VX_stream_omega ×2
- VX_cache_bypass__pif516eb22: VX_mem_bus_if ×14
- VX_cache_bypass__pif516eb22: VX_mem_bus_arb ×2
- VX_cache__pie05bb450: VX_mem_bus_if ×2
- VX_cache__pie05bb450: VX_stream_omega ×2
- VX_frontend_slice__IBz614ff525: VX_mem_bus_if ×2
- VX_backend_slice__pi6d2fdba4: VX_dispatch_if ×4
- VX_backend_slice__pi6d2fdba4: VX_commit_if ×4
- VX_backend_slice__pi6d2fdba4: VX_pipe_register ×2
- VX_dcr_flush__pif43983d1: VX_mem_bus_if ×4
- VX_dcr_flush__pif43983d1: VX_mem_bus_connect ×3
- VX_issue_slice: VX_ibuffer_if ×4
- VX_cache_bank__pi966cb425: VX_pipe_register ×8
- VX_cache_bank__pi966cb425: VX_onehot_encoder ×2
- VX_cache_bank__pi47236e72: VX_pipe_register ×8
- VX_cache_bank__pi47236e72: VX_onehot_encoder ×2
- VX_execute_slice__pi1544555a: VX_execute_if ×4
- VX_execute_slice__pi1544555a: VX_result_if ×4
- VX_execute_slice__pi1544555a: VX_lane_dispatch ×4
- VX_execute_slice__pi1544555a: VX_lane_gather ×4
- VX_scoreboard: VX_ibuffer_if ×4
- VX_cache_tags__pi22e26e2d: VX_dp_ram ×2
- VX_cache_mshr__pi26a986c7: VX_priority_encoder ×2
- VX_cache_tags__pi90333ec0: VX_dp_ram ×2
- VX_cache_mshr__pi3ab6f6e6: VX_priority_encoder ×2
- VX_alu_block__pi9ddb7705: VX_execute_if ×2
- VX_alu_block__pi9ddb7705: VX_result_if ×3
- VX_lsu_block__pi0c9a625d: VX_result_if ×2
- VX_lsu_block__pi0c9a625d: VX_execute_if ×2
- VX_lsu_block__pi0c9a625d: VX_elastic_buffer ×4
- VX_sfu_block__pi0e6d49c8: VX_execute_if ×2
- VX_sfu_block__pi0e6d49c8: VX_result_if ×2
- VX_opc_unit: VX_pipe_buffer ×2
- VX_lsu_mem_path__pie42654ca: VX_lsu_mem_if ×4
- VX_lsu_mem_path__pie42654ca: VX_mem_bus_if ×2
- VX_wctl_unit__pi05982fe1: VX_popcount ×2
- VX_lmem_switch__pia73dcd4b: VX_elastic_buffer ×2
- VX_fdivsqrt_unit: VX_lzc ×2
- VX_fdivsqrt_unit: VX_pipe_register ×4
- VX_mem_scheduler__pi786c909c: VX_elastic_buffer ×2
- VX_fcvt_unit__R20_O1: VX_pipe_register ×6
- VX_fncp_unit__L2_R20_O1: VX_fp_classifier ×2
- VX_fncp_unit__L2_R20_O1: VX_pipe_register ×2
- VX_fma_unit_rtl__L8: VX_fp_classifier ×3
- VX_fma_unit_rtl__L8: VX_pipe_register ×7
- VX_cache_bank__pi966cb425: pipe_stall → 12 个目标
- VX_cache_bank__pi47236e72: pipe_stall → 12 个目标
- VX_execute_slice__pi1544555a: slice_id → 7 个目标
- VX_fdivsqrt_unit: enable → 4 个目标
- VX_fcvt_unit__R20_O1: enable → 6 个目标
- VX_fma_unit_rtl__L8: enable → 7 个目标
- 可能省略的时钟/复位信号：clk, reset

## 解析警告

- 作用域 'Vortex' 中实例 'kmu' 的端口 'kmu_bus_if' 方向未知，已跳过以避免生成假边。
- 作用域 'Vortex' 中实例 'l3cache' 的端口 'core_bus_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'Vortex' 中实例 'l3cache' 的端口 'core_bus_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'Vortex' 中实例 'l3cache' 的端口 'mem_bus_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'Vortex' 中实例 'l3cache' 的端口 'mem_bus_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'Vortex' 中实例 'kmu_arb' 的端口 'bus_in_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'Vortex' 中实例 'kmu_arb' 的端口 'bus_out_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'Vortex' 中实例 'dcr_cluster_arb' 的端口 'bus_in_if' 方向未知，已跳过以避免生成假边。
- 作用域 'Vortex' 中实例 'dcr_cluster_arb' 的端口 'bus_out_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'Vortex' 中实例 'gbar_arb' 的端口 'bus_in_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'Vortex' 中实例 'gbar_arb' 的端口 'bus_out_if' 方向未知，已跳过以避免生成假边。
- 作用域 'Vortex' 中实例 'gbar_unit' 的端口 'gbar_bus_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cluster__pi92fbfa17' 中实例 'kmu_arb' 的端口 'bus_in_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cluster__pi92fbfa17' 中实例 'kmu_arb' 的端口 'bus_out_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cluster__pi92fbfa17' 中实例 'gbar_arb' 的端口 'bus_in_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cluster__pi92fbfa17' 中实例 'gbar_arb' 的端口 'bus_out_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cluster__pi92fbfa17' 中实例 'l2cache' 的端口 'core_bus_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cluster__pi92fbfa17' 中实例 'l2cache' 的端口 'core_bus_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cluster__pi92fbfa17' 中实例 'l2cache' 的端口 'mem_bus_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cluster__pi92fbfa17' 中实例 'l2cache' 的端口 'mem_bus_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cluster__pi92fbfa17' 中实例 'dcr_socket_arb' 的端口 'bus_in_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cluster__pi92fbfa17' 中实例 'dcr_socket_arb' 的端口 'bus_out_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_socket__Mz1b95a5af' 中实例 'kmu_arb' 的端口 'bus_in_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_socket__Mz1b95a5af' 中实例 'kmu_arb' 的端口 'bus_out_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_socket__Mz1b95a5af' 中实例 'gbar_arb' 的端口 'bus_in_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_socket__Mz1b95a5af' 中实例 'gbar_arb' 的端口 'bus_out_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_socket__Mz1b95a5af' 中实例 'icache' 的端口 'core_bus_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_socket__Mz1b95a5af' 中实例 'icache' 的端口 'mem_bus_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_socket__Mz1b95a5af' 中实例 'dcache' 的端口 'core_bus_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_socket__Mz1b95a5af' 中实例 'dcache' 的端口 'core_bus_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_socket__Mz1b95a5af' 中实例 'dcache' 的端口 'mem_bus_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_socket__Mz1b95a5af' 中实例 'dcache' 的端口 'mem_bus_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_socket__Mz1b95a5af' 中实例 'dcr_core_arb' 的端口 'bus_in_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_socket__Mz1b95a5af' 中实例 'dcr_core_arb' 的端口 'bus_out_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_socket__Mz1b95a5af' 中实例 'icache_widen' 的端口 'bus_in_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_socket__Mz1b95a5af' 中实例 'icache_widen' 的端口 'bus_out_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_core__pi3cf66ad2' 中实例 'dcr_data' 的端口 'dcr_bus_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_core__pi3cf66ad2' 中实例 'dcr_data' 的端口 'dcr_csr_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_core__pi3cf66ad2' 中实例 'dcr_data' 的端口 'dcr_flush_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_core__pi3cf66ad2' 中实例 'csr_mpm' 的端口 'dcr_csr_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_core__pi3cf66ad2' 中实例 'icache_l0_arb' 的端口 'bus_in_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_core__pi3cf66ad2' 中实例 'icache_l0_arb' 的端口 'bus_out_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_core__pi3cf66ad2' 中实例 'icache_dcr_flush' 的端口 'dcr_flush_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_core__pi3cf66ad2' 中实例 'icache_dcr_flush' 的端口 'core_bus_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_core__pi3cf66ad2' 中实例 'icache_dcr_flush' 的端口 'cache_bus_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_core__pi3cf66ad2' 中实例 'scheduler' 的端口 'slice_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_core__pi3cf66ad2' 中实例 'scheduler' 的端口 'warp_shared_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_core__pi3cf66ad2' 中实例 'scheduler' 的端口 'kmu_bus_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_core__pi3cf66ad2' 中实例 'scheduler' 的端口 'gbar_bus_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_core__pi3cf66ad2' 中实例 'mem_unit' 的端口 'lmem_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_core__pi3cf66ad2' 中实例 'mem_unit' 的端口 'lsu_dcache_bus_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_core__pi3cf66ad2' 中实例 'mem_unit' 的端口 'lsu_dcache_bus_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_core__pi3cf66ad2' 中实例 'mem_unit' 的端口 'dcr_flush_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_core__pi3cf66ad2' 中实例 'mem_unit' 的端口 'dcache_bus_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_core__pi3cf66ad2' 中实例 'mem_unit' 的端口 'dcache_bus_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_scheduler' 中实例 'cta_dispatcher' 的端口 'kmu_bus_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_scheduler' 中实例 'warp_shared_unit' 的端口 'warp_shared_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_scheduler' 中实例 'warp_shared_unit' 的端口 'gbar_bus_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_compute_slice__pif09fae26' 中实例 'frontend_slice' 的端口 'slice_sched_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_compute_slice__pif09fae26' 中实例 'frontend_slice' 的端口 'icache_bus_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_compute_slice__pif09fae26' 中实例 'frontend_slice' 的端口 'decode_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_compute_slice__pif09fae26' 中实例 'backend_slice' 的端口 'decode_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_compute_slice__pif09fae26' 中实例 'backend_slice' 的端口 'branch_ctl_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_compute_slice__pif09fae26' 中实例 'backend_slice' 的端口 'warp_ctl_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_compute_slice__pif09fae26' 中实例 'backend_slice' 的端口 'sched_csr_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_compute_slice__pif09fae26' 中实例 'backend_slice' 的端口 'lmem_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_compute_slice__pif09fae26' 中实例 'backend_slice' 的端口 'dcache_bus_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_compute_slice__pif09fae26' 中实例 'backend_slice' 的端口 'dcache_bus_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_compute_slice__pif09fae26' 中实例 'backend_slice' 的端口 'warp_shared_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_mem_unit__pia39ca010' 中实例 'lmem_unit' 的端口 'lsu_mem_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_mem_unit__pia39ca010' 中实例 'lmem_unit' 的端口 'dma_wr_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_mem_unit__pia39ca010' 中实例 'lmem_unit' 的端口 'dma_rd_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_warp_shared_unit' 中实例 'bar_unit' 的端口 'gbar_bus_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_dcr_flush__pie5a59cd8' 中实例 'dcache_arb_in_0_connect' 的端口 'bus_in_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_dcr_flush__pie5a59cd8' 中实例 'dcache_arb_in_0_connect' 的端口 'bus_out_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_dcr_flush__pie5a59cd8' 中实例 'dcache_arb_in_1_connect' 的端口 'bus_in_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_dcr_flush__pie5a59cd8' 中实例 'dcache_arb_in_1_connect' 的端口 'bus_out_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_dcr_flush__pie5a59cd8' 中实例 'dcache_flush_arb' 的端口 'bus_in_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_dcr_flush__pie5a59cd8' 中实例 'dcache_flush_arb' 的端口 'bus_in_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_dcr_flush__pie5a59cd8' 中实例 'dcache_flush_arb' 的端口 'bus_out_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_dcr_flush__pie5a59cd8' 中实例 'cache_bus_connect' 的端口 'bus_in_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_dcr_flush__pie5a59cd8' 中实例 'cache_bus_connect' 的端口 'bus_out_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pi4df6c0a8' 中实例 'core_bus_nc_switch' 的端口 'bus_in_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pi4df6c0a8' 中实例 'core_bus_nc_switch' 的端口 'bus_in_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pi4df6c0a8' 中实例 'core_bus_nc_switch' 的端口 'bus_out_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pi4df6c0a8' 中实例 'core_bus_nc_switch' 的端口 'bus_out_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pi4df6c0a8' 中实例 'core_bus_nc_arb' 的端口 'bus_in_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pi4df6c0a8' 中实例 'core_bus_nc_arb' 的端口 'bus_in_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pi4df6c0a8' 中实例 'core_bus_nc_arb' 的端口 'bus_out_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pi4df6c0a8' 中实例 'core_bus_nc_arb' 的端口 'bus_out_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pi4df6c0a8' 中实例 'mem_bus_out_arb' 的端口 'bus_in_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pi4df6c0a8' 中实例 'mem_bus_out_arb' 的端口 'bus_in_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pi4df6c0a8' 中实例 'mem_bus_out_arb' 的端口 'bus_out_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pi4df6c0a8' 中实例 'mem_bus_out_arb' 的端口 'bus_out_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pif516eb22' 中实例 'core_bus_nc_switch' 的端口 'bus_in_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pif516eb22' 中实例 'core_bus_nc_switch' 的端口 'bus_in_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pif516eb22' 中实例 'core_bus_nc_switch' 的端口 'bus_out_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pif516eb22' 中实例 'core_bus_nc_switch' 的端口 'bus_out_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pif516eb22' 中实例 'core_bus_nc_switch' 的端口 'bus_out_if[2]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pif516eb22' 中实例 'core_bus_nc_switch' 的端口 'bus_out_if[3]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pif516eb22' 中实例 'core_bus_nc_arb' 的端口 'bus_in_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pif516eb22' 中实例 'core_bus_nc_arb' 的端口 'bus_in_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pif516eb22' 中实例 'core_bus_nc_arb' 的端口 'bus_out_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pif516eb22' 中实例 'core_bus_nc_arb' 的端口 'bus_out_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pif516eb22' 中实例 'mem_bus_out_arb' 的端口 'bus_in_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pif516eb22' 中实例 'mem_bus_out_arb' 的端口 'bus_in_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pif516eb22' 中实例 'mem_bus_out_arb' 的端口 'bus_in_if[2]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pif516eb22' 中实例 'mem_bus_out_arb' 的端口 'bus_in_if[3]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pif516eb22' 中实例 'mem_bus_out_arb' 的端口 'bus_out_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_cache_bypass__pif516eb22' 中实例 'mem_bus_out_arb' 的端口 'bus_out_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_frontend_slice__IBz614ff525' 中实例 'icache_l0' 的端口 'core_bus_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_frontend_slice__IBz614ff525' 中实例 'icache_l0' 的端口 'mem_bus_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_frontend_slice__IBz614ff525' 中实例 'warp_sched' 的端口 'sched_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_frontend_slice__IBz614ff525' 中实例 'warp_sched' 的端口 'decode_sched_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_frontend_slice__IBz614ff525' 中实例 'warp_sched' 的端口 'schedule_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_frontend_slice__IBz614ff525' 中实例 'fetch' 的端口 'icache_bus_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_frontend_slice__IBz614ff525' 中实例 'fetch' 的端口 'schedule_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_frontend_slice__IBz614ff525' 中实例 'fetch' 的端口 'fetch_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_frontend_slice__IBz614ff525' 中实例 'decode' 的端口 'fetch_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_frontend_slice__IBz614ff525' 中实例 'decode' 的端口 'decode_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_frontend_slice__IBz614ff525' 中实例 'decode' 的端口 'decode_sched_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'issue_slice' 的端口 'decode_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'issue_slice' 的端口 'writeback_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'issue_slice' 的端口 'dispatch_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'issue_slice' 的端口 'dispatch_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'issue_slice' 的端口 'dispatch_if[2]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'issue_slice' 的端口 'dispatch_if[3]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'execute_slice' 的端口 'dispatch_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'execute_slice' 的端口 'dispatch_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'execute_slice' 的端口 'dispatch_if[2]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'execute_slice' 的端口 'dispatch_if[3]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'execute_slice' 的端口 'commit_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'execute_slice' 的端口 'commit_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'execute_slice' 的端口 'commit_if[2]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'execute_slice' 的端口 'commit_if[3]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'execute_slice' 的端口 'branch_ctl_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'execute_slice' 的端口 'lmem_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'execute_slice' 的端口 'dcache_bus_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'execute_slice' 的端口 'dcache_bus_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'execute_slice' 的端口 'warp_shared_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'execute_slice' 的端口 'warp_ctl_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'execute_slice' 的端口 'sched_csr_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'commit_slice' 的端口 'commit_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'commit_slice' 的端口 'commit_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'commit_slice' 的端口 'commit_if[2]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'commit_slice' 的端口 'commit_if[3]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_backend_slice__pi6d2fdba4' 中实例 'commit_slice' 的端口 'writeback_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_dcr_flush__pif43983d1' 中实例 'dcache_arb_in_0_connect' 的端口 'bus_in_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_dcr_flush__pif43983d1' 中实例 'dcache_arb_in_0_connect' 的端口 'bus_out_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_dcr_flush__pif43983d1' 中实例 'dcache_arb_in_1_connect' 的端口 'bus_in_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_dcr_flush__pif43983d1' 中实例 'dcache_arb_in_1_connect' 的端口 'bus_out_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_dcr_flush__pif43983d1' 中实例 'dcache_flush_arb' 的端口 'bus_in_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_dcr_flush__pif43983d1' 中实例 'dcache_flush_arb' 的端口 'bus_in_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_dcr_flush__pif43983d1' 中实例 'dcache_flush_arb' 的端口 'bus_out_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_dcr_flush__pif43983d1' 中实例 'cache_bus_connect' 的端口 'bus_in_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_dcr_flush__pif43983d1' 中实例 'cache_bus_connect' 的端口 'bus_out_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_issue_slice' 中实例 'ibuffer' 的端口 'decode_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_issue_slice' 中实例 'ibuffer' 的端口 'ibuffer_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_issue_slice' 中实例 'ibuffer' 的端口 'ibuffer_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_issue_slice' 中实例 'ibuffer' 的端口 'ibuffer_if[2]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_issue_slice' 中实例 'ibuffer' 的端口 'ibuffer_if[3]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_issue_slice' 中实例 'scoreboard' 的端口 'writeback_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_issue_slice' 中实例 'scoreboard' 的端口 'ibuffer_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_issue_slice' 中实例 'scoreboard' 的端口 'ibuffer_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_issue_slice' 中实例 'scoreboard' 的端口 'ibuffer_if[2]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_issue_slice' 中实例 'scoreboard' 的端口 'ibuffer_if[3]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_issue_slice' 中实例 'scoreboard' 的端口 'scoreboard_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_issue_slice' 中实例 'operands' 的端口 'writeback_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_issue_slice' 中实例 'operands' 的端口 'scoreboard_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_issue_slice' 中实例 'operands' 的端口 'operands_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_issue_slice' 中实例 'dispatcher' 的端口 'operands_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_issue_slice' 中实例 'dispatcher' 的端口 'dispatch_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_issue_slice' 中实例 'dispatcher' 的端口 'dispatch_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_issue_slice' 中实例 'dispatcher' 的端口 'dispatch_if[2]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_issue_slice' 中实例 'dispatcher' 的端口 'dispatch_if[3]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'alu_dispatch' 的端口 'dispatch_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'alu_dispatch' 的端口 'execute_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'alu_block' 的端口 'execute_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'alu_block' 的端口 'result_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'alu_block' 的端口 'branch_ctl_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'alu_gather' 的端口 'result_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'alu_gather' 的端口 'commit_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'lsu_dispatch' 的端口 'dispatch_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'lsu_dispatch' 的端口 'execute_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'lsu_block' 的端口 'execute_in_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'lsu_block' 的端口 'result_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'lsu_block' 的端口 'lmem_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'lsu_block' 的端口 'dcache_bus_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'lsu_block' 的端口 'dcache_bus_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'lsu_gather' 的端口 'result_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'lsu_gather' 的端口 'commit_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'sfu_dispatch' 的端口 'dispatch_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'sfu_dispatch' 的端口 'execute_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'sfu_block' 的端口 'execute_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'sfu_block' 的端口 'result_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'sfu_block' 的端口 'sched_csr_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'sfu_block' 的端口 'warp_shared_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'sfu_block' 的端口 'warp_ctl_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'sfu_gather' 的端口 'result_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'sfu_gather' 的端口 'commit_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'fpu_dispatch' 的端口 'dispatch_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'fpu_dispatch' 的端口 'execute_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'fpu_block' 的端口 'execute_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'fpu_block' 的端口 'result_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'fpu_block' 的端口 'fpu_csr_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'fpu_gather' 的端口 'result_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'fpu_gather' 的端口 'commit_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_execute_slice__pi1544555a' 中实例 'csr_fpu' 的端口 'fpu_csr_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_alu_block__pi9ddb7705' 中实例 'pe_switch' 的端口 'execute_in_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_alu_block__pi9ddb7705' 中实例 'pe_switch' 的端口 'result_out_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_alu_block__pi9ddb7705' 中实例 'pe_switch' 的端口 'execute_out_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_alu_block__pi9ddb7705' 中实例 'pe_switch' 的端口 'execute_out_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_alu_block__pi9ddb7705' 中实例 'pe_switch' 的端口 'result_in_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_alu_block__pi9ddb7705' 中实例 'pe_switch' 的端口 'result_in_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_alu_block__pi9ddb7705' 中实例 'alu_int' 的端口 'execute_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_alu_block__pi9ddb7705' 中实例 'alu_int' 的端口 'branch_ctl_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_alu_block__pi9ddb7705' 中实例 'alu_int' 的端口 'result_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_alu_block__pi9ddb7705' 中实例 'muldiv_unit' 的端口 'execute_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_alu_block__pi9ddb7705' 中实例 'muldiv_unit' 的端口 'result_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_lsu_block__pi0c9a625d' 中实例 'mem_path' 的端口 'client_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_lsu_block__pi0c9a625d' 中实例 'mem_path' 的端口 'lmem_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_lsu_block__pi0c9a625d' 中实例 'mem_path' 的端口 'dcache_bus_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_lsu_block__pi0c9a625d' 中实例 'mem_path' 的端口 'dcache_bus_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_sfu_block__pi0e6d49c8' 中实例 'pe_switch' 的端口 'execute_in_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_sfu_block__pi0e6d49c8' 中实例 'pe_switch' 的端口 'result_out_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_sfu_block__pi0e6d49c8' 中实例 'pe_switch' 的端口 'execute_out_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_sfu_block__pi0e6d49c8' 中实例 'pe_switch' 的端口 'execute_out_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_sfu_block__pi0e6d49c8' 中实例 'pe_switch' 的端口 'result_in_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_sfu_block__pi0e6d49c8' 中实例 'pe_switch' 的端口 'result_in_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_sfu_block__pi0e6d49c8' 中实例 'wctl_unit' 的端口 'execute_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_sfu_block__pi0e6d49c8' 中实例 'wctl_unit' 的端口 'warp_shared_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_sfu_block__pi0e6d49c8' 中实例 'wctl_unit' 的端口 'warp_ctl_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_sfu_block__pi0e6d49c8' 中实例 'wctl_unit' 的端口 'result_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_sfu_block__pi0e6d49c8' 中实例 'csr_unit' 的端口 'execute_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_sfu_block__pi0e6d49c8' 中实例 'csr_unit' 的端口 'sched_csr_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_sfu_block__pi0e6d49c8' 中实例 'csr_unit' 的端口 'result_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_lsu_mem_path__pie42654ca' 中实例 'lsu_scheduler' 的端口 'client_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_lsu_mem_path__pie42654ca' 中实例 'lsu_scheduler' 的端口 'lsu_mem_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_lsu_mem_path__pie42654ca' 中实例 'lmem_switch' 的端口 'lsu_in_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_lsu_mem_path__pie42654ca' 中实例 'lmem_switch' 的端口 'global_out_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_lsu_mem_path__pie42654ca' 中实例 'lmem_switch' 的端口 'local_out_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_lsu_mem_path__pie42654ca' 中实例 'dcache_adapter' 的端口 'lsu_mem_if' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_lsu_mem_path__pie42654ca' 中实例 'dcache_adapter' 的端口 'mem_bus_if[0]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_lsu_mem_path__pie42654ca' 中实例 'dcache_adapter' 的端口 'mem_bus_if[1]' 方向未知，已跳过以避免生成假边。
- 作用域 'VX_csr_unit__pi048ad4c7' 中实例 'csr_data' 的端口 'sched_csr_if' 方向未知，已跳过以避免生成假边。
