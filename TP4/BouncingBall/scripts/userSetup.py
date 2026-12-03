from maya import cmds

def _init_BouncingBall():
    from BouncingBall import shelf
    shelf.create_shelf()

if not cmds.about(batch=True):
    cmds.evalDeferred(_init_BouncingBall)