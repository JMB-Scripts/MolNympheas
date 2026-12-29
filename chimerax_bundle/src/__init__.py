"""ChimeraX entry points. The tool itself is MolNympheas.py, the same file PyMOL users run."""
from chimerax.core.toolshed import BundleAPI


def _open(session):
    from chimerax.core.errors import UserError
    if not session.ui.is_gui:
        raise UserError("MolNympheas needs the ChimeraX window")
    from . import MolNympheas
    MolNympheas.session = session
    MolNympheas.launch_app()


class _MolNympheasAPI(BundleAPI):
    api_version = 1

    @staticmethod
    def start_tool(session, bi, ti):
        _open(session)  # an ordinary window, not a docked ToolInstance: nothing to return

    @staticmethod
    def register_command(bi, ci, logger):
        from chimerax.core.commands import CmdDesc, register
        register(ci.name, CmdDesc(synopsis=ci.synopsis), _open, logger=logger)


bundle_api = _MolNympheasAPI()
