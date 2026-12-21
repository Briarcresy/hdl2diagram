# HLS_fp17_add

22 个模块，5 个作用域。方括号表示位宽，连接按同组线网名去重。

## 模块

- `HLS_fp17_add` · input ×7 (chn_a_rsc_z[17], chn_b_rsc_z[17], nvdla_core_clk[1], nvdla_core_rstn[1]) · output ×4 (chn_o_rsc_z[17], chn_a_rsc_lz[1], chn_b_rsc_lz[1], chn_o_rsc_lz[1]) · 子模块 FP17_ADD_chn_a_rsci_unreg ×1, FP17_ADD_chn_b_rsci_unreg ×1, FP17_ADD_chn_o_rsci_unreg ×1, HLS_fp17_add_core ×1
- `FP17_ADD_chn_o_rsci_unreg` · input ×1 (in_0[1]) · output ×1 (outsig[1])
- `FP17_ADD_chn_b_rsci_unreg` · input ×1 (in_0[1]) · output ×1 (outsig[1])
- `FP17_ADD_chn_a_rsci_unreg` · input ×1 (in_0[1]) · output ×1 (outsig[1])
- `HLS_fp17_add_core` · input ×10 (chn_a_rsc_z[17], chn_b_rsc_z[17], nvdla_core_clk[1], nvdla_core_rstn[1]) · output ×6 (chn_o_rsc_z[17], chn_a_rsc_lz[1], chn_b_rsc_lz[1], chn_o_rsc_lz[1]) · 子模块 FP17_ADD_leading_sign_23_0 ×1, FP17_ADD_mgc_shift_bl_v4 ×2, FP17_ADD_mgc_shift_l_v4 ×1, HLS_fp17_add_core_chn_a_rsci ×1, HLS_fp17_add_core_chn_b_rsci ×1, HLS_fp17_add_core_chn_o_rsci ×1, HLS_fp17_add_core_staller ×1, HLS_fp17_add_core_core_fsm ×1
- `FP17_ADD_leading_sign_23_0` · input ×1 (mantissa[23]) · output ×1 (rtn[5])
- `HLS_fp17_add_core_core_fsm` · 参数 core_rlp_C_0, main_C_0 · input ×3 (nvdla_core_clk[1], nvdla_core_rstn[1], core_wen[1]) · output ×1 (fsm_output[2])
- `HLS_fp17_add_core_staller` · input ×5 (nvdla_core_clk[1], nvdla_core_rstn[1], chn_a_rsci_wen_comp[1], chn_b_rsci_wen_comp[1]) · output ×2 (core_wen[1], core_wten[1])
- `HLS_fp17_add_core_chn_o_rsci` · input ×9 (chn_o_rsci_d[17], nvdla_core_clk[1], nvdla_core_rstn[1], chn_o_rsc_vz[1]) · output ×4 (chn_o_rsc_z[17], chn_o_rsc_lz[1], chn_o_rsci_bawt[1], chn_o_rsci_wen_comp[1]) · 子模块 FP17_ADD_mgc_out_stdreg_wait_v1 ×1, HLS_fp17_add_core_chn_o_rsci_chn_o_wait_ctrl ×1, HLS_fp17_add_core_chn_o_rsci_chn_o_wait_dp ×1
- `HLS_fp17_add_core_chn_b_rsci` · input ×9 (chn_b_rsc_z[17], nvdla_core_clk[1], nvdla_core_rstn[1], chn_b_rsc_vz[1]) · output ×4 (chn_b_rsci_d_mxwt[17], chn_b_rsc_lz[1], chn_b_rsci_bawt[1], chn_b_rsci_wen_comp[1]) · 子模块 FP17_ADD_mgc_in_wire_wait_v1 ×1, HLS_fp17_add_core_chn_b_rsci_chn_b_wait_ctrl ×1, HLS_fp17_add_core_chn_b_rsci_chn_b_wait_dp ×1
- `HLS_fp17_add_core_chn_a_rsci` · input ×9 (chn_a_rsc_z[17], nvdla_core_clk[1], nvdla_core_rstn[1], chn_a_rsc_vz[1]) · output ×4 (chn_a_rsci_d_mxwt[17], chn_a_rsc_lz[1], chn_a_rsci_bawt[1], chn_a_rsci_wen_comp[1]) · 子模块 FP17_ADD_mgc_in_wire_wait_v1 ×1, HLS_fp17_add_core_chn_a_rsci_chn_a_wait_ctrl ×1, HLS_fp17_add_core_chn_a_rsci_chn_a_wait_dp ×1
- `FP17_ADD_mgc_shift_bl_v4__pi1` · 参数 width_a, signd_a, width_s, width_z · input ×2 (a[11], s[7]) · output ×1 (z[23])
- `FP17_ADD_mgc_shift_l_v4__pi2` · 参数 width_a, signd_a, width_s, width_z · input ×2 (a[23], s[5]) · output ×1 (z[23])
- `HLS_fp17_add_core_chn_o_rsci_chn_o_wait_dp` · input ×5 (nvdla_core_clk[1], nvdla_core_rstn[1], chn_o_rsci_oswt[1], chn_o_rsci_biwt[1]) · output ×2 (chn_o_rsci_bawt[1], chn_o_rsci_wen_comp[1])
- `HLS_fp17_add_core_chn_o_rsci_chn_o_wait_ctrl` · input ×8 (nvdla_core_clk[1], nvdla_core_rstn[1], chn_o_rsci_oswt[1], core_wen[1]) · output ×3 (chn_o_rsci_biwt[1], chn_o_rsci_bdwt[1], chn_o_rsci_ld_core_sct[1])
- `HLS_fp17_add_core_chn_b_rsci_chn_b_wait_dp` · input ×6 (chn_b_rsci_d[17], nvdla_core_clk[1], nvdla_core_rstn[1], chn_b_rsci_oswt[1]) · output ×3 (chn_b_rsci_d_mxwt[17], chn_b_rsci_bawt[1], chn_b_rsci_wen_comp[1])
- `HLS_fp17_add_core_chn_b_rsci_chn_b_wait_ctrl` · input ×8 (nvdla_core_clk[1], nvdla_core_rstn[1], chn_b_rsci_oswt[1], core_wen[1]) · output ×3 (chn_b_rsci_biwt[1], chn_b_rsci_bdwt[1], chn_b_rsci_ld_core_sct[1])
- `HLS_fp17_add_core_chn_a_rsci_chn_a_wait_dp` · input ×6 (chn_a_rsci_d[17], nvdla_core_clk[1], nvdla_core_rstn[1], chn_a_rsci_oswt[1]) · output ×3 (chn_a_rsci_d_mxwt[17], chn_a_rsci_bawt[1], chn_a_rsci_wen_comp[1])
- `HLS_fp17_add_core_chn_a_rsci_chn_a_wait_ctrl` · input ×8 (nvdla_core_clk[1], nvdla_core_rstn[1], chn_a_rsci_oswt[1], core_wen[1]) · output ×3 (chn_a_rsci_biwt[1], chn_a_rsci_bdwt[1], chn_a_rsci_ld_core_sct[1])
- `FP17_ADD_mgc_in_wire_wait_v1__pi3` · 参数 rscid, width · input ×3 (z[17], ld[1], vz[1]) · output ×3 (d[17], vd[1], lz[1])
- `FP17_ADD_mgc_in_wire_wait_v1__pi4` · 参数 rscid, width · input ×3 (z[17], ld[1], vz[1]) · output ×3 (d[17], vd[1], lz[1])
- `FP17_ADD_mgc_out_stdreg_wait_v1__pi5` · 参数 rscid, width · input ×3 (d[17], ld[1], vz[1]) · output ×3 (z[17], vd[1], lz[1])

