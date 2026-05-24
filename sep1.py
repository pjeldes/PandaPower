import pandapower as pp
import pandapower.plotting as plot

# 1. Crear red vacía
net = pp.create_empty_network()

# 2. Crear las barras PRIMERO y asignarles coordenadas (x, y)
# x e y pueden ser cualquier número, solo sirven para separar los puntos en el dibujo
b1 = pp.create_bus(net, vn_kv=220, name="Barra Norte", geodata=(0, 0))
b2 = pp.create_bus(net, vn_kv=220, name="Barra Sur", geodata=(0, -5))

# 3. Crear generador (Referencia única en b1)
pp.create_gen(net, bus=b1, p_mw=0, vm_pu=1.0, slack=True, name="Generador Principal")

# 4. Crear Cargas en b2
pp.create_load(net, bus=b2, p_mw=100)
pp.create_load(net, bus=b2, p_mw=150)
pp.create_load(net, bus=b2, p_mw=800)

# 5. Crear la línea (Ojo: Cambié el cable a uno de 220kV, el que tenías era de 10kV)
pp.create_line(net, from_bus=b1, to_bus=b2, length_km=10, std_type="490-AL1/64-ST1A 220.0")

# 6. Ejecutar el flujo de potencia
pp.runpp(net)

print("--- Resultados de Barras (p.u.) ---")
print(net.res_bus.vm_pu)

# 7. DIBUJAR
plot.simple_plot(net, bus_size=1.2, line_width=2.0)
# Esto dibujará la red y pondrá los nombres de las barras y elementos
plot.simple_plot(net, bus_size=1.0, bct_size=1.0, plot_loads=True, plot_gens=True)