"""Add-in Fusion : bouton 'Regenerer les alveoles' (panneau Modifier de l'espace Solide)."""
import adsk.core, adsk.fusion, os, sys, importlib, traceback

_dir = os.path.dirname(os.path.abspath(__file__))
if _dir not in sys.path:
    sys.path.insert(0, _dir)
import alveoles_core

CMD_ID = 'RegenAlveolesCmd'
PANEL_ID = 'SolidModifyPanel'
_handlers = []


def _param(design, name):
    p = design.userParameters.itemByName(name)
    if p is None:
        raise RuntimeError("Parametre '%s' absent : ouvre le design de la boite a toploaders." % name)
    return p


class ExecuteHandler(adsk.core.CommandEventHandler):
    def notify(self, args):
        app = adsk.core.Application.get()
        ui = app.userInterface
        try:
            importlib.reload(alveoles_core)
            design = adsk.fusion.Design.cast(app.activeProduct)
            inputs = args.command.commandInputs
            new_params = {
                'graine': str(inputs.itemById('graine').value),
                'hex_var': str(round(inputs.itemById('hex_var').valueOne, 3)),
            }
            for n in ('hex_bruit', 'hex_d', 'hex_gap', 'r_hex'):
                new_params[n] = inputs.itemById(n).expression
            prog = ui.createProgressDialog()
            prog.isCancelButtonShown = True
            prog.show('Alveoles', 'Dessin des alveoles : %v / %m', 0, 1, 0)
            try:
                msg = alveoles_core.regenerate(design, prog, new_params)
            finally:
                prog.hide()
            ui.messageBox('Alveoles regenerees.\n\n' + msg, 'Regenerer les alveoles')
        except Exception:
            ui.messageBox('Erreur :\n' + traceback.format_exc(), 'Regenerer les alveoles')


class CreatedHandler(adsk.core.CommandCreatedEventHandler):
    def notify(self, args):
        app = adsk.core.Application.get()
        ui = app.userInterface
        try:
            design = adsk.fusion.Design.cast(app.activeProduct)
            cmd = args.command
            inputs = cmd.commandInputs
            um = design.unitsManager
            graine = int(um.evaluateExpression(_param(design, 'graine').expression, ''))
            var = um.evaluateExpression(_param(design, 'hex_var').expression, '')
            inputs.addIntegerSpinnerCommandInput('graine', 'Graine (motif)', 0, 99999, 1, graine)
            inputs.addFloatSliderCommandInput('hex_var', 'Variation max', '', 0.0, 0.8, False).valueOne = var
            for n, label in (('hex_bruit', 'Taille des vagues'), ('hex_d', 'Taille alveole (entre plats)'),
                             ('hex_gap', 'Matiere entre alveoles'), ('r_hex', 'Arrondi des alveoles')):
                inputs.addValueInput(n, label, 'mm', adsk.core.ValueInput.createByString(_param(design, n).expression))
            inputs.addTextBoxCommandInput('info', '', 'Regle les alveoles ICI plutot que dans Modifier les parametres : '
                                          'tout est recalcule en une seule passe. Relancer aussi apres un changement '
                                          'des dimensions de la boite (nb_tl...).', 4, True)
            h = ExecuteHandler()
            cmd.execute.add(h)
            _handlers.append(h)
        except Exception:
            ui.messageBox('Erreur :\n' + traceback.format_exc(), 'Regenerer les alveoles')


def run(context):
    ui = adsk.core.Application.get().userInterface
    try:
        cd = ui.commandDefinitions.itemById(CMD_ID)
        if cd:
            cd.deleteMe()
        cd = ui.commandDefinitions.addButtonDefinition(CMD_ID, 'Regenerer les alveoles',
                                                       'Redessine les alveoles a taille variable (graine, variation, taille des vagues).')
        h = CreatedHandler()
        cd.commandCreated.add(h)
        _handlers.append(h)
        panel = ui.allToolbarPanels.itemById(PANEL_ID)
        ctrl = panel.controls.itemById(CMD_ID)
        if ctrl:
            ctrl.deleteMe()
        ctrl = panel.controls.addCommand(cd)
        ctrl.isPromoted = True
    except Exception:
        ui.messageBox('Erreur au demarrage :\n' + traceback.format_exc(), 'RegenAlveoles')


def stop(context):
    ui = adsk.core.Application.get().userInterface
    try:
        panel = ui.allToolbarPanels.itemById(PANEL_ID)
        ctrl = panel.controls.itemById(CMD_ID) if panel else None
        if ctrl:
            ctrl.deleteMe()
        cd = ui.commandDefinitions.itemById(CMD_ID)
        if cd:
            cd.deleteMe()
    except Exception:
        pass
