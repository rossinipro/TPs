from maya import cmds
from maya import mel


def create_shelf():
    shelf_name = "BouncingBall"
    top_shelf = mel.eval("$tmp = $gShelfTopLevel")

    if cmds.shelfLayout(shelf_name, exists=True):
        buttons = cmds.shelfLayout(shelf_name, query=True, childArray=True) or []
        for button in buttons:
            cmds.deleteUI(button)
    else:
        cmds.shelfLayout(shelf_name, parent=top_shelf)

    cmds.shelfButton(
        parent=shelf_name,
        label="BouncingBall",
        annotation="Ouvrir Bouncing Ball",
        image1="bouncingball.png",
        imageOverlayLabel="BouncingBall",
        command="import bouncingball.main; bouncingball.main.main()",
        sourceType="python",
    )
