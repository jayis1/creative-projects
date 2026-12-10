from solver import Acoustic2D, Grid, point_source

sim = Acoustic2D(Grid(41, 41, 1.0, 1.0, 0.2, 1.0), sponge=5)
traces = sim.run(40, point_source(20, 20, amplitude=0.02, frequency=0.8, delay=1.0), receivers=[(20, 20), (20, 25)])
assert all(len(trace) == 40 for trace in traces.values())
print("example ok; receiver:", traces[(20, 25)][-1], "energy:", sim.energy())