## HLS_fp17_add 连接

- HLS_fp17_add_core → boundary (4) · chn_o_rsc_z[17], chn_a_rsc_lz[1], chn_b_rsc_lz[1]
- boundary → HLS_fp17_add_core (7) · chn_a_rsc_z[17], chn_b_rsc_z[17], chn_a_rsc_vz[1]
- FP17_ADD_chn_a_rsci_unreg → HLS_fp17_add_core (1) · chn_a_rsci_oswt[1]
- HLS_fp17_add_core → FP17_ADD_chn_a_rsci_unreg (1) · chn_a_rsci_oswt_unreg_iff[1]
- HLS_fp17_add_core → FP17_ADD_chn_b_rsci_unreg (1) · chn_a_rsci_oswt_unreg_iff[1]
- FP17_ADD_chn_b_rsci_unreg → HLS_fp17_add_core (1) · chn_b_rsci_oswt[1]
- FP17_ADD_chn_o_rsci_unreg → HLS_fp17_add_core (1) · chn_o_rsci_oswt[1]
- HLS_fp17_add_core → FP17_ADD_chn_o_rsci_unreg (1) · chn_o_rsci_oswt_unreg[1]

## HLS_fp17_add_core 连接

- HLS_fp17_add_core_chn_a_rsci → boundary (2) · chn_a_rsc_lz[1], chn_a_rsci_oswt_unreg_pff[1]
- boundary → HLS_fp17_add_core_chn_a_rsci (5) · chn_a_rsc_z[17], chn_a_rsc_vz[1], chn_a_rsci_oswt[1]
- HLS_fp17_add_core_chn_b_rsci → boundary (2) · chn_a_rsci_oswt_unreg_pff[1], chn_b_rsc_lz[1]
- HLS_fp17_add_core_chn_o_rsci → boundary (4) · chn_o_rsc_z[17], chn_a_rsci_oswt_unreg_pff[1], chn_o_rsc_lz[1]
- HLS_fp17_add_core_core_fsm → boundary (1) · chn_a_rsci_oswt_unreg_pff[2]
- HLS_fp17_add_core_chn_a_rsci → HLS_fp17_add_core_staller (1) · chn_a_rsci_wen_comp[1]
- boundary → HLS_fp17_add_core_chn_b_rsci (5) · chn_b_rsc_z[17], chn_b_rsc_vz[1], chn_b_rsci_oswt[1]
- HLS_fp17_add_core_chn_b_rsci → HLS_fp17_add_core_staller (1) · chn_b_rsci_wen_comp[1]
- boundary → HLS_fp17_add_core_chn_o_rsci (4) · chn_o_rsc_vz[1], chn_o_rsci_oswt[1], nvdla_core_clk[1]
- HLS_fp17_add_core_chn_o_rsci → HLS_fp17_add_core_staller (1) · chn_o_rsci_wen_comp[1]
- HLS_fp17_add_core_staller → HLS_fp17_add_core_chn_a_rsci (2) · core_wen[1], core_wten[1]
- HLS_fp17_add_core_staller → HLS_fp17_add_core_chn_b_rsci (2) · core_wen[1], core_wten[1]
- HLS_fp17_add_core_staller → HLS_fp17_add_core_chn_o_rsci (2) · core_wen[1], core_wten[1]
- HLS_fp17_add_core_staller → HLS_fp17_add_core_core_fsm (1) · core_wen[1]
- FP17_ADD_leading_sign_23_0 → FP17_ADD_mgc_shift_l_v4 (1) · libraries_leading_sign_23_0_b9d2f049d7a95593b985a5e76dea79445444_1[5]
- boundary → HLS_fp17_add_core_staller (2) · nvdla_core_clk[1], nvdla_core_rstn[1]
- boundary → HLS_fp17_add_core_core_fsm (2) · nvdla_core_clk[1], nvdla_core_rstn[1]

