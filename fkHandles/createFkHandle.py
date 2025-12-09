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

ui_path = r"C:\Users\danie\Documents\dev\Maya\plugins\fkHandles\ui\simple_fkHandleWidget.ui"
child_ui_path = r"C:\Users\danie\Documents\dev\Maya\plugins\fkHandles\ui\childitem.ui"

class ChildWidget(QWidget):

    def __init__(self, level, parent=None):
        # Obtener parent si no se proporciona (Get parent if not provided)
        if parent is None:
            parent = maya_main_window()
            
        super(ChildWidget, self).__init__(parent)
        
        ui_file = QtCore.QFile(child_ui_path)
        ui_file.open(QtCore.QFile.ReadOnly)    
        loader = QUiLoader()
        self.window = loader.load(ui_file)
        self.window.addJointButton.clicked.connect(lambda: self.addJoint(self.window.jointTextEdit))

        joint_name = 'child{}_fk_CTRL'.format(level)

        self.window.childTagLevel.setText(joint_name)


    def addJoint(self, textLabel, selected_node=None):
        selected_node = cmds.ls(selection=True) if not selected_node else selected_node
        if selected_node:
            selection = selected_node[0]
            if not cmds.objectType(selection, isType='joint'):
                cmds.warning("El objeto seleccionado no es una articulación (joint).")
                return
            textLabel.setPlainText(selection)
        



class MainWindow(QWidget):

    childLevel = 0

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

        self.window.addFkJointButton.clicked.connect(self.addChilWidget)
        self.window.createFkChainButton.clicked.connect(self.buttonCreateFkChainPressed)

    def addChilWidget(self):
        child_widget = ChildWidget(level=self.childLevel, parent=self)
        self.window.childVerticalLayout.addWidget(child_widget.window)
        self.childLevel += 1
        return child_widget

    def buttonCreateFkChainPressed(self):
        childWidgets = []
    
        count = self.window.childVerticalLayout.count()
        if count == 0:
            cmds.warning("No se han agregado articulaciones (joints) para la cadena FK.")
            return
        else:
            for i in range(count):
                item = self.window.childVerticalLayout.itemAt(i)
                widget = item.widget()
                if widget is not None:  # Verificar que es un widget y no otro layout
                    print(widget.childTagLevel.text())
                    childWidgets.append(widget)
            
            self.createFkChain(childWidgets)

        
    def createFkChain(self, childList, currentIndex = 0):
        if(currentIndex >= len(childList)):
            return
        if(currentIndex == 0):
            self.createCtrls(childList[currentIndex].jointTextEdit.toPlainText(), childList[currentIndex].childTagLevel.text())
        else:
            ctrl = self.createCtrls(childList[currentIndex].jointTextEdit.toPlainText(), childList[currentIndex].childTagLevel.text())
            cmds.parent(ctrl, childList[currentIndex-1].childTagLevel.text())
        self.createFkChain(childList, currentIndex + 1)

 

    def createCtrls(self, fkJoint, ctrlName):
        circle = cmds.circle(nr=(0,1,0), c=(0,0,0), r=1, n=ctrlName)[0]
        cmds.matchTransform(circle, fkJoint, scale=False, rotation=True, position=True)
        #cmds.parentConstraint(circle, fkJoint, mo=True)
        cmds.scale( 8, 8, 10, circle, a=True)
        cmds.makeIdentity(circle, apply=True, t=1, r=1, s=1, n=0)
        cmds.parentConstraint(circle, fkJoint, mo=True)
        return circle

        

def show_ui():
    """
    Función principal MainWindowpara mostrar la UI
    """
    dialog = MainWindow()
    dialog.window.show()
    return dialog

def simulateAction(window):
    child1 = window.addChilWidget()
    child1.addJoint(child1.window.jointTextEdit, [r'RightShoulder'])
    child2 = window.addChilWidget()
    child2.addJoint(child2.window.jointTextEdit, [r'RightArm'])
    window.buttonCreateFkChainPressed()


w = show_ui()
simulateAction(w)