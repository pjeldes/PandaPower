import pandapower as pp
import pandapower.shortcircuit as sc
import pandas as pd

def run_complete_simulation():
    # 1. Crear red
    net = pp.create_empty_network()

    # 2. Barras
    b_mt = pp.create_bus(net, vn_kv=4.12, name="Barra MT 4.12kV")
    b_ccm = pp.create_bus(net, vn_kv=0.48, name="Barra CCM 480V")

    # 3. Red Externa (CORREGIDO: rx_max es obligatorio para cortocircuito)
    pp.create_ext_grid(
        net, 
        bus=b_mt, 
        s_sc_max_mva=100, 
        rx_max=0.1,     # Relación R/X (Ajuste pedido por el error)
        x0x_max=1.0,    # Relación de reactancia secuencia cero/positiva
        r0x_max=0.1     # Relación de resistencia secuencia cero/positiva
    )

    # 4. Transformador
    trafo = pp.create_transformer_from_parameters(
        net, hv_bus=b_mt, lv_bus=b_ccm, 
        sn_mva=1.0, vn_hv_kv=4.12, vn_lv_kv=0.48, 
        vkr_percent=1.5, vk_percent=6, pfe_kw=2, i0_percent=0.4,
        name="T1_MT_CCM"
    )

    # 5. Interruptor Principal (et="t")
    pp.create_switch(net, bus=b_mt, element=trafo, et="t", closed=True, name="Int_Principal_680A")

    # 6. Cargas (12 unidades) con sus interruptores (et="b")
    potencias_mw = [0.05, 0.03, 0.08, 0.04, 0.02, 0.12, 0.05, 0.03, 0.09, 0.04, 0.01, 0.06]
    for i, p in enumerate(potencias_mw):
        b_carga = pp.create_bus(net, vn_kv=0.48, name=f"Bus_Carga_{i+1}")
        pp.create_switch(net, bus=b_ccm, element=b_carga, et="b", closed=True, name=f"Sw_C_{i+1}")
        pp.create_load(net, bus=b_carga, p_mw=p, q_mvar=p*0.3, name=f"Carga_{i+1}")

    # 7. Ejecutar Flujo de Potencia
    pp.runpp(net)
    print("--- FLUJO DE POTENCIA COMPLETADO ---")
    print(f"Carga del Trafo: {net.res_trafo.loading_percent.values[0]:.2f}%")

    # 8. Ejecutar Cortocircuito (fault="3ph")
    # El parámetro 'case="max"' ahora encontrará 'rx_max' en la red externa
    sc.calc_sc(net, case="max", fault="3ph")
    
    print("\n--- RESULTADOS DE CORRIENTE DE FALLA (kA) ---")
    # Filtramos solo los resultados de los buses que creamos
    results = net.res_bus_sc[['ikss_ka']].copy()
    print(results)

    # ---------------------------------------------------------
    # 9. EVALUACIÓN DE SELECTIVIDAD (Lógica manual)
    # ---------------------------------------------------------
    print("\n--- EVALUACIÓN DE SELECTIVIDAD ---")
    I_SET_PRINCIPAL_MT = 0.600 # 600A en el lado de 4.12kV
    I_SET_CARGA_BT = 150.0      # 150A en el lado de 480V
    
    # Tomamos la falla en la Carga 1 (Bus índice 2 usualmente)
    i_falla_bt_ka = net.res_bus_sc.ikss_ka.iloc[2] 
    i_falla_bt_a = i_falla_bt_ka * 1000
    
    # Tiempo carga (Muy Inversa, TMS 0.05)
    t_carga = 0.05 * (13.5 / ((i_falla_bt_a / I_SET_CARGA_BT) - 1))
    
    # Tiempo Principal (Reflejado a MT, TMS 0.25)
    i_falla_mt_a = i_falla_bt_a * (0.48 / 4.12)
    t_principal = 0.25 * (13.5 / ((i_falla_mt_a / (I_SET_PRINCIPAL_MT * 1000)) - 1))
    
    print(f"Falla en Carga 1: {i_falla_bt_ka:.2f} kA")
    print(f"Tiempo Int. Carga: {t_carga:.3f} s")
    print(f"Tiempo Int. Principal: {t_principal:.3f} s")
    print(f"Margen: {t_principal - t_carga:.3f} s")

if __name__ == "__main__":
    run_complete_simulation()