## HLS_fp17_add_core_chn_o_rsci 连接

- FP17_ADD_mgc_out_stdreg_wait_v1 → boundary (2) · chn_o_rsc_z[17], chn_o_rsc_lz[1]
- boundary → FP17_ADD_mgc_out_stdreg_wait_v1 (2) · chn_o_rsci_d[17], chn_o_rsc_vz[1]
- HLS_fp17_add_core_chn_o_rsci_chn_o_wait_dp → boundary (2) · chn_o_rsci_bawt[1], chn_o_rsci_wen_comp[1]
- HLS_fp17_add_core_chn_o_rsci_chn_o_wait_ctrl → HLS_fp17_add_core_chn_o_rsci_chn_o_wait_dp (2) · chn_o_rsci_bdwt[1], chn_o_rsci_biwt[1]
- boundary → HLS_fp17_add_core_chn_o_rsci_chn_o_wait_ctrl (7) · chn_o_rsci_iswt0[1], chn_o_rsci_ld_core_psct[1], chn_o_rsci_oswt[1]
- HLS_fp17_add_core_chn_o_rsci_chn_o_wait_ctrl → FP17_ADD_mgc_out_stdreg_wait_v1 (1) · chn_o_rsci_ld_core_sct[1]
- boundary → HLS_fp17_add_core_chn_o_rsci_chn_o_wait_dp (3) · chn_o_rsci_oswt[1], nvdla_core_clk[1], nvdla_core_rstn[1]
- FP17_ADD_mgc_out_stdreg_wait_v1 → HLS_fp17_add_core_chn_o_rsci_chn_o_wait_ctrl (1) · chn_o_rsci_vd[1]

