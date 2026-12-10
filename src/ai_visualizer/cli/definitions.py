"""Definitions."""

from gettext import gettext as _

from cyclopts import Group

DEFAULT_COMMANDS_GROUP = Group.create_default_commands(_("Commands"))
DEFAULT_PARAMS_GROUP = Group.create_default_parameters(_("Parameters"))
DEFAULT_ARGS_GROUP = Group.create_default_arguments(_("Arguments"))

HELP_COMMAND_DESCRIPTION = _("Shows this message")
VERSION_COMMAND_DESCRIPTION = _("Shows version")
