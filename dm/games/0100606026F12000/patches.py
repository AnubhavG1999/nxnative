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
]}

BINDING = [
    {'what': 'FFR 1920x1344 screen shape (experiment)', 'now': 'build', 'goal': 'game', 'purpose': 'screen shape',
     'why': 'the game picks its render size from constants in its own code, not from the window size the host reports',
     'checked': 'capstone disassembly of v65536 main at each site (ffr-experiment/ffr_dis.py); unconditional, experiment only'},
]