## HLS_fp17_add_core_chn_b_rsci 连接

- FP17_ADD_mgc_in_wire_wait_v1 → boundary (1) · chn_b_rsc_lz[1]
- boundary → FP17_ADD_mgc_in_wire_wait_v1 (2) · chn_b_rsc_z[17], chn_b_rsc_vz[1]
- HLS_fp17_add_core_chn_b_rsci_chn_b_wait_dp → boundary (3) · chn_b_rsci_d_mxwt[17], chn_b_rsci_bawt[1], chn_b_rsci_wen_comp[1]
- HLS_fp17_add_core_chn_b_rsci_chn_b_wait_ctrl → HLS_fp17_add_core_chn_b_rsci_chn_b_wait_dp (2) · chn_b_rsci_bdwt[1], chn_b_rsci_biwt[1]
- FP17_ADD_mgc_in_wire_wait_v1 → HLS_fp17_add_core_chn_b_rsci_chn_b_wait_dp (1) · chn_b_rsci_d[17]
- boundary → HLS_fp17_add_core_chn_b_rsci_chn_b_wait_ctrl (7) · chn_b_rsci_iswt0[1], chn_b_rsci_ld_core_psct[1], chn_b_rsci_oswt[1]
- HLS_fp17_add_core_chn_b_rsci_chn_b_wait_ctrl → FP17_ADD_mgc_in_wire_wait_v1 (1) · chn_b_rsci_ld_core_sct[1]
- boundary → HLS_fp17_add_core_chn_b_rsci_chn_b_wait_dp (3) · chn_b_rsci_oswt[1], nvdla_core_clk[1], nvdla_core_rstn[1]
- FP17_ADD_mgc_in_wire_wait_v1 → HLS_fp17_add_core_chn_b_rsci_chn_b_wait_ctrl (1) · chn_b_rsci_vd[1]

## HLS_fp17_add_core_chn_a_rsci 连接

- FP17_ADD_mgc_in_wire_wait_v1 → boundary (1) · chn_a_rsc_lz[1]
- boundary → FP17_ADD_mgc_in_wire_wait_v1 (2) · chn_a_rsc_z[17], chn_a_rsc_vz[1]
- HLS_fp17_add_core_chn_a_rsci_chn_a_wait_dp → boundary (3) · chn_a_rsci_d_mxwt[17], chn_a_rsci_bawt[1], chn_a_rsci_wen_comp[1]
- HLS_fp17_add_core_chn_a_rsci_chn_a_wait_ctrl → HLS_fp17_add_core_chn_a_rsci_chn_a_wait_dp (2) · chn_a_rsci_bdwt[1], chn_a_rsci_biwt[1]
- FP17_ADD_mgc_in_wire_wait_v1 → HLS_fp17_add_core_chn_a_rsci_chn_a_wait_dp (1) · chn_a_rsci_d[17]
- boundary → HLS_fp17_add_core_chn_a_rsci_chn_a_wait_ctrl (7) · chn_a_rsci_iswt0[1], chn_a_rsci_ld_core_psct[1], chn_a_rsci_oswt[1]
- HLS_fp17_add_core_chn_a_rsci_chn_a_wait_ctrl → FP17_ADD_mgc_in_wire_wait_v1 (1) · chn_a_rsci_ld_core_sct[1]
- boundary → HLS_fp17_add_core_chn_a_rsci_chn_a_wait_dp (3) · chn_a_rsci_oswt[1], nvdla_core_clk[1], nvdla_core_rstn[1]
- FP17_ADD_mgc_in_wire_wait_v1 → HLS_fp17_add_core_chn_a_rsci_chn_a_wait_ctrl (1) · chn_a_rsci_vd[1]

## 提示

- HLS_fp17_add_core: FP17_ADD_mgc_shift_bl_v4 ×2
- HLS_fp17_add_core: core_wen → 4 个目标
- 可能省略的时钟/复位信号：nvdla_core_clk, nvdla_core_rstn
