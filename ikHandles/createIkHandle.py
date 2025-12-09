import sys
from maya import cmds, OpenMayaUI as omui
from PySide6 import QtCore, QtWidgets
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QWidget
from shiboken6 import wrapInstance
from PySide6.QtUiTools import QUiLoader


def maya_main_window():
    """
    Retorna la ventana principal de Maya como un objeto QWidget
    """
    main_window_ptr = omui.MQtUtil.mainWindow()
    return wrapInstance(int(main_window_ptr), QtWidgets.QWidget)

ui_path = r"C:\Users\danie\Documents\dev\Maya\plugins\ikHandles\ui\simple_ikHandleWidget.ui"
class MainWindow(QWidget):

    solvers = ["ikRPsolver", "ikSCsolver", "ikSplineSolver"]
    
    dialog_instance = None
    def __init__(self, parent=None):
        # Check if there's an existing dialog instance and close it
        if MainWindow.dialog_instance:
            try:
                # Attempt to close and delete the existing dialog instance
                MainWindow.dialog_instance.close()
                MainWindow.dialog_instance.deleteLater()
            except:
                # Ignore any errors that might occur during the process
                pass
        
        # Obtener parent si no se proporciona (Get parent if not provided)
        if parent is None:
            parent = maya_main_window()
            
        super(MainWindow, self).__init__(parent)
        
        # Guardar referencia (Save reference)
        MainWindow.dialog_instance = self

        ui_file = QtCore.QFile(ui_path)
        ui_file.open(QtCore.QFile.ReadOnly)    
        loader = QUiLoader()
        self.window = loader.load(ui_file)

        self.window.ikHandleButton.clicked.connect(self.buttonIkHandlePressed)
        self.window.addSelectionButton1.clicked.connect(lambda: self.addJoint(self.window.startTextEdit))
        self.window.addSelectionButton2.clicked.connect(lambda: self.addJoint(self.window.endTextEdit))

        self.window.solverComboBox.addItems(self.solvers)

    def addJoint(self, textWidget):
        selected_node = cmds.ls(selection=True)
        if selected_node:
            selection = selected_node[0]
            if not cmds.objectType(selection, isType='joint'):
                cmds.warning("El objeto seleccionado no es una articulación (joint).")
                return
            textWidget.setPlainText(selection)
            
        
        # Aquí ya puedes acceder a los widgets definidos en el .ui
        # Here you can already access the widgets defined in the .ui file
        # por ejemplo, si tienes un botón llamado "pushButton":
        # for example, if you have a button called "pushButton":
        # self.pushButton.clicked.connect(self.funcion)
    def buttonIkHandlePressed(self):
        # Get start joint text from UI
        start = self.window.startTextEdit.toPlainText()
        # Get end joint text from UI
        end = self.window.endTextEdit.toPlainText()
        if not cmds.objExists(start) or not cmds.objExists(end):
            cmds.warning("Los objetos especificados no existen en la escena.")
            return
        solver = self.window.solverComboBox.currentText()
        ik_handle_name = cmds.ikHandle(sj=start, ee=end, solver=solver)[0]
        #cmds.select(ik_handle_name)
        self.createCtrls(ik_handle_name, ikJoint=end)

    def createCtrls(self, ikHandle, ikJoint):
        circle = cmds.circle(nr=(0,1,0), c=(0,0,0), r=1, n="{}_CTRL".format(ikHandle))[0]
        cmds.matchTransform(circle, ikJoint, scale=False, rotation=True, position=True)
        #cmds.parentConstraint(circle, ikHandle, mo=True)
        cmds.scale( 8, 8, 10, circle, a=True)
        cmds.makeIdentity(circle, apply=True, t=1, r=1, s=1, n=0)
        cmds.parentConstraint(circle, ikHandle, mo=True)

        

def show_ui():
    """
    Función principal MainWindowpara mostrar la UI
    """
    dialog = MainWindow()
    dialog.window.show()
    return dialog

show_ui()