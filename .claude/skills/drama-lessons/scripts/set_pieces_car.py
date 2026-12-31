# The front of a British right-hand-drive family hatchback, real measures (metres). The car's nose points to -y (towards the camera side):
# the driver's right hand is at -x, so the steering wheel is at x = -0.36. Hips of both seats: z = 0.56, y = 0.
FAB, FAB2, PLA, PLA2, LIN, BLK = (.17, .17, .19), (.23, .23, .25), (.10, .10, .11), (.16, .16, .17), (.62, .60, .56), (.04, .04, .045)
PAINT = (.30, .36, .42)
rbox("car_floor", (0, 0.1, 0.25), (1.40, 2.7, 0.06), BLK, r=.02)
for n, sx in (("driver", -0.36), ("passenger", 0.36)):
    rbox(f"seat_{n}_cushion", (sx, -0.13, 0.40), (0.36, 0.52, 0.15), FAB2, (-8, 0, 0), .05)
    for e in (-1, 1): rbox(f"seat_{n}_side{e}", (sx + e * 0.215, -0.12, 0.425), (0.10, 0.52, 0.17), FAB, (-8, 0, 0), .045)
    # the back leans 22 degrees; it starts behind the hips
    rbox(f"seat_{n}_back", (sx, 0.305, 0.79), (0.36, 0.10, 0.62), FAB2, (-22, 0, 0), .05, .92)
    for e in (-1, 1): rbox(f"seat_{n}_wing{e}", (sx + e * 0.205, 0.285, 0.74), (0.09, 0.12, 0.50), FAB, (-22, 0, e * 6), .045, .8)
    for e in (-1, 1): tube(f"seat_{n}_post{e}", [(sx + e * .06, 0.40, 1.07), (sx + e * .06, 0.42, 1.17)], .006, (.5, .5, .5))
    rbox(f"seat_{n}_headrest", (sx, 0.43, 1.215), (0.24, 0.085, 0.16), FAB, (-14, 0, 0), .045)
    e = -1 if sx < 0 else 1   # the seat belt hangs from the middle pillar to the buckle side
    tube(f"belt_{n}", [(e * 0.665, 0.30, 1.20), (e * 0.67, 0.27, 0.75), (e * 0.66, 0.25, 0.42)], .012, BLK)
# back seat
rbox("rear_cushion", (0, 1.02, 0.42), (1.24, 0.48, 0.18), FAB2, (-8, 0, 0), .06); rbox("rear_back", (0, 1.36, 0.82), (1.24, 0.14, 0.62), FAB2, (-24, 0, 0), .06)
for sx in (-0.38, 0.38): rbox(f"rear_headrest{sx}", (sx, 1.53, 1.19), (0.25, 0.09, 0.15), FAB, (-14, 0, 0), .04)
# dashboard: one curved profile along the width
prof = [(-0.66, .99), (-0.58, .985), (-0.545, .95), (-0.555, .86), (-0.60, .80), (-0.60, .66), (-0.66, .60), (-1.05, .60), (-1.12, .93), (-0.95, .985)]
v, f = [], []; xs = [-0.70, -0.6, -0.36, -0.12, 0, .12, .36, .6, .70]; n = len(prof)
for x in xs: v += [(x, y - 0.05 * (x / .7) ** 2, z) for y, z in prof]
for i in range(len(xs) - 1): f += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
f += [tuple(range(n)), tuple(range((len(xs) - 1) * n, len(xs) * n))[::-1]]
o = link("dashboard", v, f, PLA2, False); b = o.modifiers.new("b", "BEVEL"); b.width = .012; b.segments = 3
rbox("binnacle", (-0.36, -0.60, 1.01), (0.34, 0.20, 0.07), PLA, (0, 0, 0), .03)
rbox("screen", (0, -0.535, 0.90), (0.20, 0.02, 0.115), BLK, (8, 0, 0), .01)
for x in (-0.60, -0.155, 0.155, 0.60): rbox(f"vent{x}", (x, -0.545, 0.915), (0.085, 0.025, 0.06), BLK, (0, 0, 0), .01)
rbox("glovebox", (0.36, -0.592, 0.73), (0.40, 0.02, 0.12), PLA, r=.01)
rbox("centre_stack", (0, -0.60, 0.72), (0.24, 0.12, 0.26), PLA, (0, 0, 0), .03)
# console between the seats: gear lever, two cup holders, handbrake, armrest
rbox("console", (0, -0.14, 0.42), (0.17, 0.86, 0.24), PLA2, (0, 0, 0), .025)
tube("gear_lever", [(0, -0.40, .53), (0, -0.385, .66)], .009, PLA); bpy.ops.mesh.primitive_uv_sphere_add(radius=.024, location=(0, -0.383, .67)); bpy.context.object.data.materials.append(mat(BLK)); bpy.context.object.name = "gear_knob"
for y in (-0.235, -0.135):
    bpy.ops.mesh.primitive_torus_add(major_radius=.041, minor_radius=.005, location=(0, y, .542)); bpy.context.object.data.materials.append(mat((.3, .3, .32))); bpy.context.object.name = f"holder_ring{y}"
    bpy.ops.mesh.primitive_cylinder_add(radius=.039, depth=.004, location=(0, y, .542)); bpy.context.object.data.materials.append(mat((.01, .01, .01))); bpy.context.object.name = f"holder{y}"
