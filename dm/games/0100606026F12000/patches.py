# FINAL FANTASY RESONANCE (0100606026F12000), v65536 (1.0.1).
# EXPERIMENT (branch ffr-duo): the iPhone Duo inner screen shape, 1920x1344 (1.43:1).
# UNCONDITIONAL for now: every 1920x1080 constant pair the game hands Unreal gets the taller height,
# and the handheld 1280x720 gets 1280x896. Gating on DM_SCREEN_ASPECT comes once the picture works
# (this build has no frame-step state page, so a stub cannot read the host's height yet).
# Offsets and their owners: SCREEN_SHAPE_NOTES.md. Each is `movk xN,#imm16,lsl #32` (the height in
# the upper 32 bits of a packed FIntPoint); only the imm16 field changes.

CUTS = {'84e182f72ee1da4f477804bd05b54c15': [
    # main+0x417735c(this, bool docked): GameUserSettings->SetScreenResolution(docked ? 1920x1080 : 1280x720)
    (0x417738c, '085ac0f2', '0870c0f2', 'FFR resolution switch, handheld height: movk x8,#0x2d0,lsl#32 (720) -> #0x380 (896)'),
    (0x4177390, '0987c0f2', '09a8c0f2', 'FFR resolution switch, docked height: movk x9,#0x438,lsl#32 (1080) -> #0x540 (1344)'),
    # the default of the resolution table lookup (main+0x4279ef8 nearest-match loop falls back to it)
    (0x42d30cc, '0087c0f2', '00a8c0f2', 'FFR resolution table default height: movk x0,#0x438,lsl#32 -> #0x540'),
    # object defaults holding a 1920x1080 pair (owners not identified)
    (0x14be74c, '0887c0f2', '08a8c0f2', 'FFR 1920x1080 object default (stack struct +0xec): height -> 1344'),
    (0x3262304, '0887c0f2', '08a8c0f2', 'FFR 1920x1080 object default (+0x340): height -> 1344'),
    (0x32b2974, '0987c0f2', '09a8c0f2', 'FFR 1920x1080 object default (+0x274): height -> 1344'),
    # The r.SetRes sink (FSystemResolution, main+0x33a74b0): parses the cvar string (0x33a6940) into
    # X (w20) / Y (w21) / window mode, stores GSystemResolution (0x8c29440 X, +4 Y, +8 mode) and hands
    # (X, Y) to the window listeners (vtable +0x68 at 0x33a75e8 -> main+0x5250f0, which writes the window
    # size globals 0x77c61a8/0x77c61b0). Probe (DM_PROBE=main:0x5250f0) showed 1920x1080 arriving here at
    # frame 5 with none of the sites above running, so the height is set here: Y = X*0xb334>>16 (= X*0.7:
    # 1920->1344, 1280->896). The window-mode clamp (0->0, 1->1, else 2) becomes a plain copy: the parser
    # and the stored mode only produce 0..2. adrp/ldr of the old X stay in place.
    (0x33a751c, 'e80f40b9', 'f30f40b9', 'FFR r.SetRes sink: ldr w8,[sp,#0xc] -> ldr w19,[sp,#0xc] (window mode, 0..2)'),
    (0x33a7520, '29008052', 'b5534329', 'FFR r.SetRes sink: mov w9,#1 -> ldp w21,w20,[x29,#0x18] (Y, X)'),
    (0x33a7524, '1f050071', '89669652', 'FFR r.SetRes sink: cmp w8,#1 -> mov w9,#0xb334'),
    (0x33a7528, 'b5534329', '957e091b', 'FFR r.SetRes sink: ldp -> mul w21,w20,w9'),
    (0x33a752c, '2905891a', 'b57e1053', 'FFR r.SetRes sink: cinc -> lsr w21,w21,#16 (Y = X*0.7)'),
    (0x33a7530, '1f010071', '1f2003d5', 'FFR r.SetRes sink: cmp w8,#0 -> nop'),
    (0x33a753c, 'f303891a', '1f2003d5', 'FFR r.SetRes sink: csel w19 -> nop'),
    # FMinimalViewInfo::CalculateProjectionMatrixGivenViewRectangle (main+0x293213c; x0 view info, w1 axis
    # constraint, x2 constrained rect, x3 projection data). bConstrainAspectRatio is view+0x68 bit 0
    # (reflection params 0x6aaa378, outer size 0x8a0, setter 0x1f5c988); +0x64/+0x60 the axis-override
    # bool/value. With the bit set the caller's letterboxed rect (CalculateViewExtents at the camera's 16:9)
    # becomes the constrained view rect: the in-engine bars. As the PC mod does: skip the constrained path
    # and use Maintain-X FOV, so the taller frame shows more above and below.
    (0x293218c, 'e8020037', '1f2003d5', 'FFR projection: tbnz bConstrainAspectRatio -> nop (never constrain)'),
    (0x29321b4, 'aa028b1a', '2a008052', 'FFR projection: csel axis constraint -> mov w10,#1 (Maintain X FOV)'),
]}

BINDING = [
    {'what': 'FFR 1920x1344 screen shape (experiment)', 'now': 'build', 'goal': 'game', 'purpose': 'screen shape',
     'why': 'the game picks its render size from constants in its own code, not from the window size the host reports',
     'checked': 'capstone disassembly of v65536 main at each site (ffr-experiment/ffr_dis.py); unconditional, experiment only'},
]
