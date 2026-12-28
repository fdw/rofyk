rofyk(1) "Version 0.2.0" "Rofi Third-party Add-on Documentation"

# NAME

*rofyk* - A rofi frontend for the YubiKey manager *ykman*

# SYNOPSIS

*rofyk* [_OPTION_]...

*rofyk* *-h* | *--help*

*rofyk* *--version*

# DESCRIPTION

*rofyk* is a frontend for the YubiKey manager *ykman*(1). It presents the OATH
accounts of your YubiKey in *rofi* or another dmenu-like selector (rofi-likes),
fetches the TOTP of the selected account, and types, copies, or prints it.

Frequently used accounts are remembered and presented first, unless
disabled with *--no-cache*.

If only one YubiKey is connected, it is used by default. If more than one
YubiKey is connected, you must choose the keys to list with *--yubikey*,
otherwise it will fail.

# OPTIONS

*--action*=_ACTION_, *-a* _ACTION_
	Possible values: _type_ (default), _copy_, _print_

	Choose what to do with the selected TOTP: type it using the
	"Typer", copy it to the clipboard using the "Clipboarder", or
	print it to standard output.

*--yubikey*=_SERIAL_
	Only list the accounts of the YubiKey with the serial number
	_SERIAL_. May be given multiple times to select several
	YubiKeys at once. If more than one YubiKey is connected, use
	this option to choose which ones to list.
	You can find the _SERIAL_ with "ykman list".

*--prompt*=_PROMPT_, *-r* _PROMPT_
	Set the text of the prompt. Default is "Choose entry".

*--keybindings*=_KEYBINDINGS_
	Define custom keybindings in the format
	_<shortcut>:<action>_, where _action_ is one of _type_, _copy_,
	or _print_. Multiple keybindings are concatenated with a comma.

	This feature is only available in selectors that support custom
	keybindings (currently *rofi* and *fuzzel*); see _KEYBINDINGS_.

*--clear-after*=_SECONDS_
	Clear the TOTP from the clipboard after _SECONDS_ seconds. Set
	to 0 (the default) to disable.

*--typing-key-delay*=_MILLISECONDS_
	Set a delay between key presses when typing. 0 by default, but
	that may result in problems.

*--selector*=_SELECTOR_
	Possible values: _rofi_, _fuzzel_, _wofi_, _bemenu_, _dmenu_

	Choose the selector application manually. Chosen automatically
	by default.

*--selector-args*=_SELECTOR_ARGS_
	A string of arguments to give to the selector. Due to an argparse
	limitation, specify it as *--selector-args*=_ARGS_ or
	*--selector-args* " ARGS".

*--clipboarder*=_CLIPBOARDER_
	Possible values: _xsel_, _xclip_, _wl-copy_, _wl-copy-legacy_

	Choose the application to access the clipboard with manually.
	Chosen automatically by default.

	_wl-copy-legacy_ is _wl-copy_ without *--sensitive*, for
	wl-clipboard older than 2.3.0. It is never chosen automatically.

*--typer*=_TYPER_
	Possible values: _xdotool_, _wtype_, _ydotool_, _dotool_

	Choose the application to type with manually. Chosen
	automatically by default.

*--use-notify-send*
	Send desktop notifications, e.g. when the YubiKey has to be
	touched or after the TOTP was copied to the clipboard. Requires
	_notify-send_ (part of libnotify).

*--no-cache*
	Disable the automatic frecency cache. It contains sha1-hashes of
	the selected entries and how often they were used.

*-h*, *--help*
	Print brief usage information and exit.

*--version*
	Print the version number and exit.

# KEYBINDINGS

The following keybindings are active by default (configurable via
*--keybindings*):

- _Enter_: perform the default action (see *--action*)
- _Alt+t_: type the TOTP
- _Alt+c_: copy the TOTP

Custom keybindings are supported by the _rofi_ and _fuzzel_ selectors.

The other selectors ignore the keybindings and only provide the
default _Enter_ confirmation.

# EXIT STATUS

*0*
	Success.

*12*
	The accounts of the YubiKey could not be listed, e.g. because no
	YubiKey is connected.

*13*
	No TOTP could be fetched, e.g. because the YubiKey was not
	touched in time.

# CONFIGURATION

Options starting with *--* can also be set in a config file. The
config file syntax allows: _key = value_ for options taking a value,
_flag = true_ for boolean options, and _stuff = [a, b, c]_ for
list-valued options. If an option is specified in more than one place,
command-line values override values from the config file.

The config file is searched for at _$XDG_CONFIG_HOME/rofyk.rc_ and
in the directories listed in _$XDG_CONFIG_DIRS_.

# FILES

_~/.config/rofyk.rc_
	Per-user configuration file.

_/etc/xdg/rofyk.rc_
	System-wide configuration file.

_~/.cache/rofyk.runcache_
	Saves the number of times an entry has been used, so that
	frequently used entries can be sorted first. Entries are hashed
	with sha1 so as not to leak any secrets.

# AUTHORS

Fabian Winter.

# WEBSITE

https://github.com/fdw/rofyk

# SEE ALSO

*ykman*(1), *rofi*(1), *wofi*(1), *fuzzel*(1), *bemenu*(1),
*dmenu*(1), *xdotool*(1), *wtype*(1), *ydotool*(1), *dotool*(1),
*xsel*(1), *xclip*(1), *wl-copy*(1)

# COPYRIGHT

Copyright (C) 2025-2026 Fabian Winter. Released under the MIT License.