rbox("handbrake", (0.03, 0.02, 0.575), (0.028, 0.20, 0.03), BLK, (12, 0, 0), .012); rbox("armrest", (0, 0.22, 0.60), (0.15, 0.24, 0.07), FAB, r=.03)
# steering wheel: 37 cm, tilted 25 degrees, in front of the driver only
wc = Vector((-0.36, -0.40, 0.93)); bpy.ops.mesh.primitive_torus_add(major_radius=.178, minor_radius=.015, major_segments=64, location=wc, rotation=(math.radians(65), 0, 0)); w = bpy.context.object; w.name = "steering_wheel"; w.data.materials.append(mat(BLK)); bpy.ops.object.shade_smooth()
R3 = w.rotation_euler.to_matrix(); P3 = lambda x, y: tuple(wc + R3 @ Vector((x, y, -0.02)))
for a in (0, 180, 270): tube(f"spoke{a}", [P3(0, 0), P3(.17 * math.cos(math.radians(a)), .17 * math.sin(math.radians(a)))], .016, PLA)
hub = rbox("wheel_hub", P3(0, 0), (0.13, 0.11, 0.05), PLA, (65, 0, 0), .02); tube("column", [P3(0, 0), (-0.36, -0.62, 0.83)], .03, BLK)
# doors, window frames, pillars, roof
for e in (-1, 1):
    rbox(f"door_front{e}", (e * 0.715, -0.30, 0.67), (0.08, 1.06, 0.60), PLA2, r=.03); rbox(f"door_rear{e}", (e * 0.715, 0.80, 0.67), (0.08, 0.98, 0.60), PLA2, r=.03)
    rbox(f"door_arm{e}", (e * 0.655, -0.18, 0.70), (0.07, 0.42, 0.06), PLA, r=.02); rbox(f"door_cloth{e}", (e * 0.672, -0.22, 0.82), (0.015, 0.66, 0.15), FAB2, r=.007)
    tube(f"door_handle{e}", [(e * .665, -0.44, .84), (e * .65, -0.40, .845), (e * .665, -0.34, .84)], .009, (.45, .45, .47))
    A0, A1, B1, C1 = (e * .69, -1.05, .97), (e * .575, -0.40, 1.41), (e * .575, .38, 1.445), (e * .56, 1.35, 1.40)
    tube(f"pillar_A{e}", [A0, (e * .635, -0.72, 1.21), A1], .032, LIN); tube(f"roof_rail{e}", [A1, B1, C1], .034, LIN)
    rbox(f"pillar_B{e}", (e * .645, .36, 1.20), (0.045, .11, .52), LIN, (0, -e * 14, 0), .02); tube(f"pillar_C{e}", [(e * .69, 1.40, .97), C1], .05, LIN)
    tube(f"window_sill{e}", [(e * .70, -1.0, .975), (e * .70, 1.4, .975)], .018, BLK)
    rbox(f"visor{e}", (e * .30, -0.30, 1.40), (.36, .17, .02), LIN, (-18, 0, 0), .009); tube(f"grab{e}", [(e * .55, -0.05, 1.40), (e * .52, 0.0, 1.375), (e * .52, .12, 1.375), (e * .55, .17, 1.40)], .009, LIN)
    rbox(f"door_mirror{e}", (e * .90, -0.78, 1.03), (.20, .10, .13), PAINT, r=.04)
v, f = [], []; nx, ny = 9, 12
for j in range(ny + 1):
    y = -0.42 + j * 1.80 / ny
    for i in range(nx + 1): x = -0.585 + i * 1.17 / nx; v.append((x, y, 1.475 - .10 * (x / .585) ** 2 * .45 - .06 * ((y - .3) / .9) ** 2))
for j in range(ny):
    for i in range(nx): a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
o = link("roof_lining", v, f, LIN); so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = -.03
tube("windscreen_top", [(-.575, -.40, 1.41), (0, -.44, 1.43), (.575, -.40, 1.41)], .02, LIN)
rbox("rear_mirror", (0, -0.44, 1.335), (.23, .03, .065), BLK, (-6, 0, 0), .02); tube("mirror_arm", [(0, -.45, 1.36), (0, -.47, 1.415)], .008, BLK)
rbox("bonnet", (0, -1.72, .90), (1.46, 1.18, .10), PAINT, (-6, 0, 0), .05); rbox("tailgate", (0, 1.62, .78), (1.36, .08, .5), PLA2, r=.03)
# what stands outside, soft in the background: parked cars with rounded cabins, a low shop, a hedge, bare trees, bay lines
def parked(n, x, y, rgb, rz=0):
    c = rbox(n, (x, y, .60), (1.76, 4.2, .62), rgb, (0, 0, rz), .16); t = rbox(n + "_top", (x, y + .15, 1.13), (1.56, 2.3, .56), (.14, .16, .18), (0, 0, rz), .2, .82)
    for ex in (-.80, .80):
        for ey in (-1.3, 1.3): bpy.ops.mesh.primitive_cylinder_add(radius=.31, depth=.2, location=(x + ex, y + ey, .31), rotation=(0, math.pi / 2, 0)); bpy.context.object.data.materials.append(mat((.03, .03, .03)))
parked("car_e", 3.4, .6, (.72, .72, .74)); parked("car_w", -3.6, 1.0, (.36, .12, .12)); parked("car_b1", -2.6, 9.5, (.85, .85, .86)); parked("car_b2", 1.2, 9.8, (.22, .30, .44)); parked("car_b3", 5.0, 9.4, (.30, .33, .31))
rbox("shop", (3, 27, 2.8), (46, 8, 5.6), (.70, .60, .48), r=.05); rbox("shop_glass", (0, 22.9, 1.6), (16, .2, 2.8), (.35, .45, .5), r=.02); rbox("canopy", (0, 22.2, 3.3), (17, 1.8, .3), (.35, .37, .4), r=.03)
for x in (-9, 11): rbox(f"hedge{x}", (x, 5, .7), (1, 22, 1.4), (.20, .28, .14), r=.2)
for x, y in ((-6, 15), (7, 16)):
    tube(f"tree{x}", [(x, y, 0), (x + .05, y, 2.2), (x - .1, y, 4.6)], .09, (.25, .2, .16))
    for k in range(9): a = k * 2.4; tube(f"twig{x}{k}", [(x, y, 2 + k * .27), (x + math.cos(a) * 1.1, y + math.sin(a) * 1.1, 3 + k * .3)], .025, (.25, .2, .16))
for x in (-1.35, 1.35, 4.05, -4.05): rbox(f"bay{x}", (x, 0, .006), (.10, 4.8, .012), (.85, .85, .85), r=.003)
rbox("ground", (0, 10, .002), (60, 60, .006), (.22, .22, .23), r=.001)
# in front of the car (seen from the back seat): the row opposite, the supermarket, a lamp post, trees
for i, (x, c) in enumerate(((-5.6, (.20, .28, .42)), (-2.7, (.80, .80, .82)), (.2, (.45, .10, .10)), (3.1, (.30, .32, .34)), (6.0, (.85, .85, .86)))): parked(f"car_f{i}", x, -11.5, c, 180)
rbox("shop_f", (2, -32, 3), (60, 8, 6), (.66, .52, .40), r=.05); rbox("shop_f_glass", (-2, -27.9, 1.7), (18, .2, 3), (.35, .45, .5), r=.02); rbox("shop_f_band", (-2, -27.8, 4.2), (20, .3, 1.0), (.85, .85, .84), r=.02)
rbox("ground_f", (0, -20, .002), (70, 40, .006), (.22, .22, .23), r=.001); tube("lamp_f", [(-6.5, -15, 0), (-6.5, -15, 6)], .07, (.5, .5, .52))
